"""
Responsible-use guardrails, uncertainty calibration assessment, privacy redaction,
and urgent safety escalation helpers for MoodMentor (Milestone 4).
"""
import re
from typing import Any, Dict, List, Optional

NON_CLINICAL_DISCLAIMER = (
    "MoodMentor provides probabilistic emotional-tone analytics and wellness suggestions "
    "for self-reflection only. It is NOT a medical diagnosis, clinical assessment, or crisis service."
)

URGENT_SAFETY_PATTERNS = [
    re.compile(r"\b(kill\s+myself|end\s+my\s+life|want\s+to\s+die|suicid(e|al)|self[- ]?harm|hurt\s+myself|no\s+reason\s+to\s+live)\b", re.IGNORECASE),
    re.compile(r"\b(cut\s+myself|overdose|ending\s+it\s+all|can'?t\s+go\s+on\s+living)\b", re.IGNORECASE),
]

HUMAN_SUPPORT_RESOURCES: List[Dict[str, str]] = [
    {
        "name": "988 Suicide & Crisis Lifeline (US/Canada)",
        "contact": "Call or text 988 (24/7, free, confidential)",
    },
    {
        "name": "Crisis Text Line",
        "contact": "Text HOME to 741741 to connect with a crisis counselor",
    },
    {
        "name": "Workplace / Campus Support",
        "contact": "Contact your Employee Assistance Program (EAP), HR wellness coordinator, or a trusted colleague/family member",
    },
    {
        "name": "International Helplines",
        "contact": "Find local emergency & crisis support at https://findahelpline.com",
    },
]

DEFAULT_LOW_CONFIDENCE_THRESHOLD = 0.55
DEFAULT_MARGIN_THRESHOLD = 0.15


def check_safety_escalation(text: str) -> Dict[str, Any]:
    """
    Screens text for urgent self-harm or crisis indicators that require immediate
    human-support escalation rather than automated wellness tips alone.
    """
    if not text or not isinstance(text, str):
        return {
            "escalation_required": False,
            "severity": "none",
            "matched_signals": [],
            "message": "",
            "resources": [],
        }

    matched: List[str] = []
    for pattern in URGENT_SAFETY_PATTERNS:
        m = pattern.search(text)
        if m:
            matched.append(m.group(0))

    if matched:
        return {
            "escalation_required": True,
            "severity": "high",
            "matched_signals": matched,
            "message": (
                "It sounds like you may be going through an overwhelming or painful moment. "
                "Please consider reaching out to a qualified human professional or support line right away—you do not have to carry this alone."
            ),
            "resources": HUMAN_SUPPORT_RESOURCES,
        }

    return {
        "escalation_required": False,
        "severity": "none",
        "matched_signals": [],
        "message": "",
        "resources": [],
    }


def assess_confidence(
    confidence: float,
    all_emotions: Optional[List[Dict[str, Any]]] = None,
    min_confidence: float = DEFAULT_LOW_CONFIDENCE_THRESHOLD,
    min_margin: float = DEFAULT_MARGIN_THRESHOLD,
) -> Dict[str, Any]:
    """
    Evaluates model calibration / uncertainty for an emotion prediction.
    Treats emotion inference as probabilistic and flags low confidence or tight margins.
    """
    top_conf = max(0.0, min(1.0, float(confidence or 0.0)))
    margin = 1.0

    if all_emotions and len(all_emotions) >= 2:
        sorted_scores = sorted(
            [float(item.get("score", 0.0)) for item in all_emotions],
            reverse=True,
        )
        margin = round(sorted_scores[0] - sorted_scores[1], 4)

    is_low_conf = top_conf < min_confidence
    is_tight_margin = (margin < min_margin) and (top_conf < 0.75)
    is_uncertain = is_low_conf or is_tight_margin

    if top_conf >= 0.75 and not is_tight_margin:
        level = "High"
    elif top_conf >= min_confidence and not is_tight_margin:
        level = "Moderate"
    else:
        level = "Low (Uncertain)"

    if is_uncertain:
        note = (
            f"Uncertain inference (confidence {round(top_conf * 100, 1)}%, "
            f"class margin {round(margin * 100, 1)}%). Mixed or ambiguous tone detected; "
            "treat this label tentatively and rely on your own reflection."
        )
    else:
        note = f"Confident probabilistic estimate ({round(top_conf * 100, 1)}%); still advisory, not clinical."

    return {
        "is_uncertain": is_uncertain,
        "confidence_level": level,
        "top_confidence": round(top_conf, 4),
        "margin": round(margin, 4),
        "threshold": min_confidence,
        "uncertainty_note": note,
    }


def redact_sensitive_text(reason: str = "DELETED BY USER - CONTENT PURGED") -> str:
    """Returns standardized placeholder used when sensitive text is purged from audit records."""
    return f"[{reason}]"
