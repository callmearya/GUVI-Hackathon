from __future__ import annotations

from datetime import datetime

from flask import Blueprint, jsonify, request, abort
from flask_jwt_extended import get_jwt_identity, jwt_required

from ..extensions import db
from ..models import MeditationTrack, MoodLog, User, WellnessPlan
from ..schemas import MoodLogSchema, UpdatePlanSchema, WellnessFeedbackSchema
from ..services import WellnessService
from pydantic import ValidationError

wellness_bp = Blueprint("wellness", __name__)


@wellness_bp.get("/mood")
@jwt_required()
def list_mood_logs():
    user = _get_user()
    logs = (
        MoodLog.query.filter_by(user_id=user.id)
        .order_by(MoodLog.created_at.desc())
        .limit(30)
        .all()
    )
    return jsonify(
        [
            {
                "id": log.id,
                "mood": log.mood,
                "intensity": log.intensity,
                "note": log.note,
                "tags": log.tags,
                "created_at": log.created_at.isoformat() + "Z",
            }
            for log in logs
        ]
    )


@wellness_bp.post("/mood")
@jwt_required()
def create_mood_log():
    try:
        payload = MoodLogSchema.model_validate(request.get_json() or {})
    except ValidationError as exc:
        return jsonify({"error": exc.errors()}), 400
    user = _get_user()
    log = MoodLog(
        user_id=user.id,
        mood=payload.mood,
        intensity=payload.intensity,
        note=payload.note,
        tags=payload.tags,
    )
    db.session.add(log)
    db.session.commit()

    return jsonify({"id": log.id, "created_at": log.created_at.isoformat() + "Z"}), 201


@wellness_bp.get("/plan")
@jwt_required()
def get_plan():
    user = _get_user()
    service = WellnessService(default_language=user.preferred_language)
    plan = WellnessPlan.query.filter_by(user_id=user.id).first()

    if not plan:
        mood_logs = [
            {
                "mood": log.mood,
                "intensity": log.intensity,
                "note": log.note,
            }
            for log in user.mood_logs.order_by(MoodLog.created_at.asc()).all()
        ]
        generated = service.build_wellness_plan(mood_logs)
        plan = WellnessPlan(user_id=user.id, goals=generated, weekly_focus={"items": generated.get("weekly_focus", [])})
        db.session.add(plan)
        db.session.commit()
    return jsonify(
        {
            "id": plan.id,
            "goals": plan.goals,
            "weekly_focus": plan.weekly_focus,
            "last_reviewed_at": plan.last_reviewed_at.isoformat() + "Z" if plan.last_reviewed_at else None,
        }
    )


@wellness_bp.post("/plan")
@jwt_required()
def update_plan():
    try:
        payload = UpdatePlanSchema.model_validate(request.get_json() or {})
    except ValidationError as exc:
        return jsonify({"error": exc.errors()}), 400
    user = _get_user()
    plan = WellnessPlan.query.filter_by(user_id=user.id).first()
    if not plan:
        return jsonify({"error": "Plan not found"}), 404

    plan.goals = payload.plan
    plan.last_reviewed_at = datetime.utcnow()
    db.session.commit()

    return jsonify({"status": "updated"})


@wellness_bp.post("/plan/feedback")
@jwt_required()
def record_feedback():
    try:
        payload = WellnessFeedbackSchema.model_validate(request.get_json() or {})
    except ValidationError as exc:
        return jsonify({"error": exc.errors()}), 400
    user = _get_user()
    plan = WellnessPlan.query.filter_by(user_id=user.id).first()
    if not plan:
        return jsonify({"error": "Plan not found"}), 404

    service = WellnessService()
    plan.goals = service.update_plan(plan.goals or {}, payload.feedback)
    plan.last_reviewed_at = datetime.utcnow()
    db.session.commit()
    return jsonify({"status": "feedback_recorded"})


@wellness_bp.get("/meditations")
@jwt_required()
def list_meditations():
    user = _get_user()
    service = WellnessService(default_language=user.preferred_language)
    suggestions = service.suggest_meditations(user.preferred_language)

    db_tracks = (
        MeditationTrack.query.filter_by(language=user.preferred_language)
        .order_by(MeditationTrack.duration_minutes.asc())
        .all()
    )
    serialized_tracks = [
        {
            "id": track.id,
            "title": track.title,
            "description": track.description,
            "duration_minutes": track.duration_minutes,
            "language": track.language,
            "category": track.category,
            "media_url": track.media_url,
        }
        for track in db_tracks
    ]
    return jsonify({"suggested": suggestions, "library": serialized_tracks})


def _get_user() -> User:
    identity = get_jwt_identity()
    user = User.query.get(identity)
    if not user:
        abort(404, description="User not found")
    return user
