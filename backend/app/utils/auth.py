"""Auth utilities — RBAC decorators."""
from functools import wraps

from flask import g
from flask_jwt_extended import get_jwt_identity, jwt_required

from ..errors import APIError
from ..extensions import db
from ..models import User


def current_user() -> User:
    """Return the user attached to the current request (cached in `g`)."""
    if "user" not in g:
        identity = get_jwt_identity()
        if not identity:
            raise APIError("Unauthenticated", status=401, code="unauthenticated")
        user = db.session.get(User, int(identity))
        if not user or not user.is_active:
            raise APIError("User not found or inactive", status=401, code="unauthenticated")
        g.user = user
    return g.user


def role_required(*roles: str):
    """Allow access only to users whose role is in `roles`."""

    def decorator(fn):
        @wraps(fn)
        @jwt_required()
        def wrapper(*args, **kwargs):
            user = current_user()
            if user.role not in roles:
                raise APIError(
                    "Forbidden: insufficient role",
                    status=403,
                    code="forbidden",
                    details={"required": list(roles), "actual": user.role},
                )
            return fn(*args, **kwargs)

        return wrapper

    return decorator


# Backwards compatible alias
def require_role(*roles: str):
    return role_required(*roles)
