"""Export endpoints — DOCX, PDF, XLSX."""
from flask import Blueprint, Response, request
from flask_jwt_extended import jwt_required

from ..errors import APIError
from ..extensions import db
from ..models import Project, Role
from ..services.exporters.docx_exporter import export_docx
from ..services.exporters.pdf_exporter import export_pdf
from ..services.exporters.xlsx_exporter import export_xlsx
from ..services.financial_engine import financing_plan_summary
from ..utils.auth import current_user

bp = Blueprint("exports", __name__)


def _check_access(project: Project) -> None:
    user = current_user()
    if user.role == Role.DIRECTION.value:
        return
    if user.role == Role.CONSULTANT.value and project.consultant_id == user.id:
        return
    if user.role == Role.CLIENT.value and project.client_id == user.id:
        if project.status != "APPROVED":
            raise APIError("Project not yet approved for export", code="not_approved", status=403)
        return
    raise APIError("Forbidden", status=403, code="forbidden")


def _payload(project: Project) -> dict:
    years = [r.to_dict() for r in sorted(project.financial_results, key=lambda r: r.year_index)]
    return {
        "id": project.id,
        "name": project.name,
        "sector": project.sector,
        "description": project.description,
        "status": project.status,
        "client": project.client.to_dict() if project.client else None,
        "consultant": project.consultant.to_dict() if project.consultant else None,
        "hypothesis": project.hypothesis.to_dict() if project.hypothesis else None,
        "questionnaire": project.questionnaire.to_dict() if project.questionnaire else None,
        "business_plan": project.latest_business_plan.to_dict() if project.latest_business_plan else None,
        "financials": {"years": years, "financing_plan": financing_plan_summary(project.hypothesis.to_dict() if project.hypothesis else {})},
    }


@bp.get("/<int:project_id>/export")
@jwt_required()
def export(project_id: int):
    fmt = (request.args.get("format") or "").lower()
    if fmt not in {"docx", "pdf", "xlsx"}:
        raise APIError("format must be one of docx, pdf, xlsx")
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    _check_access(project)
    payload = _payload(project)

    if fmt == "docx":
        data = export_docx(payload, payload["financials"])
        mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        filename = f"{project.name.replace(' ', '_')}_business_plan.docx"
    elif fmt == "pdf":
        data = export_pdf(payload, payload["financials"])
        mime = "application/pdf"
        filename = f"{project.name.replace(' ', '_')}_business_plan.pdf"
    else:
        data = export_xlsx(payload, payload["financials"])
        mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        filename = f"{project.name.replace(' ', '_')}_financial.xlsx"

    return Response(
        data,
        mimetype=mime,
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )
