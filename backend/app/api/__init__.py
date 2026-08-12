"""Blueprint registration."""
from flask import Flask


def register_blueprints(app: Flask) -> None:
    from .auth import bp as auth_bp
    from .users import bp as users_bp
    from .projects import bp as projects_bp
    from .questionnaire import bp as questionnaire_bp
    from .hypotheses import bp as hypotheses_bp
    from .financial import bp as financial_bp
    from .ai import bp as ai_bp
    from .business_plan import bp as bp_bp
    from .validation import bp as validation_bp
    from .dashboard import bp as dashboard_bp
    from .exports import bp as exports_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(users_bp, url_prefix="/api/users")
    app.register_blueprint(projects_bp, url_prefix="/api/projects")
    app.register_blueprint(questionnaire_bp, url_prefix="/api/projects")
    app.register_blueprint(hypotheses_bp, url_prefix="/api/projects")
    app.register_blueprint(financial_bp, url_prefix="/api/projects")
    app.register_blueprint(ai_bp, url_prefix="/api/projects")
    app.register_blueprint(bp_bp, url_prefix="/api/projects")
    app.register_blueprint(validation_bp, url_prefix="/api/projects")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(exports_bp, url_prefix="/api/projects")
