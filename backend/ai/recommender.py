"""
Personalized Wellness Recommendation Engine for MoodMentor.
Re-exports canonical recommendation logic from moodmentor.recommender.
"""
from moodmentor.recommender import (  # noqa: F401
    DEFAULT_NEUTRAL_MESSAGE,
    RECOMMENDATIONS_CATALOG,
    collect_feedback,
    get_detailed_action_plan,
    get_personalized_suggestions,
    get_recommendations,
)
