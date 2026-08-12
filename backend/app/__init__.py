"""Application factory for the ALTIORA Business Plan platform."""
from __future__ import annotations

import os
from datetime import timedelta

from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate

from .config import get_config
from .extensions import bcrypt, db


def create_app(env: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(get_config(env or os.getenv("FLASK_ENV", "development")))

    # Init extensions
    db.init_app(app)
    migrate = Migrate(app, db)
    bcrypt.init_app(app)
    JWTManager(app)

    origins = [o.strip() for o in app.config["CORS_ORIGINS"].split(",") if o.strip()]
    CORS(
        app,
        resources={r"/api/*": {"origins": origins}},
        supports_credentials=True,
    )

    # JWT config
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(
        minutes=app.config["JWT_ACCESS_MINUTES"]
    )
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(
        days=app.config["JWT_REFRESH_DAYS"]
    )

    # Register blueprints
    from .api import register_blueprints

    register_blueprints(app)

    # Error handlers
    from .errors import register_error_handlers

    register_error_handlers(app)

    # Health
    @app.get("/api/health")
    def health():  # noqa: D401
        return jsonify({"status": "ok"})

    return app
