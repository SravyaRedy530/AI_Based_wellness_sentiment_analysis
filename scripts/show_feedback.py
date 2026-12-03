"""
MoodMentor - Milestone 3 Feedback Inspector.
Displays recent Suggestion Feedback records from the database.
"""
import os
import sys

# Ensure root directory is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import create_app
from backend.models.suggestion import SuggestionFeedback

def display_feedback(limit=5):
    app = create_app()
    with app.app_context():
        feedbacks = SuggestionFeedback.query.order_by(
            SuggestionFeedback.created_at.desc()
        ).limit(limit).all()

        print("=" * 75)
        print("  MOODMENTOR - MILESTONE 3 FEEDBACK RECORDS (SQL DATABASE)")
        print("=" * 75)
        if not feedbacks:
            print("No feedback records found yet.")
        else:
            for f in feedbacks:
                status = f.feedback_status.upper()
                icon = "✅" if status == "ACCEPTED" else "❌"
                print(f"ID: {f.id:<3} | {icon} Status: {status:<8} | Text: {f.recommendation_text[:38]}... | Time: {f.created_at}")
        print("=" * 75)

if __name__ == "__main__":
    display_feedback()
