"""Financial results produced by the financial engine."""
from __future__ import annotations

from datetime import datetime

from ..extensions import db


class FinancialResult(db.Model):
    __tablename__ = "financial_results"

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey("projects.id"), nullable=False, index=True)
    year_index = db.Column(db.Integer, nullable=False)  # 0 = year 1

    revenue = db.Column(db.Float, nullable=False, default=0.0)
    variable_costs = db.Column(db.Float, nullable=False, default=0.0)
    fixed_costs = db.Column(db.Float, nullable=False, default=0.0)
    depreciation = db.Column(db.Float, nullable=False, default=0.0)
    ebitda = db.Column(db.Float, nullable=False, default=0.0)
    ebit = db.Column(db.Float, nullable=False, default=0.0)
    interest = db.Column(db.Float, nullable=False, default=0.0)
    taxable_income = db.Column(db.Float, nullable=False, default=0.0)
    tax = db.Column(db.Float, nullable=False, default=0.0)
    net_income = db.Column(db.Float, nullable=False, default=0.0)

    cash_flow = db.Column(db.Float, nullable=False, default=0.0)
    cumulative_cash_flow = db.Column(db.Float, nullable=False, default=0.0)

    bfr = db.Column(db.Float, nullable=False, default=0.0)
    inventory_value = db.Column(db.Float, nullable=False, default=0.0)
    receivables = db.Column(db.Float, nullable=False, default=0.0)
    payables = db.Column(db.Float, nullable=False, default=0.0)

    loan_balance = db.Column(db.Float, nullable=False, default=0.0)
    loan_principal_repayment = db.Column(db.Float, nullable=False, default=0.0)
    loan_interest_payment = db.Column(db.Float, nullable=False, default=0.0)

    break_even_revenue = db.Column(db.Float, nullable=False, default=0.0)
    break_even_units_equivalent = db.Column(db.Float, nullable=False, default=0.0)

    computed_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    project = db.relationship("Project", back_populates="financial_results")

    __table_args__ = (
        db.UniqueConstraint("project_id", "year_index", name="uq_financial_year"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "project_id": self.project_id,
            "year_index": self.year_index,
            "year_label": f"Année {self.year_index + 1}",
            "revenue": self.revenue,
            "variable_costs": self.variable_costs,
            "fixed_costs": self.fixed_costs,
            "depreciation": self.depreciation,
            "ebitda": self.ebitda,
            "ebit": self.ebit,
            "interest": self.interest,
            "taxable_income": self.taxable_income,
            "tax": self.tax,
            "net_income": self.net_income,
            "cash_flow": self.cash_flow,
            "cumulative_cash_flow": self.cumulative_cash_flow,
            "bfr": self.bfr,
            "inventory_value": self.inventory_value,
            "receivables": self.receivables,
            "payables": self.payables,
            "loan_balance": self.loan_balance,
            "loan_principal_repayment": self.loan_principal_repayment,
            "loan_interest_payment": self.loan_interest_payment,
            "break_even_revenue": self.break_even_revenue,
            "break_even_units_equivalent": self.break_even_units_equivalent,
            "computed_at": self.computed_at.isoformat(),
        }
