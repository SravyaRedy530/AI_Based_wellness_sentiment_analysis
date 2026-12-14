"""
Standalone Python analysis engine for MoodMentor.
Supports single-text analysis and batched corpus throughput (500+ entries).
"""
import logging
import os
import time
from typing import Any, Dict, List, Optional

from moodmentor.preprocessor import load_corpus, preprocess_text
from moodmentor.recommender import DEFAULT_NEUTRAL_MESSAGE, get_recommendations
from moodmentor.safety import (
    NON_CLINICAL_DISCLAIMER,
    assess_confidence,
    check_safety_escalation,
)

logger = logging.getLogger(__name__)


def _ensure_vader():
    """Loads NLTK VADER sentiment analyzer lazily, downloading lexicon if absent."""
    import nltk
    from nltk.sentiment.vader import SentimentIntensityAnalyzer

    try:
        nltk.data.find("sentiment/vader_lexicon.zip")
    except LookupError:
        try:
            nltk.download("vader_lexicon", quiet=True)
        except Exception:
            return None
    try:
        return SentimentIntensityAnalyzer()
    except Exception as exc:
        logger.warning("Failed to initialize VADER: %s", exc)
        return None


class MoodMentorEngine:
    """
    Standalone NLP analysis engine combining preprocessing, VADER polarity,
    DistilBERT emotion classification, contextual recommendations, and guardrails.
    """

    def __init__(self, model_name: Optional[str] = None, use_transformer: bool = True):
        self.model_name = model_name or os.getenv(
            "HF_EMOTION_MODEL", "bhadresh-savani/distilbert-base-uncased-emotion"
        )
        self.use_transformer = use_transformer
        self._vader = None
        self._classifier = None
        self._initialized = False

    def _initialize(self) -> None:
        if self._initialized:
            return
        self._vader = _ensure_vader()
        if self.use_transformer:
            try:
                from transformers import pipeline

                self._classifier = pipeline(
                    "text-classification",
                    model=self.model_name,
                    top_k=None,
                    truncation=True,
                    max_length=256,
                )
            except Exception as exc:
                logger.warning("Transformer unavailable, falling back to heuristic scoring: %s", exc)
                self._classifier = None
        self._initialized = True

    def _score_vader(self, text: str) -> Dict[str, Any]:
        if not self._vader:
            return {"compound": 0.0, "positive": 0.0, "neutral": 1.0, "negative": 0.0, "label": "Neutral"}
        scores = self._vader.polarity_scores(text)
        compound = float(scores["compound"])
        label = "Positive" if compound >= 0.05 else ("Negative" if compound <= -0.05 else "Neutral")
        return {
            "compound": round(compound, 4),
            "positive": round(float(scores["pos"]), 4),
            "neutral": round(float(scores["neu"]), 4),
            "negative": round(float(scores["neg"]), 4),
            "label": label,
        }

    def _heuristic_emotion(self, text: str, sentiment: Dict[str, Any]) -> Dict[str, Any]:
        import re

        t = text.lower()
        scores = {
            "joy": len(re.findall(r"\b(happy|glad|excited|delighted|great|proud|grateful|joy|celebrated)\b", t)) * 0.35,
            "sadness": len(re.findall(r"\b(sad|down|depressed|unhappy|lonely|heartbroken|grief|disheartened)\b", t)) * 0.35,
            "anger": len(re.findall(r"\b(angry|furious|mad|annoyed|irritated|frustrated|rage|unfair)\b", t)) * 0.35,
            "fear": len(re.findall(r"\b(scared|afraid|anxious|nervous|worried|panic|terrified|overwhelmed)\b", t)) * 0.35,
            "love": len(re.findall(r"\b(love|adore|caring|cherish|affection|fond|warmth)\b", t)) * 0.35,
            "surprise": len(re.findall(r"\b(shocked|amazed|astonished|unexpected|stunned|surprise)\b", t)) * 0.35,
        }
        total = sum(scores.values())
        if total == 0:
            comp = float(sentiment.get("compound", 0.0))
            if comp >= 0.25:
                return {"primary_emotion": "joy", "confidence": 0.58, "all_emotions": [{"emotion": "joy", "score": 0.58}, {"emotion": "neutral", "score": 0.42}]}
            if comp <= -0.25:
                return {"primary_emotion": "sadness", "confidence": 0.52, "all_emotions": [{"emotion": "sadness", "score": 0.52}, {"emotion": "fear", "score": 0.48}]}
            return {"primary_emotion": "neutral", "confidence": 0.45, "all_emotions": [{"emotion": "neutral", "score": 0.45}, {"emotion": "joy", "score": 0.30}]}

        ranked = sorted(
            [{"emotion": k, "score": round(v / total, 4)} for k, v in scores.items() if v > 0],
            key=lambda x: x["score"],
            reverse=True,
        )
        return {
            "primary_emotion": ranked[0]["emotion"],
            "confidence": ranked[0]["score"],
            "all_emotions": ranked,
        }

    def analyze_text(self, text: str, threshold: float = 0.50, date_str: str = "") -> Dict[str, Any]:
        """Analyzes a single text string end-to-end."""
        return self.analyze_batch([{"text": text, "date": date_str}], threshold=threshold)[0]

    def analyze_batch(
        self,
        items: List[Any],
        threshold: float = 0.50,
        batch_size: int = 32,
    ) -> List[Dict[str, Any]]:
        """
        Analyzes a list of text strings or dicts ({'text': ..., 'date': ...}) in batches
        for high throughput while enforcing safety & uncertainty guardrails.
        """
        self._initialize()

        normalized: List[Dict[str, str]] = []
        for idx, item in enumerate(items, start=1):
            if isinstance(item, dict):
                raw_text = item.get("text") or item.get("content") or item.get("journal") or ""
                d_val = str(item.get("date") or item.get("entry_date") or "")
                rec_idx = str(item.get("index") or idx)
            else:
                raw_text = item
                d_val = ""
                rec_idx = str(idx)

            normalized.append({
                "index": rec_idx,
                "date": d_val,
                "text": preprocess_text(raw_text),
            })

        texts = [n["text"] for n in normalized]
        sentiments = [self._score_vader(t) for t in texts]

        transformer_outputs: Optional[List[Any]] = None
        if self._classifier is not None and texts:
            try:
                transformer_outputs = self._classifier(texts, batch_size=batch_size, truncation=True)
            except Exception as exc:
                logger.warning("Batched transformer inference failed, using fallback: %s", exc)
                transformer_outputs = None

        results: List[Dict[str, Any]] = []
        for idx, rec in enumerate(normalized):
            sentiment = sentiments[idx]
            if transformer_outputs is not None:
                raw_scores = transformer_outputs[idx]
                if isinstance(raw_scores, dict):
                    raw_scores = [raw_scores]
                sorted_scores = sorted(raw_scores, key=lambda x: x["score"], reverse=True)
                primary = sorted_scores[0] if sorted_scores else {"label": "neutral", "score": 0.5}
                emo_res = {
                    "primary_emotion": str(primary["label"]).lower(),
                    "confidence": round(float(primary["score"]), 4),
                    "all_emotions": [
                        {"emotion": str(s["label"]).lower(), "score": round(float(s["score"]), 4)}
                        for s in sorted_scores
                    ],
                }
            else:
                emo_res = self._heuristic_emotion(rec["text"], sentiment)

            primary_emo = emo_res["primary_emotion"]
            conf = float(emo_res["confidence"])
            if conf < 0.35 and abs(sentiment["compound"]) < 0.05:
                primary_emo = "neutral"

            emotions_map = {e["emotion"]: e["score"] for e in emo_res["all_emotions"]}
            if not emotions_map:
                emotions_map[primary_emo] = conf

            recs = get_recommendations(emotions_map, threshold=threshold)
            uncertainty = assess_confidence(conf, emo_res["all_emotions"])
            safety = check_safety_escalation(rec["text"])

            results.append({
                "index": rec["index"],
                "date": rec["date"],
                "text": rec["text"],
                "emotion": primary_emo.capitalize(),
                "primary_emotion": primary_emo.capitalize(),
                "confidence": round(conf, 4),
                "confidence_percentage": round(conf * 100, 1),
                "all_emotions": emo_res["all_emotions"],
                "sentiment": sentiment,
                "sentiment_label": sentiment["label"],
                "sentiment_score": sentiment["compound"],
                "recommendations": recs,
                "suggestions": recs,
                "is_uncertain": uncertainty["is_uncertain"],
                "uncertainty": uncertainty,
                "safety_alert": safety,
                "disclaimer": NON_CLINICAL_DISCLAIMER,
            })

        return results

    def analyze_corpus_file(
        self,
        file_path: str,
        threshold: float = 0.50,
        batch_size: int = 32,
    ) -> Dict[str, Any]:
        """Loads a .txt or .csv corpus file and runs batched end-to-end analysis."""
        start = time.perf_counter()
        corpus = load_corpus(file_path)
        results = self.analyze_batch(corpus, threshold=threshold, batch_size=batch_size)
        elapsed = round(time.perf_counter() - start, 3)
        return {
            "source_file": file_path,
            "total_entries": len(results),
            "elapsed_seconds": elapsed,
            "entries_per_second": round(len(results) / elapsed, 2) if elapsed > 0 else 0.0,
            "results": results,
        }


def analyze_text(text: str, threshold: float = 0.50, use_transformer: bool = True) -> Dict[str, Any]:
    """Convenience function to analyze one text reflection with MoodMentor."""
    engine = MoodMentorEngine(use_transformer=use_transformer)
    return engine.analyze_text(text, threshold=threshold)


def analyze_corpus(
    file_path: str,
    threshold: float = 0.50,
    batch_size: int = 32,
    use_transformer: bool = True,
) -> Dict[str, Any]:
    """Convenience function to analyze an entire .txt or .csv corpus file."""
    engine = MoodMentorEngine(use_transformer=use_transformer)
    return engine.analyze_corpus_file(file_path, threshold=threshold, batch_size=batch_size)
