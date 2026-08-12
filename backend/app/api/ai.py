"""AI endpoints — triggers generation of business plan sections."""
from flask import Blueprint, current_app, jsonify, request
from flask_jwt_extended import jwt_required

from ..errors import APIError
from ..extensions import db
from ..models import Project, Role
from ..models.business_plan import BPSection, BPSource
from ..services.ai_service import generate_full_business_plan, generate_section
from ..services.financial_engine import financing_plan_summary
from ..utils.audit import log_action
from ..utils.auth import current_user, role_required

bp = Blueprint("ai", __name__)


def _build_project_payload(project: Project) -> dict:
    return {
        "id": project.id,
        "name": project.name,
        "sector": project.sector,
        "description": project.description,
        "questionnaire": (project.questionnaire.data if project.questionnaire else {}),
    }


def _financial_payload(project: Project) -> dict:
    years = [r.to_dict() for r in sorted(project.financial_results, key=lambda r: r.year_index)]
    hyp = project.hypothesis.to_dict() if project.hypothesis else {}
    return {
        "hypotheses": hyp,
        "years": years,
        "financing_plan": financing_plan_summary(hyp),
    }


@bp.post("/<int:project_id>/business-plan/generate")
@role_required(Role.CONSULTANT.value)
def generate_business_plan(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    if project.consultant_id != current_user().id and current_user().role != Role.DIRECTION.value:
        raise APIError("Forbidden", status=403, code="forbidden")
    if not project.questionnaire or not project.questionnaire.data:
        raise APIError("Le questionnaire doit être complété", code="empty_questionnaire", status=400)
    if not project.financial_results:
        raise APIError("Le moteur financier doit être lancé d'abord", code="missing_financials", status=400)

    project_payload = _build_project_payload(project)
    financial_payload = _financial_payload(project)

    sections = generate_full_business_plan(project_payload, financial_payload)

    # Save or update latest business plan
    bp_record = project.latest_business_plan
    if bp_record is None:
        from ..models import BusinessPlan

        bp_record = BusinessPlan(
            project_id=project.id,
            version=1,
            status="DRAFT",
            sections=sections,
        )
        db.session.add(bp_record)
    else:
        bp_record.sections = sections
        bp_record.version += 1
    db.session.commit()
    log_action("generate_business_plan", "project", project.id)
    return jsonify({"data": bp_record.to_dict()})


@bp.post("/<int:project_id>/business-plan/regenerate-section")
@role_required(Role.CONSULTANT.value)
def regenerate_section(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    if project.consultant_id != current_user().id and current_user().role != Role.DIRECTION.value:
        raise APIError("Forbidden", status=403, code="forbidden")
    data = request.get_json(silent=True) or {}
    section = data.get("section")
    if section not in [s.value for s in BPSection]:
        raise APIError(f"Invalid section. Must be one of {[s.value for s in BPSection]}")

    content = generate_section(
        section,
        _build_project_payload(project),
        _financial_payload(project),
    )
    bp_record = project.latest_business_plan
    if not bp_record:
        raise APIError("Generate the business plan first", code="no_bp", status=400)
    sections = dict(bp_record.sections or {})
    sections[section] = {
        "content": content,
        "source": BPSource.AI.value,
        "updated_at": __import__("datetime").datetime.utcnow().isoformat(),
    }
    bp_record.sections = sections
    db.session.commit()
    log_action("regenerate_section", "project", project.id, {"section": section})
    return jsonify({"data": bp_record.to_dict()})
