"""Validation endpoints (direction only)."""
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ..errors import APIError
from ..extensions import db
from ..models import Project, ProjectStatus, Role, Validation, ValidationDecision
from ..utils.audit import log_action
from ..utils.auth import current_user, role_required

bp = Blueprint("validation", __name__)


@bp.get("/<int:project_id>/validations")
@jwt_required()
def list_validations(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    return jsonify({"data": [v.to_dict() for v in project.validations]})


@bp.post("/<int:project_id>/validate")
@role_required(Role.DIRECTION.value)
def validate_project(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    if project.status != ProjectStatus.SUBMITTED.value:
        raise APIError("Project is not submitted", code="not_submitted", status=400)

    data = request.get_json(silent=True) or {}
    decision = (data.get("decision") or "").upper()
    if decision not in (ValidationDecision.APPROVED.value, ValidationDecision.REJECTED.value):
        raise APIError("decision must be APPROVED or REJECTED")
    comments = (data.get("comments") or "").strip()

    v = Validation(
        project_id=project.id,
        director_id=current_user().id,
        decision=decision,
        comments=comments,
    )
    db.session.add(v)
    project.status = (
        ProjectStatus.APPROVED.value if decision == ValidationDecision.APPROVED.value
        else ProjectStatus.IN_PROGRESS.value
    )
    db.session.commit()
    log_action("validate_project", "project", project.id, {"decision": decision})
    return jsonify({"data": {"validation": v.to_dict(), "project": project.to_dict()}})
