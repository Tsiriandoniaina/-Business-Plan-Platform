"""User model with role-based access."""
from __future__ import annotations

import enum
from datetime import datetime

from ..extensions import bcrypt, db


class Role(str, enum.Enum):
    CLIENT = "CLIENT"
    CONSULTANT = "CONSULTANT"
    DIRECTION = "DIRECTION"


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(32), nullable=False, default=Role.CLIENT.value)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # relationships
    client_projects = db.relationship(
        "Project", back_populates="client", foreign_keys="Project.client_id"
    )
    consultant_projects = db.relationship(
        "Project", back_populates="consultant", foreign_keys="Project.consultant_id"
    )
    validations = db.relationship("Validation", back_populates="director")

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.generate_password_hash(password).decode("utf-8")

    def check_password(self, password: str) -> bool:
        return bcrypt.check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "full_name": self.full_name,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat(),
        }
