"""User management (direction)."""
from flask import Blueprint, jsonify, request

from ..errors import APIError
from ..extensions import db
from ..models import Role, User
from ..utils.audit import log_action
from ..utils.auth import role_required

bp = Blueprint("users", __name__)


@bp.get("")
@role_required(Role.DIRECTION.value)
def list_users():
    role = request.args.get("role")
    q = User.query
    if role:
        q = q.filter(User.role == role.upper())
    users = q.order_by(User.created_at.desc()).all()
    return jsonify({"data": [u.to_dict() for u in users]})


@bp.post("")
@role_required(Role.DIRECTION.value)
def create_user():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    full_name = (data.get("full_name") or "").strip()
    password = data.get("password") or ""
    role = (data.get("role") or Role.CLIENT.value).upper()

    if not email or not full_name or not password:
        raise APIError("email, full_name, password are required")
    if role not in [r.value for r in Role]:
        raise APIError(f"Invalid role. Must be one of {[r.value for r in Role]}")
    if User.query.filter(db.func.lower(User.email) == email).first():
        raise APIError("A user with this email already exists", status=409, code="conflict")

    user = User(email=email, full_name=full_name, role=role, is_active=True)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    log_action("create_user", "user", user.id, {"role": role})
    return jsonify({"data": user.to_dict()}), 201


@bp.patch("/<int:user_id>")
@role_required(Role.DIRECTION.value)
def update_user(user_id: int):
    user = db.session.get(User, user_id) or db.session.get(User, user_id)
    if user is None:
        raise APIError("User not found", status=404, code="not_found")
    data = request.get_json(silent=True) or {}
    if "full_name" in data:
        user.full_name = data["full_name"]
    if "is_active" in data:
        user.is_active = bool(data["is_active"])
    if "password" in data and data["password"]:
        user.set_password(data["password"])
    db.session.commit()
    log_action("update_user", "user", user.id)
    return jsonify({"data": user.to_dict()})
