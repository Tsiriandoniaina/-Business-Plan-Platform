"""End-to-end API tests."""
from app.extensions import db
from app.models import User


def _create_user_in_db(email, full_name, password, role):
    """Crée un utilisateur directement en base (comme seed.py), car POST /api/users
    exige un JWT DIRECTION — ce n'est pas un point d'inscription public."""
    user = User(email=email, full_name=full_name, role=role, is_active=True)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


def _login(client, email, password):
    res = client.post("/api/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, res.get_json()
    return res.get_json()["data"]["access_token"]


def _register_and_login(client, email, full_name, password, role):
    _create_user_in_db(email, full_name, password, role)
    return _login(client, email, password)


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_login_and_me(client):
    _create_user_in_db("dir@x.com", "Dir", "Pass1234!", "DIRECTION")
    token = _login(client, "dir@x.com", "Pass1234!")
    res2 = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res2.status_code == 200
    assert res2.get_json()["data"]["email"] == "dir@x.com"


def test_direction_can_create_users_via_api(client):
    """Vérifie le vrai chemin de création d'utilisateur : réservé à DIRECTION."""
    _create_user_in_db("dir2@x.com", "Dir2", "Pass1234!", "DIRECTION")
    token = _login(client, "dir2@x.com", "Pass1234!")
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post(
        "/api/users",
        json={"email": "new@x.com", "full_name": "New", "password": "Pass1234!", "role": "CONSULTANT"},
        headers=headers,
    )
    assert res.status_code == 201
    assert res.get_json()["data"]["email"] == "new@x.com"


def test_create_user_requires_direction_role(client):
    """Un consultant ne doit pas pouvoir créer d'utilisateurs."""
    token = _register_and_login(client, "cons2@x.com", "Cons2", "Pass1234!", "CONSULTANT")
    headers = {"Authorization": f"Bearer {token}"}
    res = client.post(
        "/api/users",
        json={"email": "hack@x.com", "full_name": "Hack", "password": "Pass1234!", "role": "DIRECTION"},
        headers=headers,
    )
    assert res.status_code == 403


def test_create_project_and_run_financial(client):
    token = _register_and_login(client, "cons@x.com", "Cons", "Pass1234!", "CONSULTANT")
    headers = {"Authorization": f"Bearer {token}"}

    res = client.post(
        "/api/projects",
        json={
            "name": "Projet test",
            "sector": "Tech",
            "client_email": "cli@x.com",
            "client_name": "Cli",
        },
        headers=headers,
    )
    assert res.status_code == 201
    project = res.get_json()["data"]
    pid = project["id"]

    # Set hypothesis
    res = client.put(
        f"/api/projects/{pid}/hypotheses",
        json={
            "horizon_years": 3,
            "initial_revenue": 100000,
            "growth_rate": 0.10,
            "fixed_costs_yearly": 20000,
            "variable_cost_ratio": 0.30,
            "initial_investment": 50000,
            "depreciation_years": 5,
            "equity": 20000,
            "loan_amount": 30000,
            "loan_rate": 0.05,
            "loan_duration_years": 5,
            "dso_days": 30,
            "dpo_days": 30,
            "inventory_days": 30,
            "tax_rate": 0.25,
        },
        headers=headers,
    )
    assert res.status_code == 200

    # Run financial
    res = client.post(f"/api/projects/{pid}/financial/run", headers=headers)
    assert res.status_code == 200
    body = res.get_json()["data"]
    assert len(body["years"]) == 3
    assert body["years"][0]["revenue"] == 100000.0


def test_submit_requires_completed_data(client):
    token = _register_and_login(client, "c2@x.com", "C", "Pass1234!", "CONSULTANT")
    headers = {"Authorization": f"Bearer {token}"}
    res = client.post(
        "/api/projects",
        json={"name": "P", "client_email": "c2cli@x.com", "client_name": "X"},
        headers=headers,
    )
    pid = res.get_json()["data"]["id"]
    res = client.post(f"/api/projects/{pid}/submit", headers=headers)
    assert res.status_code in (400, 422)
