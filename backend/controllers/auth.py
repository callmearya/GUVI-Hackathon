from __future__ import annotations

from flask import Blueprint, jsonify, request
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    jwt_required,
)

from ..extensions import db
from ..models import TherapySession, User
from ..schemas import LoginSchema, RegisterSchema
from pydantic import ValidationError

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    try:
        payload = RegisterSchema.model_validate(request.get_json() or {})
    except ValidationError as exc:
        return jsonify({"error": exc.errors()}), 400
    if User.query.filter_by(email=payload.email.lower()).first():
        return jsonify({"error": "Email already registered"}), 400

    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name,
        preferred_language=payload.preferred_language,
    )
    user.set_password(payload.password)
    db.session.add(user)
    db.session.commit()

    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)
    return (
        jsonify(
            {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "full_name": user.full_name,
                    "preferred_language": user.preferred_language,
                },
            }
        ),
        201,
    )


@auth_bp.post("/login")
def login():
    try:
        payload = LoginSchema.model_validate(request.get_json() or {})
    except ValidationError as exc:
        return jsonify({"error": exc.errors()}), 400
    user = User.query.filter_by(email=payload.email.lower()).first()
    if not user or not user.check_password(payload.password):
        return jsonify({"error": "Invalid credentials"}), 401

    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)

    return jsonify(
        {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "user": {
                "id": user.id,
                "email": user.email,
                "full_name": user.full_name,
                "preferred_language": user.preferred_language,
            },
        }
    )


@auth_bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    identity = get_jwt_identity()
    access_token = create_access_token(identity=identity)
    return jsonify({"access_token": access_token})


@auth_bp.get("/me")
@jwt_required()
def me():
    identity = get_jwt_identity()
    user = User.query.get(identity)
    if not user:
        return jsonify({"error": "User not found"}), 404
    active_session = (
        TherapySession.query.filter_by(user_id=user.id, is_active=True)
        .order_by(TherapySession.started_at.desc())
        .first()
    )
    return jsonify(
        {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "preferred_language": user.preferred_language,
            "active_session": active_session.id if active_session else None,
        }
    )
