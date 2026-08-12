"""Configuration classes for the Flask app."""
import os
from datetime import timedelta


# RFC 7518 §3.2: HMAC-SHA256 keys MUST be at least 256 bits (32 bytes).
# A short dev fallback is fine for local hacking but must be ≥ 32 bytes to silence
# PyJWT's InsecureKeyLengthWarning and avoid breaking clients that enforce the spec.
_DEV_JWT_SECRET = "dev-jwt-secret-change-me-in-prod-32b!"


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY") or _DEV_JWT_SECRET
    JWT_ACCESS_MINUTES = int(os.getenv("JWT_ACCESS_MINUTES", "15"))
    JWT_REFRESH_DAYS = int(os.getenv("JWT_REFRESH_DAYS", "7"))

    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173")

    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
    CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-latest")

    BCRYPT_LOG_ROUNDS = 12


class DevelopmentConfig(BaseConfig):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql://altiora:altiora@localhost:5432/altiora_bp",
    )


class TestingConfig(BaseConfig):
    TESTING = True
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.getenv("TEST_DATABASE_URL", "sqlite:///:memory:")
    BCRYPT_LOG_ROUNDS = 4
    JWT_ACCESS_MINUTES = 60
    ANTHROPIC_API_KEY = ""


class ProductionConfig(BaseConfig):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")


def get_config(env: str):
    return {
        "development": DevelopmentConfig,
        "testing": TestingConfig,
        "production": ProductionConfig,
    }.get(env, DevelopmentConfig)
