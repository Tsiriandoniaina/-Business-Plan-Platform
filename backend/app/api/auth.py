"""Auth endpoints: login, refresh, me."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required

from ..errors import APIError
from ..extensions import db
from ..models import User, Role
from ..utils.audit import log_action
from ..utils.auth import current_user

bp = Blueprint("auth", __name__)


@bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or not password:
        raise APIError("Email and password are required", status=400, code="missing_credentials")

    user = User.query.filter(db.func.lower(User.email) == email).first()
    if not user or not user.check_password(password):
        raise APIError("Invalid credentials", status=401, code="invalid_credentials")
    if not user.is_active:
        raise APIError("Account is disabled", status=403, code="account_disabled")

    access = create_access_token(identity=str(user.id))
    refresh = create_refresh_token(identity=str(user.id))
    log_action("login", "user", user.id)
    return jsonify({"data": {"access_token": access, "refresh_token": refresh, "user": user.to_dict()}})


@bp.post("/refresh")
@jwt_required(refresh=True)
def refresh():
    user = current_user()
    access = create_access_token(identity=str(user.id))
    return jsonify({"data": {"access_token": access}})


@bp.get("/me")
@jwt_required()
def me():
    user = current_user()
    return jsonify({"data": user.to_dict()})
