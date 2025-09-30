from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field, constr


class RegisterSchema(BaseModel):
    email: EmailStr
    password: constr(min_length=8)
    full_name: constr(min_length=2, max_length=120)
    preferred_language: constr(min_length=2, max_length=10) = "en"


class LoginSchema(BaseModel):
    email: EmailStr
    password: constr(min_length=8)


class MessageSchema(BaseModel):
    message: constr(min_length=1, max_length=2000)
    session_id: Optional[str] = None
    metadata: dict = Field(default_factory=dict)


class MoodLogSchema(BaseModel):
    mood: constr(min_length=2, max_length=32)
    intensity: int = Field(ge=1, le=10)
    note: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


class WellnessFeedbackSchema(BaseModel):
    feedback: dict = Field(default_factory=dict)


class UpdatePlanSchema(BaseModel):
    plan: dict
