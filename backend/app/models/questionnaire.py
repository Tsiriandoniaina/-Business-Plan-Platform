"""Questionnaire — answers of the client/consultant about the project."""
from __future__ import annotations

from datetime import datetime

from ..extensions import db


# Default skeleton of questions. Consultants/clients can fill answers in `data`.
QUESTIONNAIRE_SCHEMA = {
    "project_overview": {
        "label": "Présentation du projet",
        "fields": [
            {"key": "project_name", "label": "Nom du projet", "type": "text", "required": True},
            {"key": "legal_form", "label": "Forme juridique envisagée", "type": "text"},
            {"key": "location", "label": "Localisation", "type": "text"},
            {"key": "launch_date", "label": "Date de lancement prévue", "type": "date"},
            {"key": "project_summary", "label": "Résumé du projet", "type": "longtext", "required": True},
        ],
    },
    "promoter": {
        "label": "Porteur de projet",
        "fields": [
            {"key": "promoter_name", "label": "Nom du porteur", "type": "text", "required": True},
            {"key": "promoter_background", "label": "Parcours et expérience", "type": "longtext"},
            {"key": "team_size", "label": "Taille de l'équipe initiale", "type": "number"},
        ],
    },
    "market": {
        "label": "Étude de marché",
        "fields": [
            {"key": "target_market", "label": "Marché cible", "type": "longtext", "required": True},
            {"key": "market_size", "label": "Taille du marché", "type": "longtext"},
            {"key": "competitors", "label": "Concurrents principaux", "type": "longtext"},
            {"key": "competitive_advantage", "label": "Avantage concurrentiel", "type": "longtext"},
        ],
    },
    "swot": {
        "label": "Analyse SWOT",
        "fields": [
            {"key": "strengths", "label": "Forces", "type": "longtext"},
            {"key": "weaknesses", "label": "Faiblesses", "type": "longtext"},
            {"key": "opportunities", "label": "Opportunités", "type": "longtext"},
            {"key": "threats", "label": "Menaces", "type": "longtext"},
        ],
    },
    "commercial_strategy": {
        "label": "Stratégie commerciale",
        "fields": [
            {"key": "value_proposition", "label": "Proposition de valeur", "type": "longtext", "required": True},
            {"key": "pricing", "label": "Politique de prix", "type": "longtext"},
            {"key": "distribution", "label": "Canaux de distribution", "type": "longtext"},
            {"key": "communication", "label": "Plan de communication", "type": "longtext"},
        ],
    },
    "operations": {
        "label": "Moyens opérationnels",
        "fields": [
            {"key": "premises", "label": "Locaux / implantation", "type": "longtext"},
            {"key": "equipment", "label": "Équipements nécessaires", "type": "longtext"},
            {"key": "suppliers", "label": "Fournisseurs clés", "type": "longtext"},
            {"key": "regulatory", "label": "Cadre réglementaire", "type": "longtext"},
        ],
    },
}


class Questionnaire(db.Model):
    __tablename__ = "questionnaires"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, unique=True)
    data = db.Column(db.JSON, nullable=False, default=dict)
    completed_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    project = db.relationship("Project", back_populates="questionnaire")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "project_id": self.project_id,
            "data": self.data or {},
            "schema": QUESTIONNAIRE_SCHEMA,
            "completed": self.completed_at is not None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
            "updated_at": self.updated_at.isoformat(),
        }
