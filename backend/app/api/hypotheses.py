"""Hypothesis endpoints (nested under /projects)."""
from flask import Blueprint, jsonify, request

from ..errors import APIError
from ..extensions import db
from ..models import Hypothesis, Project, Role
from ..utils.audit import log_action
from ..utils.auth import current_user, jwt_required, role_required

bp = Blueprint("hypotheses", __name__)


@bp.get("/<int:project_id>/hypotheses")
@jwt_required()
def get_hypotheses(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    user = current_user()
    if user.role == Role.CLIENT.value and project.client_id != user.id:
        raise APIError("Forbidden", status=403, code="forbidden")
    if not project.hypothesis:
        project.hypothesis = Hypothesis(project_id=project.id)
        db.session.commit()
    return jsonify({"data": project.hypothesis.to_dict()})


@bp.put("/<int:project_id>/hypotheses")
@role_required(Role.CONSULTANT.value, Role.DIRECTION.value)
def update_hypotheses(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    user = current_user()
    if user.role == Role.CONSULTANT.value and project.consultant_id != user.id:
        raise APIError("Forbidden", status=403, code="forbidden")

    data = request.get_json(silent=True) or {}
    if not project.hypothesis:
        project.hypothesis = Hypothesis(project_id=project.id)

    h = project.hypothesis
    for field in (
        "horizon_years",
        "currency",
        "initial_revenue",
        "growth_rate",
        "revenue_segments",
        "fixed_costs_yearly",
        "variable_cost_ratio",
        "initial_investment",
        "investment_lifespan_years",
        "depreciation_years",
        "equity",
        "loan_amount",
        "loan_rate",
        "loan_duration_years",
        "grace_period_months",
        "dso_days",
        "dpo_days",
        "inventory_days",
        "tax_rate",
    ):
        if field in data:
            value = data[field]
            if field in ("currency",):
                h.__setattr__(field, value)
            elif field == "revenue_segments":
                h.__setattr__(field, value or [])
            else:
                try:
                    h.__setattr__(field, float(value) if value is not None else 0.0)
                except (TypeError, ValueError):
                    raise APIError(f"Invalid numeric value for {field}")
            if field == "horizon_years":
                h.__setattr__(field, int(value))

    db.session.commit()
    log_action("update_hypotheses", "project", project.id)
    return jsonify({"data": h.to_dict()})
