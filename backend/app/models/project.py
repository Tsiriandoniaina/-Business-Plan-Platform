"""Project model — the business plan dossier."""
from __future__ import annotations

import enum
from datetime import datetime

from ..extensions import db


class ProjectStatus(str, enum.Enum):
    DRAFT = "DRAFT"
    IN_PROGRESS = "IN_PROGRESS"
    SUBMITTED = "SUBMITTED"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), nullable=False)
    sector = db.Column(db.String(120))
    description = db.Column(db.Text)

    client_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    consultant_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    status = db.Column(db.String(32), nullable=False, default=ProjectStatus.DRAFT.value, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    client = db.relationship("User", back_populates="client_projects", foreign_keys=[client_id])
    consultant = db.relationship("User", back_populates="consultant_projects", foreign_keys=[consultant_id])

    questionnaire = db.relationship("Questionnaire", uselist=False, back_populates="project", cascade="all, delete-orphan")
    hypothesis = db.relationship("Hypothesis", uselist=False, back_populates="project", cascade="all, delete-orphan")
    financial_results = db.relationship("FinancialResult", back_populates="project", cascade="all, delete-orphan")
    business_plans = db.relationship("BusinessPlan", back_populates="project", cascade="all, delete-orphan", order_by="BusinessPlan.version.desc()")
    validations = db.relationship("Validation", back_populates="project", cascade="all, delete-orphan", order_by="Validation.decided_at.desc()")

    @property
    def latest_business_plan(self):
        return self.business_plans[0] if self.business_plans else None

    def to_dict(self, *, with_relations: bool = False) -> dict:
        data = {
            "id": self.id,
            "name": self.name,
            "sector": self.sector,
            "description": self.description,
            "client_id": self.client_id,
            "consultant_id": self.consultant_id,
            "status": self.status,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "client": self.client.to_dict() if self.client else None,
            "consultant": self.consultant.to_dict() if self.consultant else None,
        }
        if with_relations:
            data["questionnaire"] = self.questionnaire.to_dict() if self.questionnaire else None
            data["hypothesis"] = self.hypothesis.to_dict() if self.hypothesis else None
            data["business_plans_count"] = len(self.business_plans)
        return data
