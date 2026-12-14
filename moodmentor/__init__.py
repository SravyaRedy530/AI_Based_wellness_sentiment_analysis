"""
MoodMentor Python Library.
Provides emotional-tone preprocessing, DistilBERT + VADER inference,
contextual recommendations, CSV/PDF exports, and responsible-use guardrails.
"""
from moodmentor.analyzer import MoodMentorEngine, analyze_corpus, analyze_text
from moodmentor.benchmark import run_benchmark
from moodmentor.exporter import generate_csv_report, generate_pdf_report
from moodmentor.preprocessor import load_corpus, preprocess_text
from moodmentor.recommender import collect_feedback, get_recommendations
from moodmentor.safety import (
    NON_CLINICAL_DISCLAIMER,
    assess_confidence,
    check_safety_escalation,
    redact_sensitive_text,
)

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "MoodMentorEngine",
    "analyze_text",
    "analyze_corpus",
    "preprocess_text",
    "load_corpus",
    "get_recommendations",
    "collect_feedback",
    "generate_csv_report",
    "generate_pdf_report",
    "run_benchmark",
    "assess_confidence",
    "check_safety_escalation",
    "redact_sensitive_text",
    "NON_CLINICAL_DISCLAIMER",
]
