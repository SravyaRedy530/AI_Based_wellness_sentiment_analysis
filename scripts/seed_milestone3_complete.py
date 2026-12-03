"""
Seeds complete Milestone 3 dataset across all 6 core entities:
  1. Users info (users)
  2. Journal entries (journal_entries)
  3. Recommendations (suggestions / recommendations)
  4. Audit trails (audit_trails)
  5. User feedback (user_feedback / suggestion_feedback)
  6. Summarized reports (summarized_reports)
"""
import os
import sys
from datetime import datetime, date, timedelta, timezone

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.app import create_app
from backend.models.database import db
from backend.models.user import User
from backend.models.journal import JournalEntry
from backend.models.emotion_log import EmotionLog
from backend.models.suggestion import Suggestion, SuggestionFeedback
from backend.models.audit_trail import AuditTrail
from backend.models.report import SummarizedReport

app = create_app()

with app.app_context():
    print("Populating Milestone 3 relational database records...")

    # 1. Verify Users
    users = User.query.all()
    print(f"Total Users: {len(users)}")

    # 2. Check and seed Audit Trails for existing entries if empty
    existing_audits = AuditTrail.query.count()
    if existing_audits < 10:
        entries = JournalEntry.query.order_by(JournalEntry.id.desc()).limit(15).all()
        for e in entries:
            u = User.query.get(e.user_id)
            uname = u.username if u else f"user_{e.user_id}"
            elog = EmotionLog.query.filter_by(journal_id=e.id).first()
            p_emo = elog.primary_emotion if elog else "Joy"
            rec_text = elog.coping_suggestion if elog and elog.coping_suggestion else "Engage in mindful reflection and deep breathing."

            at = AuditTrail(
                user_id=e.user_id,
                username=uname,
                journal_id=e.id,
                journal_text=e.content,
                primary_emotion=p_emo,
                recommendation=rec_text,
                created_at=e.created_at or datetime.now(timezone.utc)
            )
            db.session.add(at)
        db.session.commit()
        print(f"Seeded Audit Trails. Total now: {AuditTrail.query.count()}")
    else:
        print(f"Audit Trails already exist: {existing_audits}")

    # 3. Check and seed Recommendations (Suggestions)
    existing_suggs = Suggestion.query.count()
    if existing_suggs < 15:
        entries = JournalEntry.query.order_by(JournalEntry.id.desc()).limit(10).all()
        for e in entries:
            elog = EmotionLog.query.filter_by(journal_id=e.id).first()
            if elog:
                suggs = [
                    f"Practice 5-4-3-2-1 grounding exercise for {elog.primary_emotion}.",
                    f"Take a 10-minute mindful nature walk to maintain equilibrium.",
                    f"Write down 3 gratitude notes reflecting on today's experience."
                ]
                for stxt in suggs:
                    s = Suggestion(
                        emotion_result_id=elog.id,
                        user_id=e.user_id,
                        emotion=elog.primary_emotion,
                        suggestion_text=stxt,
                        category="Wellness Coping"
                    )
                    db.session.add(s)
        db.session.commit()
        print(f"Seeded Suggestions/Recommendations. Total now: {Suggestion.query.count()}")
    else:
        print(f"Suggestions already exist: {existing_suggs}")

    # 4. Check and seed User Feedback (accepted / rejected)
    existing_fb = SuggestionFeedback.query.count()
    if existing_fb < 10:
        suggs = Suggestion.query.limit(8).all()
        feedback_statuses = ["accepted", "accepted", "accepted", "rejected", "accepted", "accepted", "accepted", "rejected"]
        for idx, s in enumerate(suggs):
            stat = feedback_statuses[idx % len(feedback_statuses)]
            fb = SuggestionFeedback(
                user_id=s.user_id,
                suggestion_id=s.id,
                recommendation_text=s.suggestion_text,
                feedback_status=stat,
                comment=f"User marked this coping recommendation as {stat.upper()} during daily check-in."
            )
            db.session.add(fb)
        db.session.commit()
        print(f"Seeded Suggestion Feedback. Total now: {SuggestionFeedback.query.count()}")
    else:
        print(f"Suggestion Feedback already exists: {existing_fb}")

    # 5. Check and seed Summarized Reports
    existing_reports = SummarizedReport.query.count()
    if existing_reports < 3:
        for u in users[:3]:
            report = SummarizedReport(
                user_id=u.id,
                username=u.username,
                report_title=f"Weekly Emotion & Wellness Summary for {u.username}",
                summary_data={
                    "dominant_emotion": "Joy",
                    "average_sentiment": 0.42,
                    "positive_percentage": 75.0,
                    "checkins": 12,
                    "coping_adherence": "High"
                },
                total_entries=12,
                dominant_emotion="Joy",
                average_sentiment=0.42
            )
            db.session.add(report)
        db.session.commit()
        print(f"Seeded Summarized Reports. Total now: {SummarizedReport.query.count()}")
    else:
        print(f"Summarized Reports already exist: {existing_reports}")

    print("\n=== VERIFICATION OF ALL 6 ENTITIES ===")
    print(f"1. Users (users): {User.query.count()}")
    print(f"2. Journal Entries (journal_entries): {JournalEntry.query.count()}")
    print(f"3. Recommendations (suggestions): {Suggestion.query.count()}")
    print(f"4. Audit Trails (audit_trails): {AuditTrail.query.count()}")
    print(f"5. User Feedback (suggestion_feedback / user_feedback): {SuggestionFeedback.query.count()}")
    print(f"6. Summarized Reports (summarized_reports): {SummarizedReport.query.count()}")
