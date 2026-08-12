"""Dashboard endpoints (direction)."""
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from sqlalchemy import func

from ..extensions import db
from ..models import Project, ProjectStatus, Role, User, Validation, ValidationDecision
from ..utils.auth import current_user, role_required

bp = Blueprint("dashboard", __name__)


@bp.get("/stats")
@role_required(Role.DIRECTION.value)
def stats():
    total_projects = Project.query.count()
    by_status = dict(
        db.session.query(Project.status, func.count(Project.id))
        .group_by(Project.status)
        .all()
    )
    consultants_count = User.query.filter_by(role=Role.CONSULTANT.value, is_active=True).count()
    clients_count = User.query.filter_by(role=Role.CLIENT.value, is_active=True).count()

    approvals = Validation.query.filter_by(decision=ValidationDecision.APPROVED.value).count()
    rejections = Validation.query.filter_by(decision=ValidationDecision.REJECTED.value).count()

    return jsonify(
        {
            "data": {
                "total_projects": total_projects,
                "by_status": {
                    "DRAFT": by_status.get(ProjectStatus.DRAFT.value, 0),
                    "IN_PROGRESS": by_status.get(ProjectStatus.IN_PROGRESS.value, 0),
                    "SUBMITTED": by_status.get(ProjectStatus.SUBMITTED.value, 0),
                    "APPROVED": by_status.get(ProjectStatus.APPROVED.value, 0),
                    "REJECTED": by_status.get(ProjectStatus.REJECTED.value, 0),
                },
                "consultants": consultants_count,
                "clients": clients_count,
                "validations": {"approved": approvals, "rejected": rejections},
            }
        }
    )


@bp.get("/queue")
@role_required(Role.DIRECTION.value)
def validation_queue():
    items = (
        Project.query.filter(Project.status == ProjectStatus.SUBMITTED.value)
        .order_by(Project.updated_at.asc())
        .all()
    )
    return jsonify({"data": [p.to_dict() for p in items]})
