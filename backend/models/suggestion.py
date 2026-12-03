from datetime import datetime, timezone
from backend.models.database import db


def utc_now():
    return datetime.now(timezone.utc)


class Suggestion(db.Model):
    """
    Suggestions Model representing personalized wellness coping activities
    mapped to detected emotional states.
    Foreign Keys: emotion_result_id, user_id
    """
    __tablename__ = "suggestions"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    emotion_result_id = db.Column(
        db.Integer,
        db.ForeignKey("emotion_results.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    emotion = db.Column(db.String(50), nullable=False, index=True)
    suggestion_text = db.Column(db.String(255), nullable=False)
    category = db.Column(db.String(60), default="Wellness")
    icon = db.Column(db.String(20), default="✨")
    is_completed = db.Column(db.Boolean, default=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # Milestone 3 Feedback tracking fields
    feedback_status = db.Column(db.String(20), nullable=True)  # 'accepted', 'rejected'
    feedback_comment = db.Column(db.Text, nullable=True)
    feedback_at = db.Column(db.DateTime, nullable=True)
    
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)

    def to_dict(self):
        """Serializes Suggestion record to dictionary."""
        return {
            "id": self.id,
            "emotion_result_id": self.emotion_result_id,
            "user_id": self.user_id,
            "emotion": self.emotion,
            "suggestion_text": self.suggestion_text,
            "category": self.category,
            "icon": self.icon,
            "is_completed": self.is_completed,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "feedback_status": self.feedback_status,
            "feedback_comment": self.feedback_comment,
            "feedback_at": self.feedback_at.isoformat() if self.feedback_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f"<Suggestion {self.id}: {self.emotion} - {self.suggestion_text} ({self.feedback_status})>"


class SuggestionFeedback(db.Model):
    """
    Dedicated Feedback Model for tracking Accept/Reject/Comment user feedback
    on wellness recommendations (Milestone 3).
    """
    __tablename__ = "suggestion_feedback"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id", ondelete="CASCADE"),
        nullable=True,
        index=True
    )
    suggestion_id = db.Column(
        db.Integer,
        db.ForeignKey("suggestions.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    recommendation_text = db.Column(db.String(500), nullable=False)
    feedback_status = db.Column(db.String(20), nullable=False)  # 'accepted', 'rejected'
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "feedback_id": self.id,
            "user_id": self.user_id,
            "suggestion_id": self.suggestion_id,
            "recommendation_id": self.suggestion_id,
            "recommendation_text": self.recommendation_text,
            "report_data": self.recommendation_text,
            "feedback_status": self.feedback_status,
            "comment": self.comment,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

    @property
    def report_data(self):
        return self.recommendation_text

    @property
    def recommendation_id(self):
        return self.suggestion_id

    def __repr__(self):
        return f"<SuggestionFeedback {self.id}: {self.feedback_status} - {self.recommendation_text[:30]}>"


# Mentor-specified alias for Milestone 3 (User feedback table)
UserFeedback = SuggestionFeedback
