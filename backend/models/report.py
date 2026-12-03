from datetime import datetime, timezone
from backend.models.database import db


def utc_now():
    return datetime.now(timezone.utc)


class SummarizedReport(db.Model):
    """
    Milestone 3 Summarized Reports Model.
    Holds report ID, user ID, username, timestamp of when the search/analysis was made,
    and the summarized report data (emotion distribution, trends, recommendations).

    Foreign Keys:
      - user_id -> users(id) ON DELETE CASCADE
    """
    __tablename__ = "summarized_reports"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    username = db.Column(db.String(64), nullable=True, index=True)
    report_title = db.Column(db.String(200), default="Weekly Emotion & Wellness Summary")
    summary_data = db.Column(db.JSON, nullable=True)
    total_entries = db.Column(db.Integer, default=0)
    dominant_emotion = db.Column(db.String(50), nullable=True)
    average_sentiment = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=utc_now, index=True)

    # Relationship
    user = db.relationship("User", backref=db.backref("summarized_reports", cascade="all, delete-orphan", lazy="dynamic"))

    def to_dict(self):
        return {
            "id": self.id,
            "report_id": self.id,
            "user_id": self.user_id,
            "username": self.username,
            "report_title": self.report_title,
            "summary_data": self.summary_data,
            "total_entries": self.total_entries,
            "dominant_emotion": self.dominant_emotion,
            "average_sentiment": self.average_sentiment,
            "timestamp": self.created_at.isoformat() if self.created_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f"<SummarizedReport {self.id}: User={self.username} Dominant={self.dominant_emotion}>"
