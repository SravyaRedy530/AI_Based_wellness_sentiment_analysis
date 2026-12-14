from datetime import date
import logging
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from backend.services.ai_service import ai_service
from backend.services.journal_service import JournalService
from backend.utils.helpers import success_response, error_response

logger = logging.getLogger(__name__)
emotion_bp = Blueprint("emotion", __name__, url_prefix="/api/emotion")


@emotion_bp.route("/analyze", methods=["POST"])
@jwt_required(optional=True)
def analyze_text():
    """
    Live Emotion Analysis Endpoint.
    Analyzes raw text using DistilBERT, VADER, and KeyBERT.
    Generates personalized suggestions (Joy, Fear, Sadness, Anger, Love, Surprise, Neutral).
    AUTOMATICALLY saves the analysis and journal text to MySQL if authenticated.
    """
    data = request.get_json() or {}
    text = data.get("text", "").strip()

    if not text:
        return error_response("Please enter some text to analyze.", 400)

    try:
        threshold = float(data.get("threshold", 0.50))
        # 1. Perform Multimodal Analysis & Personalized Suggestions
        analysis_result = ai_service.analyze_full_entry(text, threshold=threshold)

        # 2. Automatically save into MySQL Journal (respecting user privacy consent)
        saved_entry = None
        user_identity = get_jwt_identity()
        user_id = int(user_identity) if user_identity else 5

        from backend.models.database import db
        from backend.models.user import User

        user_obj = db.session.get(User, user_id)
        consent_ok = True if (user_obj is None or user_obj.consent_given is None) else bool(user_obj.consent_given)

        if consent_ok:
            try:
                clean_title = (text[:40] + "...") if len(text) > 40 else text
                saved_entry = JournalService.create_entry(
                    user_id=user_id,
                    title=f"{analysis_result['emotion']} Reflection: {clean_title}",
                    content=text,
                    tags=f"{analysis_result['emotion'].lower()}, auto-saved",
                    entry_date=date.today().isoformat(),
                    precomputed_analysis=analysis_result
                )
            except Exception as save_err:
                logger.warning(f"Auto-save to MySQL failed: {save_err}")

        response_payload = {
            "success": True,
            "message": (
                "Analysis completed and automatically saved to My Journal!"
                if saved_entry
                else ("Analysis completed (auto-save skipped: privacy consent disabled)." if not consent_ok else "Analysis completed successfully!")
            ),
            "emotion": analysis_result["emotion"],
            "primary_emotion": analysis_result["emotion"],
            "sentiment": analysis_result["sentiment_label"],
            "sentiment_label": analysis_result["sentiment_label"],
            "sentiment_score": analysis_result["sentiment_score"],
            "confidence": analysis_result["confidence"],
            "confidence_percentage": analysis_result["confidence_percentage"],
            "suggestions": analysis_result["suggestions"],
            "personalized_suggestions": analysis_result["suggestions"],
            "detailed_suggestions": analysis_result["personalized_suggestions"],
            "recommendations": analysis_result["recommendations"],
            "activities": analysis_result["activities"],
            "is_uncertain": analysis_result.get("is_uncertain", False),
            "uncertainty": analysis_result.get("uncertainty", {}),
            "safety_alert": analysis_result.get("safety_alert", {}),
            "disclaimer": analysis_result.get("disclaimer", ""),
            "consent_respected": consent_ok,
            "auto_saved": saved_entry is not None,
            "saved_entry": saved_entry,
            "data": {
                "emotion": analysis_result["emotion"],
                "primary_emotion": analysis_result["emotion"],
                "sentiment": analysis_result["sentiment_label"],
                "sentiment_label": analysis_result["sentiment_label"],
                "sentiment_score": analysis_result["sentiment_score"],
                "confidence": analysis_result["confidence"],
                "confidence_percentage": analysis_result["confidence_percentage"],
                "suggestions": analysis_result["suggestions"],
                "personalized_suggestions": analysis_result["suggestions"],
                "detailed_suggestions": analysis_result["personalized_suggestions"],
                "recommendations": analysis_result["recommendations"],
                "activities": analysis_result["activities"],
                "is_uncertain": analysis_result.get("is_uncertain", False),
                "uncertainty": analysis_result.get("uncertainty", {}),
                "safety_alert": analysis_result.get("safety_alert", {}),
                "disclaimer": analysis_result.get("disclaimer", ""),
                "consent_respected": consent_ok,
                "auto_saved": saved_entry is not None,
                "saved_entry": saved_entry,
                "analysis": analysis_result
            }
        }
        return response_payload, 200
    except Exception as e:
        return error_response(f"Analysis failed: {str(e)}", 500)


@emotion_bp.route("/suggestions", methods=["GET", "POST"])
def get_personalized_suggestions_endpoint():
    """
    Dedicated endpoint returning personalized suggestions as JSON.
    - If Joy: Celebrate achievements, Share appreciation, Take photos
    - If Fear: Breathing exercise, Grounding, Positive affirmations, Mindfulness
    - If Sadness: Music, Walk, Friend, Journaling
    Also supports Anger, Love, Surprise, Neutral.
    """
    if request.method == "POST":
        body = request.get_json() or {}
        emotion = body.get("emotion") or body.get("primary_emotion") or ""
    else:
        emotion = request.args.get("emotion") or request.args.get("primary_emotion") or ""

    if not emotion:
        return error_response("Please specify an emotion (e.g. Joy, Fear, Sadness).", 400)

    bundle = ai_service.generate_personalized_suggestions(emotion)
    suggestions_list = bundle.get("simple", [])
    detailed_list = bundle.get("detailed", [])

    return {
        "success": True,
        "emotion": emotion.capitalize(),
        "suggestions": suggestions_list,
        "personalized_suggestions": suggestions_list,
        "detailed_suggestions": detailed_list,
        "data": {
            "emotion": emotion.capitalize(),
            "suggestions": suggestions_list,
            "personalized_suggestions": suggestions_list,
            "detailed_suggestions": detailed_list
        }
    }, 200


@emotion_bp.route("/recommend", methods=["POST"])
def get_recommendations_endpoint():
    """
    Milestone 3 Dedicated Recommendation Endpoint.
    Translates emotion predictions into curated, actionable wellness supports.
    """
    from backend.ai.recommender import get_recommendations, DEFAULT_NEUTRAL_MESSAGE

    data = request.get_json(silent=True) or {}
    threshold = float(data.get("threshold", 0.50))
    emotions = data.get("emotions")

    text = data.get("text")
    if not emotions and text:
        analysis = ai_service.analyze_full_entry(text)
        emotions = {
            item["emotion"].lower(): float(item["score"])
            for item in analysis.get("all_emotions", [])
        }
        if not emotions and analysis.get("emotion"):
            emotions[analysis["emotion"].lower()] = float(analysis.get("confidence", 0.5))

    if not emotions or not isinstance(emotions, dict):
        recs = [DEFAULT_NEUTRAL_MESSAGE]
        emotions = {"neutral": 1.0}
    else:
        recs = get_recommendations(emotions, threshold=threshold)

    return {
        "success": True,
        "message": "Recommendations generated successfully",
        "threshold": threshold,
        "emotions": emotions,
        "recommendations": recs,
        "suggestions": recs,
        "rule_summary": {
            "threshold_applied": threshold,
            "deduplicated": True,
            "neutral_fallback_used": (recs == [DEFAULT_NEUTRAL_MESSAGE])
        }
    }, 200

