from __future__ import annotations

from datetime import datetime, timedelta
from uuid import uuid4

from argon2 import PasswordHasher
from sqlalchemy.ext.hybrid import hybrid_property

from .crypto import EncryptedJSON, EncryptedText
from .extensions import db

password_hasher = PasswordHasher()


class BaseModel(db.Model):
    __abstract__ = True

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid4()))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)


class User(BaseModel):
    __tablename__ = "users"

    email = db.Column(db.String(255), unique=True, nullable=False)
    _password = db.Column("password", db.String(255), nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    preferred_language = db.Column(db.String(32), default="en")
    timezone = db.Column(db.String(64), default="Asia/Kolkata")
    consent_version = db.Column(db.String(32), default="v1")

    sessions = db.relationship("TherapySession", back_populates="user", lazy="dynamic")
    mood_logs = db.relationship("MoodLog", back_populates="user", lazy="dynamic")
    wellness_plan = db.relationship("WellnessPlan", uselist=False, back_populates="user")

    def set_password(self, raw_password: str) -> None:
        self._password = password_hasher.hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        try:
            return password_hasher.verify(self._password, raw_password)
        except Exception:
            return False


class TherapySession(BaseModel):
    __tablename__ = "therapy_sessions"

    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    started_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_activity_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    ended_at = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    ended_reason = db.Column(db.String(64))
    locale = db.Column(db.String(32), default="en-IN")

    user = db.relationship("User", back_populates="sessions")
    conversation_turns = db.relationship("ConversationTurn", back_populates="session", lazy="dynamic")

    @hybrid_property
    def duration_minutes(self) -> float:
        end_time = self.ended_at or datetime.utcnow()
        return (end_time - self.started_at).total_seconds() / 60

    def has_expired(self, limit_minutes: int) -> bool:
        return self.duration_minutes >= limit_minutes

    def mark_end(self, reason: str | None = None):
        self.ended_at = datetime.utcnow()
        self.is_active = False
        self.ended_reason = reason


class ConversationTurn(BaseModel):
    __tablename__ = "conversation_turns"

    session_id = db.Column(db.String(36), db.ForeignKey("therapy_sessions.id"), nullable=False)
    sender = db.Column(db.String(16), nullable=False)
    message = db.Column(EncryptedText, nullable=False)
    language = db.Column(db.String(32), default="en")
    meta = db.Column("metadata", db.JSON, default=dict)

    session = db.relationship("TherapySession", back_populates="conversation_turns")


class MoodLog(BaseModel):
    __tablename__ = "mood_logs"

    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    mood = db.Column(db.String(32), nullable=False)
    intensity = db.Column(db.Integer, nullable=False)
    note = db.Column(EncryptedText)
    tags = db.Column(db.JSON, default=list)

    user = db.relationship("User", back_populates="mood_logs")


class MeditationTrack(BaseModel):
    __tablename__ = "meditation_tracks"

    title = db.Column(db.String(255), nullable=False)
    description = db.Column(EncryptedText)
    duration_minutes = db.Column(db.Integer, nullable=False)
    language = db.Column(db.String(32), default="en")
    category = db.Column(db.String(64), default="mindfulness")
    media_url = db.Column(db.String(512), nullable=False)


class WellnessPlan(BaseModel):
    __tablename__ = "wellness_plans"

    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False, unique=True)
    goals = db.Column(EncryptedJSON, default=dict)
    weekly_focus = db.Column(EncryptedJSON, default=dict)
    last_reviewed_at = db.Column(db.DateTime)

    user = db.relationship("User", back_populates="wellness_plan")


class CrisisEvent(BaseModel):
    __tablename__ = "crisis_events"

    user_id = db.Column(db.String(36), db.ForeignKey("users.id"), nullable=False)
    session_id = db.Column(db.String(36), db.ForeignKey("therapy_sessions.id"))
    trigger_turn_id = db.Column(db.String(36), db.ForeignKey("conversation_turns.id"))
    severity = db.Column(db.String(32), nullable=False)
    assessment = db.Column(EncryptedJSON, nullable=False)
    resolved = db.Column(db.Boolean, default=False)
    acknowledged_at = db.Column(db.DateTime)

    user = db.relationship("User")
    session = db.relationship("TherapySession")
    trigger_turn = db.relationship("ConversationTurn")
