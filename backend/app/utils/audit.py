"""Audit log helper."""
from typing import Any, Optional

from flask import g
from flask_jwt_extended import get_jwt_identity

from ..extensions import db
from ..models import AuditLog, User


def log_action(action: str, entity_type: str, entity_id: Optional[int] = None, payload: Optional[dict] = None) -> None:
    """Persist an audit log entry. Silently no-op if no request context."""
    try:
        user_id: Optional[int] = None
        try:
            identity = get_jwt_identity()
            if identity is not None:
                user_id = int(identity)
        except Exception:
            user_id = None
        entry = AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            payload=payload,
        )
        db.session.add(entry)
        db.session.commit()
    except Exception:
        db.session.rollback()
        # never fail the main request just because of audit
