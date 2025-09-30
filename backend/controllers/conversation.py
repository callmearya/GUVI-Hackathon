from __future__ import annotations

from datetime import datetime
from typing import List

import httpx
from flask import Blueprint, current_app, jsonify, request, abort
from flask_jwt_extended import get_jwt_identity, jwt_required

from ..extensions import db
from ..models import ConversationTurn, CrisisEvent, TherapySession, User
from ..schemas import MessageSchema
from pydantic import ValidationError
from ..services import ClaudeTherapist, CrisisDetector

conversation_bp = Blueprint("conversation", __name__)


def _get_user() -> User:
    identity = get_jwt_identity()
    user = User.query.get(identity)
    if not user:
        abort(404, description="User not found")
    return user


def _ensure_session(user: User, session_id: str | None) -> TherapySession:
    limit_minutes: int = current_app.config["MAX_SESSION_DURATION_MINUTES"]
    if session_id:
        session = TherapySession.query.filter_by(id=session_id, user_id=user.id).first()
        if session and session.has_expired(limit_minutes):
            session.mark_end("duration_limit")
            db.session.commit()
            session = None
    else:
        session = None

    if not session:
        session = TherapySession(user=user, locale=f"{user.preferred_language}-IN")
        db.session.add(session)
        db.session.commit()
    return session


@conversation_bp.post("/message")
@jwt_required()
def send_message():
    try:
        payload = MessageSchema.model_validate(request.get_json() or {})
    except ValidationError as exc:
        return jsonify({"error": exc.errors()}), 400
    user = _get_user()
    session = _ensure_session(user, payload.session_id)

    conversational_history: List[ConversationTurn] = (
        ConversationTurn.query.filter_by(session_id=session.id)
        .order_by(ConversationTurn.created_at.asc())
        .all()
    )

    # Enforce session duration limit before accepting message
    if session.has_expired(current_app.config["MAX_SESSION_DURATION_MINUTES"]):
        session.mark_end("duration_limit")
        db.session.commit()
        return jsonify({"error": "Session limit reached. Please start a new session."}), 403

    user_turn = ConversationTurn(
        session=session,
        sender="user",
        message=payload.message,
        language=user.preferred_language,
        meta=payload.metadata,
    )
    db.session.add(user_turn)
    db.session.flush()

    crisis_detector = CrisisDetector(current_app.config.get("EMERGENCY_CONTACTS", {}))
    assessment = crisis_detector.analyze(payload.message, metadata=payload.metadata)

    if assessment.response_time_ms > 30000:
        current_app.logger.warning("Crisis detector exceeded SLA: %sms", assessment.response_time_ms)

    therapist = ClaudeTherapist(
        api_key=current_app.config.get("CLAUDE_API_KEY", ""),
        model=current_app.config.get("CLAUDE_MODEL", "claude-3-sonnet-20240229"),
    )

    formatted_history = [
        {"role": "assistant" if turn.sender == "assistant" else "user", "content": turn.message}
        for turn in conversational_history
    ] + [{"role": "user", "content": payload.message}]

    ai_response = therapist.generate_reply(formatted_history, user_profile={
        "id": user.id,
        "full_name": user.full_name,
        "preferred_language": user.preferred_language,
    })

    assistant_turn = ConversationTurn(
        session=session,
        sender="assistant",
        message=ai_response["reply"],
        language=ai_response["language"],
        meta={"model": ai_response.get("model"), "timestamp": ai_response.get("timestamp")},
    )
    db.session.add(assistant_turn)

    session.last_activity_at = datetime.utcnow()

    remaining_seconds = max(0, int((current_app.config["MAX_SESSION_DURATION_MINUTES"] * 60) - (datetime.utcnow() - session.started_at).total_seconds()))

    response_payload = {
        "session_id": session.id,
        "session_started_at": session.started_at.isoformat() + "Z",
        "remaining_seconds": remaining_seconds,
        "reply": ai_response["reply"],
        "language": ai_response["language"],
        "assessment": assessment.as_dict(),
        "emergency_contacts": current_app.config.get("EMERGENCY_CONTACTS", {}),
    }

    if crisis_detector.requires_escalation(assessment):
        crisis_event = CrisisEvent(
            user_id=user.id,
            session_id=session.id,
            trigger_turn_id=user_turn.id,
            severity=assessment.severity,
            assessment=assessment.as_dict(),
        )
        db.session.add(crisis_event)
        db.session.commit()
        _trigger_escalation(
            user,
            session,
            assessment.as_dict(),
            current_app.config.get("CRISIS_ESCALATION_WEBHOOK"),
        )
        response_payload["escalated"] = True
    else:
        db.session.commit()
        response_payload["escalated"] = False

    return jsonify(response_payload)


def _trigger_escalation(user: User, session: TherapySession, assessment: dict, webhook_url: str | None):
    payload = {
        "user": {
            "id": user.id,
            "name": user.full_name,
            "email": user.email,
            "language": user.preferred_language,
        },
        "session": {
            "id": session.id,
            "started_at": session.started_at.isoformat() + "Z",
        },
        "assessment": assessment,
        "contacts": current_app.config.get("EMERGENCY_CONTACTS", {}),
    }
    if webhook_url:
        try:
            response = httpx.post(webhook_url, json=payload, timeout=5.0)
            response.raise_for_status()
        except httpx.HTTPError as exc:
            current_app.logger.error("Failed to notify crisis webhook: %s", exc)
    else:
        current_app.logger.info("Crisis escalation payload prepared: %s", payload)
