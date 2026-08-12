"""Financial computation endpoints."""
from flask import Blueprint, jsonify, request

from ..errors import APIError
from ..extensions import db
from ..models import FinancialResult, Project, Role
from ..services.financial_engine import financing_plan_summary, run_financial_model
from ..utils.audit import log_action
from ..utils.auth import current_user, jwt_required, role_required

bp = Blueprint("financial", __name__)


def _get_project(project_id: int) -> Project:
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    return project


@bp.get("/<int:project_id>/financial")
@jwt_required()
def get_financial(project_id: int):
    project = _get_project(project_id)
    user = current_user()
    if user.role == Role.CLIENT.value and project.client_id != user.id:
        raise APIError("Forbidden", status=403, code="forbidden")
    if user.role == Role.CONSULTANT.value and project.consultant_id != user.id:
        raise APIError("Forbidden", status=403, code="forbidden")
    results = sorted(project.financial_results, key=lambda r: r.year_index)
    return jsonify(
        {
            "data": {
                "years": [r.to_dict() for r in results],
                "financing_plan": financing_plan_summary(project.hypothesis.to_dict() if project.hypothesis else {}),
            }
        }
    )


@bp.post("/<int:project_id>/financial/run")
@role_required(Role.CONSULTANT.value)
def run_financial(project_id: int):
    project = _get_project(project_id)
    if not project.hypothesis:
        raise APIError("Hypotheses must be set first", code="missing_hypotheses", status=400)
    hypothesis = project.hypothesis.to_dict()

    results = run_financial_model(hypothesis)

    # wipe and reinsert
    FinancialResult.query.filter_by(project_id=project.id).delete()
    db.session.flush()
    for r in results:
        # `year_label` est calculé par YearlyResult ET par FinancialResult.to_dict() ;
        # ce n'est pas une colonne du modèle, il faut donc l'exclure avant construction.
        payload = {k: v for k, v in r.to_dict().items() if k != "year_label"}
        fr = FinancialResult(project_id=project.id, **payload)
        db.session.add(fr)
    db.session.commit()
    log_action("run_financial_model", "project", project.id)
    stored = sorted(project.financial_results, key=lambda x: x.year_index)
    return jsonify(
        {
            "data": {
                "years": [r.to_dict() for r in stored],
                "financing_plan": financing_plan_summary(hypothesis),
            }
        }
    )
