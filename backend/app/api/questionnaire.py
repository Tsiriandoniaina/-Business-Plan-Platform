"""Questionnaire endpoints (nested under /projects)."""
from datetime import datetime

from flask import Blueprint, jsonify, request

from ..errors import APIError
from ..extensions import db
from ..models import Project, ProjectStatus, Questionnaire, Role
from ..utils.audit import log_action
from ..utils.auth import current_user, jwt_required, role_required

bp = Blueprint("questionnaire", __name__)


def _get_project_or_404(project_id: int) -> Project:
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    return project


def _ensure_can_edit(project: Project) -> None:
    user = current_user()
    if user.role == Role.DIRECTION.value:
        return
    if user.role == Role.CONSULTANT.value and project.consultant_id == user.id:
        return
    if user.role == Role.CLIENT.value and project.client_id == user.id:
        return
    raise APIError("Forbidden", status=403, code="forbidden")


@bp.get("/<int:project_id>/questionnaire")
@jwt_required()
def get_questionnaire(project_id: int):
    project = _get_project_or_404(project_id)
    user = current_user()
    if user.role == Role.CLIENT.value and project.client_id != user.id:
        raise APIError("Forbidden", status=403, code="forbidden")
    if user.role == Role.CONSULTANT.value and project.consultant_id != user.id:
        raise APIError("Forbidden", status=403, code="forbidden")
    if not project.questionnaire:
        project.questionnaire = Questionnaire(project_id=project.id, data={})
        db.session.commit()
    return jsonify({"data": project.questionnaire.to_dict()})


@bp.put("/<int:project_id>/questionnaire")
@jwt_required()
def update_questionnaire(project_id: int):
    project = _get_project_or_404(project_id)
    _ensure_can_edit(project)
    data = request.get_json(silent=True) or {}
    answers = data.get("data") or {}
    if not isinstance(answers, dict):
        raise APIError("`data` must be an object")

    if not project.questionnaire:
        project.questionnaire = Questionnaire(project_id=project.id, data={})
    project.questionnaire.data = answers
    project.questionnaire.completed_at = datetime.utcnow()
    if project.status == ProjectStatus.DRAFT.value:
        project.status = ProjectStatus.IN_PROGRESS.value
    db.session.commit()
    log_action("update_questionnaire", "project", project.id)
    return jsonify({"data": project.questionnaire.to_dict()})


@bp.post("/<int:project_id>/questionnaire/complete")
@role_required(Role.CONSULTANT.value)
def mark_complete(project_id: int):
    project = _get_project_or_404(project_id)
    _ensure_can_edit(project)
    if not project.questionnaire:
        raise APIError("Questionnaire is empty", code="empty_questionnaire", status=400)
    project.questionnaire.completed_at = datetime.utcnow()
    db.session.commit()
    return jsonify({"data": project.questionnaire.to_dict()})
