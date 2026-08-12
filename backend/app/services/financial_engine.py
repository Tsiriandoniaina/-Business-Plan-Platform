"""Financial engine — pure Python implementation.

Provides:
- Chiffre d'affaires (with optional segment growth)
- Charges (fixed + variable)
- EBITDA / EBIT / Net income
- Cash flow (indirect method)
- BFR (stocks + receivables − payables)
- Financing plan (CAPEX, equity, loan amortization)
- Break-even / point mort
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class YearlyResult:
    year_index: int
    year_label: str

    revenue: float = 0.0
    variable_costs: float = 0.0
    fixed_costs: float = 0.0
    depreciation: float = 0.0
    ebitda: float = 0.0
    ebit: float = 0.0
    interest: float = 0.0
    taxable_income: float = 0.0
    tax: float = 0.0
    net_income: float = 0.0

    cash_flow: float = 0.0
    cumulative_cash_flow: float = 0.0

    bfr: float = 0.0
    inventory_value: float = 0.0
    receivables: float = 0.0
    payables: float = 0.0

    loan_balance: float = 0.0
    loan_principal_repayment: float = 0.0
    loan_interest_payment: float = 0.0

    break_even_revenue: float = 0.0
    break_even_units_equivalent: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)


def _loan_yearly_payment(principal: float, annual_rate: float, years: int) -> tuple[float, float]:
    """Return (annual_principal_payment, annual_interest_payment) for year 1.

    Uses a constant-payment amortization (mortgage formula).
    """
    if principal <= 0 or years <= 0:
        return (0.0, 0.0)
    if annual_rate == 0:
        return (principal / years, 0.0)
    r = annual_rate
    n = years
    pmt = principal * r / (1 - (1 + r) ** -n)
    interest_y1 = principal * r
    principal_y1 = pmt - interest_y1
    return (principal_y1, interest_y1)


def _loan_balance_after_year(principal: float, annual_rate: float, years: int, year_index: int) -> float:
    if principal <= 0 or years <= 0:
        return 0.0
    if year_index >= years:
        return 0.0
    if annual_rate == 0:
        return max(0.0, principal - principal * (year_index + 1) / years)
    r = annual_rate
    pmt = principal * r / (1 - (1 + r) ** -years)
    balance = principal
    for _ in range(year_index + 1):
        interest = balance * r
        principal_pay = pmt - interest
        balance -= principal_pay
    return max(0.0, balance)


def run_financial_model(h: dict[str, Any]) -> list[YearlyResult]:
    """Run the engine given a hypothesis dict, return a list of YearlyResult."""
    horizon = int(h.get("horizon_years", 3) or 3)
    horizon = max(1, min(horizon, 10))

    initial_revenue = float(h.get("initial_revenue", 0) or 0)
    growth_rate = float(h.get("growth_rate", 0) or 0)
    fixed_costs = float(h.get("fixed_costs_yearly", 0) or 0)
    variable_cost_ratio = float(h.get("variable_cost_ratio", 0) or 0)
    initial_investment = float(h.get("initial_investment", 0) or 0)
    depreciation_years = max(1, int(h.get("depreciation_years", 5) or 5))
    equity = float(h.get("equity", 0) or 0)
    loan = float(h.get("loan_amount", 0) or 0)
    loan_rate = float(h.get("loan_rate", 0) or 0)
    loan_years = max(1, int(h.get("loan_duration_years", 5) or 5))
    dso = int(h.get("dso_days", 45) or 45)
    dpo = int(h.get("dpo_days", 30) or 30)
    inventory_days = int(h.get("inventory_days", 30) or 30)
    tax_rate = float(h.get("tax_rate", 0.25) or 0)

    # Yearly depreciation (linear)
    yearly_depreciation = initial_investment / depreciation_years

    # Initial cash at start = equity + loan
    cash = equity + loan - initial_investment
    results: list[YearlyResult] = []

    principal_pay_y, interest_y = _loan_yearly_payment(loan, loan_rate, loan_years)
    annual_fixed_debt = principal_pay_y + interest_y  # year 1

    for year in range(horizon):
        revenue = initial_revenue * ((1 + growth_rate) ** year)
        variable_costs = revenue * variable_cost_ratio
        gross_margin = revenue - variable_costs
        ebitda = gross_margin - fixed_costs
        depreciation = yearly_depreciation
        ebit = ebitda - depreciation

        # Loan interest for this year (declining balance)
        loan_balance_start = _loan_balance_after_year(loan, loan_rate, loan_years, year - 1)
        interest = loan_balance_start * loan_rate
        # principal payment (constant payment method: split interest vs principal)
        if loan > 0 and year < loan_years:
            payment = loan * loan_rate / (1 - (1 + loan_rate) ** -loan_years) if loan_rate else loan / loan_years
        else:
            payment = 0.0
        principal_repayment = max(0.0, payment - interest) if year < loan_years else 0.0

        taxable_income = ebit - interest
        tax = max(0.0, taxable_income * tax_rate)
        net_income = taxable_income - tax

        # Working capital (BFR)
        # BFR = Stocks + Clients − Fournisseurs
        inventory_value = variable_costs * (inventory_days / 365.0) + fixed_costs * 0.5 * (inventory_days / 365.0)
        receivables = revenue * (dso / 365.0)
        payables = variable_costs * (dpo / 365.0)
        bfr = inventory_value + receivables - payables

        # BFR variation
        bfr_prev = results[-1].bfr if results else 0.0
        delta_bfr = bfr - bfr_prev

        # Cash flow (indirect method)
        cash_flow = net_income + depreciation - delta_bfr - principal_repayment

        cash += cash_flow
        cumulative = cash

        # Break-even revenue for the year:
        # 0 = BE - variable_costs(BE) - fixed_costs - depreciation - interest
        # BE*(1 - vcr) = fixed_costs + depreciation + interest
        # if 1 - vcr <= 0, set infeasible
        margin_ratio = 1 - variable_cost_ratio
        if margin_ratio > 0:
            be_revenue = (fixed_costs + depreciation + interest) / margin_ratio
        else:
            be_revenue = float("inf")

        results.append(
            YearlyResult(
                year_index=year,
                year_label=f"Année {year + 1}",
                revenue=round(revenue, 2),
                variable_costs=round(variable_costs, 2),
                fixed_costs=round(fixed_costs, 2),
                depreciation=round(depreciation, 2),
                ebitda=round(ebitda, 2),
                ebit=round(ebit, 2),
                interest=round(interest, 2),
                taxable_income=round(taxable_income, 2),
                tax=round(tax, 2),
                net_income=round(net_income, 2),
                cash_flow=round(cash_flow, 2),
                cumulative_cash_flow=round(cumulative, 2),
                bfr=round(bfr, 2),
                inventory_value=round(inventory_value, 2),
                receivables=round(receivables, 2),
                payables=round(payables, 2),
                loan_balance=round(loan_balance_start - principal_repayment, 2),
                loan_principal_repayment=round(principal_repayment, 2),
                loan_interest_payment=round(interest, 2),
                break_even_revenue=round(be_revenue, 2) if be_revenue != float("inf") else 0.0,
                break_even_units_equivalent=0.0,
            )
        )

    return results


def financing_plan_summary(h: dict[str, Any]) -> dict:
    """Build a summary of the financing plan for use by the IA and the dashboard."""
    initial_investment = float(h.get("initial_investment", 0) or 0)
    equity = float(h.get("equity", 0) or 0)
    loan = float(h.get("loan_amount", 0) or 0)
    return {
        "capex": initial_investment,
        "equity": equity,
        "loan": loan,
        "total_resources": equity + loan,
        "funding_gap": max(0.0, initial_investment - (equity + loan)),
    }
