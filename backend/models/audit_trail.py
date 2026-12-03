from datetime import datetime, timezone
from backend.models.database import db


def utc_now():
    return datetime.now(timezone.utc)


class AuditTrail(db.Model):
    """
    Milestone 3 Audit Trail Model.
    Tracks user journal submissions, AI emotion analysis triggers, and generated recommendations.
    Combines user ID, username, journal ID, journal text, and model recommendations.
    
    Foreign Keys:
      - user_id -> users(id) ON DELETE CASCADE
      - journal_id -> journal_entries(id) ON DELETE CASCADE
    """
    __tablename__ = "audit_trails"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    username = db.Column(db.String(64), nullable=True, index=True)
    journal_id = db.Column(db.Integer, db.ForeignKey("journal_entries.id", ondelete="CASCADE"), nullable=False, index=True)
    journal_text = db.Column(db.Text, nullable=False)
    primary_emotion = db.Column(db.String(50), nullable=True)
    recommendation = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now, index=True)

    # Relationships
    user = db.relationship("User", backref=db.backref("audit_trails", cascade="all, delete-orphan", lazy="dynamic"))
    journal = db.relationship("JournalEntry", backref=db.backref("audit_trails", cascade="all, delete-orphan", lazy="dynamic"))

    def to_dict(self):
        return {
            "id": self.id,
            "audit_id": self.id,
            "user_id": self.user_id,
            "username": self.username,
            "journal_id": self.journal_id,
            "journal_text": self.journal_text,
            "primary_emotion": self.primary_emotion,
            "recommendation": self.recommendation,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f"<AuditTrail {self.id}: User={self.username} (ID:{self.user_id}) JID={self.journal_id}>"
