"""Hypothesis model — financial assumptions entered by the consultant."""
from __future__ import annotations

from datetime import datetime

from ..extensions import db


class Hypothesis(db.Model):
    __tablename__ = "hypotheses"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, unique=True)

    horizon_years = db.Column(db.Integer, nullable=False, default=3)
    currency = db.Column(db.String(8), nullable=False, default="EUR")

    # revenues
    initial_revenue = db.Column(db.Float, nullable=False, default=0.0)
    growth_rate = db.Column(db.Float, nullable=False, default=0.10)  # 10%/an
    revenue_segments = db.Column(db.JSON, nullable=False, default=list)  # optional split

    # costs
    fixed_costs_yearly = db.Column(db.Float, nullable=False, default=0.0)
    variable_cost_ratio = db.Column(db.Float, nullable=False, default=0.30)  # % CA
    initial_investment = db.Column(db.Float, nullable=False, default=0.0)
    investment_lifespan_years = db.Column(db.Integer, nullable=False, default=5)
    depreciation_years = db.Column(db.Integer, nullable=False, default=5)

    # financing
    equity = db.Column(db.Float, nullable=False, default=0.0)
    loan_amount = db.Column(db.Float, nullable=False, default=0.0)
    loan_rate = db.Column(db.Float, nullable=False, default=0.05)
    loan_duration_years = db.Column(db.Integer, nullable=False, default=5)
    grace_period_months = db.Column(db.Integer, nullable=False, default=0)

    # working capital
    dso_days = db.Column(db.Integer, nullable=False, default=45)  # délai clients
    dpo_days = db.Column(db.Integer, nullable=False, default=30)  # délai fournisseurs
    inventory_days = db.Column(db.Integer, nullable=False, default=30)

    # tax
    tax_rate = db.Column(db.Float, nullable=False, default=0.25)

    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    project = db.relationship("Project", back_populates="hypothesis")

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "project_id": self.project_id,
            "horizon_years": self.horizon_years,
            "currency": self.currency,
            "initial_revenue": self.initial_revenue,
            "growth_rate": self.growth_rate,
            "revenue_segments": self.revenue_segments or [],
            "fixed_costs_yearly": self.fixed_costs_yearly,
            "variable_cost_ratio": self.variable_cost_ratio,
            "initial_investment": self.initial_investment,
            "investment_lifespan_years": self.investment_lifespan_years,
            "depreciation_years": self.depreciation_years,
            "equity": self.equity,
            "loan_amount": self.loan_amount,
            "loan_rate": self.loan_rate,
            "loan_duration_years": self.loan_duration_years,
            "grace_period_months": self.grace_period_months,
            "dso_days": self.dso_days,
            "dpo_days": self.dpo_days,
            "inventory_days": self.inventory_days,
            "tax_rate": self.tax_rate,
            "updated_at": self.updated_at.isoformat(),
        }
