"""Project CRUD + workflow."""
from flask import Blueprint, jsonify, request

from ..errors import APIError
from ..extensions import db
from ..models import Project, ProjectStatus, Questionnaire, Role, User
from ..utils.audit import log_action
from ..utils.auth import current_user, jwt_required, role_required

bp = Blueprint("projects", __name__)


def _ensure_consultant():
    user = current_user()
    if user.role not in (Role.CONSULTANT.value, Role.DIRECTION.value):
        raise APIError("Only consultants and direction can create projects", status=403, code="forbidden")
    return user


def _ensure_can_view(project: Project) -> None:
    user = current_user()
    if user.role == Role.DIRECTION.value:
        return
    if user.role == Role.CONSULTANT.value and project.consultant_id == user.id:
        return
    if user.role == Role.CLIENT.value and project.client_id == user.id:
        return
    raise APIError("Forbidden", status=403, code="forbidden")


def _ensure_can_edit(project: Project) -> None:
    user = current_user()
    if user.role == Role.DIRECTION.value:
        return
    if user.role == Role.CONSULTANT.value and project.consultant_id == user.id:
        return
    raise APIError("Only the assigned consultant can edit this project", status=403, code="forbidden")


@bp.get("")
@jwt_required()
def list_projects():
    user = current_user()
    q = Project.query
    if user.role == Role.CLIENT.value:
        q = q.filter(Project.client_id == user.id)
    elif user.role == Role.CONSULTANT.value:
        q = q.filter(Project.consultant_id == user.id)
    status = request.args.get("status")
    if status:
        q = q.filter(Project.status == status.upper())
    items = q.order_by(Project.updated_at.desc()).all()
    return jsonify({"data": [p.to_dict() for p in items]})


@bp.post("")
@role_required(Role.CONSULTANT.value, Role.DIRECTION.value)
def create_project():
    user = _ensure_consultant()
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    if not name:
        raise APIError("name is required")

    client_id = data.get("client_id")
    consultant_id = data.get("consultant_id") or user.id

    # default: create a new client account on the fly if `client_email` provided
    if not client_id:
        client_email = (data.get("client_email") or "").strip().lower()
        client_name = (data.get("client_name") or "").strip() or "Client"
        if not client_email:
            raise APIError("client_id or client_email is required")
        client = User.query.filter(db.func.lower(User.email) == client_email).first()
        if not client:
            client = User(
                email=client_email,
                full_name=client_name,
                role=Role.CLIENT.value,
                is_active=True,
            )
            client.set_password("Client123!")  # temporary; client can change later
            db.session.add(client)
            db.session.flush()
        client_id = client.id

    project = Project(
        name=name,
        sector=data.get("sector"),
        description=data.get("description"),
        client_id=client_id,
        consultant_id=consultant_id,
        status=ProjectStatus.DRAFT.value,
    )
    db.session.add(project)
    db.session.flush()

    # create empty questionnaire
    project.questionnaire = Questionnaire(project_id=project.id, data={})

    db.session.commit()
    log_action("create_project", "project", project.id, {"name": name})
    return jsonify({"data": project.to_dict(with_relations=True)}), 201


@bp.get("/<int:project_id>")
@jwt_required()
def get_project(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    _ensure_can_view(project)
    return jsonify({"data": project.to_dict(with_relations=True)})


@bp.patch("/<int:project_id>")
@role_required(Role.CONSULTANT.value, Role.DIRECTION.value)
def update_project(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    _ensure_can_edit(project)
    data = request.get_json(silent=True) or {}
    for field in ("name", "sector", "description"):
        if field in data:
            setattr(project, field, data[field])
    db.session.commit()
    log_action("update_project", "project", project.id)
    return jsonify({"data": project.to_dict(with_relations=True)})


@bp.post("/<int:project_id>/submit")
@role_required(Role.CONSULTANT.value)
def submit_for_validation(project_id: int):
    project = db.session.get(Project, project_id)
    if not project:
        raise APIError("Project not found", status=404, code="not_found")
    _ensure_can_edit(project)

    if not project.questionnaire or not project.questionnaire.completed_at:
        raise APIError("Le questionnaire doit être complété avant la soumission", code="incomplete_questionnaire", status=400)
    if not project.hypothesis:
        raise APIError("Les hypothèses doivent être saisies avant la soumission", code="missing_hypotheses", status=400)
    if not project.financial_results:
        raise APIError("Le moteur financier doit être exécuté avant la soumission", code="missing_financials", status=400)
    if not project.latest_business_plan:
        raise APIError("Le business plan doit être généré avant la soumission", code="missing_bp", status=400)

    project.status = ProjectStatus.SUBMITTED.value
    db.session.commit()
    log_action("submit_project", "project", project.id)
    return jsonify({"data": project.to_dict()})
