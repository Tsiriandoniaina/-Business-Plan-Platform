"""Tests for the financial engine."""
from app.services.financial_engine import financing_plan_summary, run_financial_model


def test_growth_revenue():
    h = {
        "horizon_years": 3,
        "initial_revenue": 100000,
        "growth_rate": 0.10,
        "fixed_costs_yearly": 20000,
        "variable_cost_ratio": 0.30,
        "initial_investment": 0,
        "depreciation_years": 5,
        "equity": 0,
        "loan_amount": 0,
        "loan_rate": 0.05,
        "loan_duration_years": 5,
        "dso_days": 30,
        "dpo_days": 30,
        "inventory_days": 30,
        "tax_rate": 0.25,
    }
    years = run_financial_model(h)
    assert len(years) == 3
    assert years[0].revenue == 100000.0
    assert abs(years[1].revenue - 110000.0) < 0.01
    assert abs(years[2].revenue - 121000.0) < 0.01


def test_ebitda_calculation():
    h = {
        "horizon_years": 1,
        "initial_revenue": 100000,
        "growth_rate": 0,
        "fixed_costs_yearly": 20000,
        "variable_cost_ratio": 0.30,
        "initial_investment": 0,
        "depreciation_years": 5,
        "equity": 0,
        "loan_amount": 0,
        "loan_rate": 0.05,
        "loan_duration_years": 5,
        "dso_days": 30,
        "dpo_days": 30,
        "inventory_days": 30,
        "tax_rate": 0.25,
    }
    years = run_financial_model(h)
    y = years[0]
    # CA 100 000, variable 30 000, fixe 20 000, EBE = 50 000
    assert abs(y.ebitda - 50000.0) < 0.01


def test_break_even_reasonable():
    h = {
        "horizon_years": 2,
        "initial_revenue": 200000,
        "growth_rate": 0.05,
        "fixed_costs_yearly": 60000,
        "variable_cost_ratio": 0.40,
        "initial_investment": 0,
        "depreciation_years": 5,
        "equity": 0,
        "loan_amount": 0,
        "loan_rate": 0.05,
        "loan_duration_years": 5,
        "dso_days": 45,
        "dpo_days": 30,
        "inventory_days": 30,
        "tax_rate": 0.25,
    }
    years = run_financial_model(h)
    # CA 200 000, charges fixes 60 000, amort 0, BE = 60 000 / (1-0.4) = 100 000
    assert abs(years[0].break_even_revenue - 100000.0) < 0.01


def test_financing_plan_summary():
    s = financing_plan_summary({"initial_investment": 100, "equity": 30, "loan_amount": 50})
    assert s["capex"] == 100
    assert s["equity"] == 30
    assert s["loan"] == 50
    assert s["total_resources"] == 80
    assert s["funding_gap"] == 20
