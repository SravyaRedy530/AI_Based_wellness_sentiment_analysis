"""
Personalized Wellness Recommendation Engine for MoodMentor (Milestone 3).
Translates emotion predictions into curated, actionable wellness supports.

Features:
- Complete recommendation dictionary matching mentor specifications (Colab Batch_04.ipynb).
- Configurable thresholding (default: score >= 0.50).
- Automatic deduplication of recommendations.
- Contextual neutral message fallback when no emotion crosses threshold.
- Feedback collection (Accept, Reject, Comment).
"""
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

# ============================================================================
# 1. Recommendation Engine Dictionary (Mentor Curated Mapping)
# ============================================================================
RECOMMENDATIONS_CATALOG: Dict[str, List[str]] = {
    "sadness": [
        "Take a short break/Hearing some pleasant music",
        "Talk to someone whom they trust",
        "Write down your thoughts"
    ],
    "anger": [
        "Spending some quality time with nature/Taking meditation",
        "Practice box breathing (4s in, 4s hold, 4s out, 4s hold)",
        "Step away from the triggering situation for 10 minutes"
    ],
    "tired": [
        "Taking some power nap/grounding exercise",
        "Hydrate and step into natural sunlight for 10 minutes",
        "Perform light physical stretching away from screens"
    ],
    "joy": [
        "Celebrate achievements and savor today's success",
        "Share appreciation with someone who helped you",
        "Take photos or capture positive memories"
    ],
    "fear": [
        "Practice 4-7-8 breathing exercise: inhale 4s, hold 7s, exhale 8s",
        "Use 5-4-3-2-1 sensory grounding technique",
        "Repeat positive affirmations: 'I am safe, capable, and supported'",
        "Anchor in the present moment through mindfulness"
    ],
    "disappointment": [
        "Acknowledge the feeling without harsh self-criticism",
        "Reflect on what is within your direct sphere of control",
        "Schedule an intentional restorative pause before deciding next steps"
    ],
    "love": [
        "Cherish and celebrate this relational warmth and mutual support",
        "Send a brief note expressing genuine gratitude to someone who matters",
        "Extend the same kindness and understanding to yourself"
    ],
    "surprise": [
        "Take two slow diaphragmatic breaths to transition from surprise to deliberate strategy",
        "Treat unexpected developments as neutral information rather than disruptions",
        "Identify one constructive opportunity within this new perspective"
    ],
    "neutral": [
        "Take a mindful moment, breathe deeply, and stay centered in the present moment",
        "Check in with your body and posture",
        "Set one clear, manageable intention for the rest of your day"
    ]
}

# Neutral message when no emotion crosses the threshold
DEFAULT_NEUTRAL_MESSAGE = (
    "Take a mindful moment, breathe deeply, and stay centered in the present moment."
)


# ============================================================================
# 2. Core Recommender Function (Colab Batch_04.ipynb Rule Implementation)
# ============================================================================
def get_recommendations(
    emotions: Dict[str, float],
    threshold: float = 0.50
) -> List[str]:
    """
    Core Recommendation Engine.
    
    Rules enforced:
    1. If no emotion crosses the threshold, it displays a neutral message.
    2. It does NOT give duplicate suggestions.
    3. Emotion labels are matched case-insensitively.
    
    :param emotions: Dict mapping emotion name to confidence score, e.g. {"sadness": 0.80, "tired": 0.10}
    :param threshold: Minimum score required to trigger recommendations (default: 0.50)
    :return: List of unique recommendation strings
    """
    suggestions: List[str] = []
    crossed_threshold = False

    if not emotions or not isinstance(emotions, dict):
        return [DEFAULT_NEUTRAL_MESSAGE]

    # Normalize emotion keys to lowercase
    normalized_emotions = {str(k).strip().lower(): float(v) for k, v in emotions.items()}

    # Check each emotion and score
    for emotion, score in normalized_emotions.items():
        if score >= threshold:
            crossed_threshold = True
            if emotion in RECOMMENDATIONS_CATALOG:
                for item in RECOMMENDATIONS_CATALOG[emotion]:
                    # Rule: Deduplicate suggestions
                    if item not in suggestions:
                        suggestions.append(item)

    # Rule: If no emotion crosses the threshold, display neutral message
    if not crossed_threshold or not suggestions:
        return [DEFAULT_NEUTRAL_MESSAGE]

    return suggestions


# ============================================================================
# 3. Feedback Mechanism (Accept, Reject, Comment)
# ============================================================================
def collect_feedback(
    recommendation: str,
    feedback: str,
    comment: Optional[str] = None,
    user_id: Optional[int] = None,
    suggestion_id: Optional[int] = None
) -> Dict[str, Any]:
    """
    Collects user feedback on a given wellness recommendation.
    
    :param recommendation: The recommendation text
    :param feedback: 'accepted' or 'rejected'
    :param comment: Optional commentary / reason
    :param user_id: ID of the authenticated user (optional)
    :param suggestion_id: ID of the suggestion entity (optional)
    :return: Record dictionary
    """
    cleaned_feedback = str(feedback).strip().lower()
    if cleaned_feedback not in ("accepted", "rejected", "accept", "reject"):
        cleaned_feedback = "accepted" if "accept" in cleaned_feedback else "rejected"

    status = "accepted" if "accept" in cleaned_feedback else "rejected"

    record = {
        "suggestion_id": suggestion_id,
        "recommendation": recommendation,
        "feedback": status,
        "comment": comment.strip() if comment else None,
        "user_id": user_id
    }
    return record


# ============================================================================
# 4. Backward-Compatible Helper Functions
# ============================================================================
def get_personalized_suggestions(
    emotion: str,
    support_style: str = "Gentle & Compassionate"
) -> List[str]:
    """Returns rule-based suggestions for a single dominant emotion."""
    emo_lower = str(emotion).strip().lower()
    return RECOMMENDATIONS_CATALOG.get(emo_lower, [DEFAULT_NEUTRAL_MESSAGE])


def get_detailed_action_plan(
    emotion: str,
    sentiment_compound: float = 0.0,
    support_style: str = "Gentle & Compassionate"
) -> Dict[str, Any]:
    """Returns structured action plan for UI cards."""
    emo_lower = str(emotion).strip().lower()
    items = RECOMMENDATIONS_CATALOG.get(emo_lower, [DEFAULT_NEUTRAL_MESSAGE])
    return {
        "emotion": emotion,
        "support_style": support_style,
        "suggestions": items,
        "primary_action": items[0] if items else DEFAULT_NEUTRAL_MESSAGE
    }
