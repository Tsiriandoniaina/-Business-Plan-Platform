"""Validation decisions from the direction."""
from __future__ import annotations

import enum
from datetime import datetime

from ..extensions import db


class ValidationDecision(str, enum.Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class Validation(db.Model):
    __tablename__ = "validations"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    director_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    decision = db.Column(db.String(32), nullable=False)
    comments = db.Column(db.Text)
    decided_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    project = db.relationship("Project", back_populates="validations")
    director = db.relationship("User", back_populates="validations")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "project_id": self.project_id,
            "director": self.director.to_dict() if self.director else None,
            "decision": self.decision,
            "comments": self.comments,
            "decided_at": self.decided_at.isoformat(),
        }
