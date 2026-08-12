"""Seed script — creates demo users and a sample project."""
from datetime import datetime

from app import create_app
from app.extensions import db
from app.models import (
    BusinessPlan,
    FinancialResult,
    Hypothesis,
    Project,
    ProjectStatus,
    Questionnaire,
    Role,
    User,
)
from app.services.financial_engine import run_financial_model

DEMO_USERS = [
    {
        "email": "direction@altiora.local",
        "full_name": "Hélène Direction",
        "password": "Direction123!",
        "role": Role.DIRECTION.value,
    },
    {
        "email": "consultant@altiora.local",
        "full_name": "Karim Consultant",
        "password": "Consultant123!",
        "role": Role.CONSULTANT.value,
    },
    {
        "email": "client@example.local",
        "full_name": "Sophie Cliente",
        "password": "Client123!",
        "role": Role.CLIENT.value,
    },
]


def run():
    app = create_app()
    with app.app_context():
        db.create_all()

        # users
        for u in DEMO_USERS:
            existing = User.query.filter_by(email=u["email"]).first()
            if not existing:
                user = User(email=u["email"], full_name=u["full_name"], role=u["role"], is_active=True)
                user.set_password(u["password"])
                db.session.add(user)
        db.session.commit()

        direction = User.query.filter_by(email="direction@altiora.local").first()
        consultant = User.query.filter_by(email="consultant@altiora.local").first()
        client = User.query.filter_by(email="client@example.local").first()

        # sample project
        existing = Project.query.filter_by(name="Boulangerie du quartier").first()
        if not existing:
            p = Project(
                name="Boulangerie du quartier",
                sector="Artisanat / Agroalimentaire",
                description="Ouverture d'une boulangerie artisanale dans un quartier résidentiel en croissance.",
                client_id=client.id,
                consultant_id=consultant.id,
                status=ProjectStatus.IN_PROGRESS.value,
            )
            db.session.add(p)
            db.session.flush()
            p.questionnaire = Questionnaire(
                project_id=p.id,
                data={
                    "project_overview": {
                        "project_name": "Boulangerie du quartier",
                        "legal_form": "SARL",
                        "location": "Lyon 7e",
                        "launch_date": "2027-01-15",
                        "project_summary": "Une boulangerie artisanale de proximité, avec une offre bio et sans additifs.",
                    },
                    "promoter": {
                        "promoter_name": "Sophie Cliente",
                        "promoter_background": "10 ans d'expérience en tant que boulangère salariée, CAP boulangerie.",
                        "team_size": 3,
                    },
                    "market": {
                        "target_market": "Riverains du 7e arrondissement, actifs et familles.",
                        "market_size": "Marché de la boulangerie artisanale : ~12 Mds € en France, croissance 2%/an.",
                        "competitors": "2 boulangeries dans un rayon de 500m, aucune offre bio.",
                        "competitive_advantage": "Positionnement bio + sans additifs + accueil chaleureux.",
                    },
                    "swot": {
                        "strengths": "Savoir-faire, ancrage local, offre différenciante.",
                        "weaknesses": "Investissement initial élevé, besoin de fonds de roulement.",
                        "opportunities": "Tendance bio, faible concurrence directe.",
                        "threats": "Hausse du prix des matières premières.",
                    },
                    "commercial_strategy": {
                        "value_proposition": "Du pain bio, frais, savoureux, à 5 min à pied.",
                        "pricing": "Prix moyen, aligné sur la qualité perçue.",
                        "distribution": "Vente en boutique + dépôt dans 2 épiceries locales.",
                        "communication": "Instagram, bouche à oreille, partenariat avec les écoles.",
                    },
                    "operations": {
                        "premises": "Local commercial 80m², four à pain existant.",
                        "equipment": "Four à bois, pétrin, chambre de fermentation.",
                        "suppliers": "Moulin bio régional, fournisseur d'emballages compostables.",
                        "regulatory": "HACCP, hygiène alimentaire, formation obligatoire.",
                    },
                },
                completed_at=datetime.utcnow(),
            )
            p.hypothesis = Hypothesis(
                project_id=p.id,
                horizon_years=3,
                initial_revenue=180000,
                growth_rate=0.15,
                fixed_costs_yearly=90000,
                variable_cost_ratio=0.35,
                initial_investment=120000,
                depreciation_years=5,
                equity=40000,
                loan_amount=80000,
                loan_rate=0.045,
                loan_duration_years=5,
                dso_days=5,
                dpo_days=30,
                inventory_days=10,
                tax_rate=0.15,
            )
            db.session.flush()
            results = run_financial_model(p.hypothesis.to_dict())
            for r in results:
                payload = {k: v for k, v in r.to_dict().items() if k != "year_label"}
                db.session.add(FinancialResult(project_id=p.id, **payload))
            bp = BusinessPlan(
                project_id=p.id,
                version=1,
                status="DRAFT",
                sections={
                    "executive_summary": {
                        "content": "## Résumé opérationnel\n\nLe projet Boulangerie du quartier vise à ouvrir une boulangerie artisanale bio dans le 7e arrondissement de Lyon, un marché en croissance. L'investissement initial de 120 000 € est financé par 40 000 € de fonds propres et 80 000 € d'emprunt. À 3 ans, le CA projeté dépasse 280 000 € et le résultat net est positif.",
                        "source": "AI",
                        "updated_at": datetime.utcnow().isoformat(),
                    },
                },
            )
            db.session.add(bp)
        db.session.commit()
        print("Seed terminé.")


if __name__ == "__main__":
    run()
