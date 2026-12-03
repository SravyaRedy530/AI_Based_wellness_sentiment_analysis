"""
Seeds diverse, realistic test reflections into MySQL for user accounts
so that My Journal, Search, Filters, and Insights are immediately populated.
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import create_app
from backend.models.database import db
from backend.models.user import User
from backend.models.journal import JournalEntry
from backend.models.emotion_log import EmotionLog
from backend.services.journal_service import JournalService

SEED_ENTRIES = [
    {
        "title": "Joy Reflection: Project Milestone Success",
        "content": "I am so happy and proud of what we achieved with our project today! The entire team came together and celebrated our launch.",
        "tags": "joy, project, launch, success",
    },
    {
        "title": "Sadness Reflection: Exhausted from Continuous Work",
        "content": "I have been working continuously for the past few days. I feel exhausted, lonely, and overwhelmed with pressure.",
        "tags": "sadness, work, burnout, tired",
    },
    {
        "title": "Fear Reflection: Nervous About Project Review",
        "content": "I feel intense fear and trembling anxiety about the upcoming technical review tomorrow. What if questions go blank?",
        "tags": "fear, anxiety, review, presentations",
    },
    {
        "title": "Anger Reflection: Frustration with Delays",
        "content": "I was really frustrated and angry about the unexpected communication breakdown and delays in task approvals today.",
        "tags": "anger, frustration, delays",
    },
    {
        "title": "Love Reflection: Grateful for Supportive Team",
        "content": "I feel deeply grateful and appreciative of my teammates and mentors who patiently supported me throughout the sprint.",
        "tags": "love, gratitude, teamwork, mentors",
    },
    {
        "title": "Neutral Reflection: Routine Standup & Code Reviews",
        "content": "Completed weekly task reviews, organized work notes, and updated sprint ticket statuses for tomorrow morning.",
        "tags": "neutral, routine, work, standup",
    }
]

def seed_data():
    app = create_app()
    with app.app_context():
        target_usernames = ["sravya530", "cfvg", "username", "ABCD123", "John1"]
        users = User.query.filter(User.username.in_(target_usernames)).all()
        print(f"Found {len(users)} target users to seed.")

        for user in users:
            print(f"\nProcessing User ID {user.id} ({user.username})...")
            existing_count = JournalEntry.query.filter_by(user_id=user.id).count()
            print(f"  Existing entries: {existing_count}")

            for item in SEED_ENTRIES:
                # Check if an entry with this title already exists for this user
                already = JournalEntry.query.filter_by(user_id=user.id, title=item["title"]).first()
                if not already:
                    try:
                        entry = JournalService.create_entry(
                            user_id=user.id,
                            title=item["title"],
                            content=item["content"],
                            tags=item["tags"]
                        )
                        print(f"  + Created entry ID {entry['id']}: '{item['title'][:40]}...'")
                    except Exception as e:
                        print(f"  ! Error creating '{item['title']}': {e}")
                else:
                    print(f"  = Already exists: '{item['title'][:40]}...'")

        print("\n✔ Test records successfully seeded into MySQL database!")

if __name__ == "__main__":
    seed_data()
