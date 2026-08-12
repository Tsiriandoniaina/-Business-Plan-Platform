"""Business plan retrieval + manual edits."""
from datetime import datetime

from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required

from ..errors import APIError
from ..extensions import db
from ..models import BusinessPlan, Project, Role
from ..models.business_plan import BPSection
from ..utils.audit import log_action
from ..utils.auth import current_user, role_required

bp = Blueprint("business_plan", __name__)


@bp.get("/<int:project_id>/business-plan")
@jwt_required()
def get_business_plan(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    user = current_user()
    if user.role == Role.CLIENT.value and project.client_id != user.id:
        raise APIError("Forbidden", status=403, code="forbidden")
    if user.role == Role.CONSULTANT.value and project.consultant_id != user.id:
        raise APIError("Forbidden", status=403, code="forbidden")
    bp_record = project.latest_business_plan
    if not bp_record:
        return jsonify({"data": None})
    return jsonify({"data": bp_record.to_dict()})


@bp.patch("/<int:project_id>/business-plan/sections/<string:section_key>")
@role_required(Role.CONSULTANT.value)
def update_section(project_id: int, section_key: str):
    if section_key not in [s.value for s in BPSection]:
        raise APIError("Invalid section key")
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    if project.consultant_id != current_user().id and current_user().role != Role.DIRECTION.value:
        raise APIError("Forbidden", status=403, code="forbidden")
    data = request.get_json(silent=True) or {}
    content = data.get("content")
    if content is None:
        raise APIError("content is required")

    bp_record = project.latest_business_plan
    if not bp_record:
        raise APIError("Business plan not generated yet", code="no_bp", status=400)
    sections = dict(bp_record.sections or {})
    sections[section_key] = {
        "content": content,
        "source": "HUMAN",
        "updated_at": datetime.utcnow().isoformat(),
    }
    bp_record.sections = sections
    db.session.commit()
    log_action("edit_section", "project", project.id, {"section": section_key, "source": "HUMAN"})
    return jsonify({"data": bp_record.to_dict()})
