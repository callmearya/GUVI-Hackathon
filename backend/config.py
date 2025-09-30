import os
from datetime import timedelta


class Config:
    APP_NAME = "ArogyaSathi"
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "change-me")
    SESSION_ENCRYPTION_KEY = os.getenv("SESSION_ENCRYPTION_KEY", "".ljust(32, "0"))
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "postgresql+psycopg2://ai_companion:ai_companion@db:5432/ai_companion")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    PERMANENT_SESSION_LIFETIME = timedelta(minutes=60)
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "replace-with-jwt-secret")
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=30)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)
    JWT_COOKIE_SECURE = True
    JWT_COOKIE_SAMESITE = "Strict"
    MAX_SESSION_DURATION_MINUTES = 60
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Strict"
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:5173").split(",")
    CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY", "")
    CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-3-sonnet-20240229")
    CRISIS_ESCALATION_WEBHOOK = os.getenv("CRISIS_ESCALATION_WEBHOOK", "")
    CRISIS_ESCALATION_EMAIL = os.getenv("CRISIS_ESCALATION_EMAIL", "")
    REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")
    TASK_QUEUE_BROKER_URL = os.getenv("TASK_QUEUE_BROKER_URL", REDIS_URL)
    TASK_QUEUE_RESULT_BACKEND = os.getenv("TASK_QUEUE_RESULT_BACKEND", REDIS_URL)
    DATA_ENCRYPTION_KEY = os.getenv("DATA_ENCRYPTION_KEY", "".ljust(32, "1"))
    EMERGENCY_CONTACTS = {
        "national": {
            "name": "KIRAN Mental Health Helpline",
            "phone": "1800-599-0019",
        },
        "mumbai": {
            "name": "iCALL",
            "phone": "+91-9152987821",
        },
    }


class DevelopmentConfig(Config):
    DEBUG = True
    SESSION_COOKIE_SECURE = False
    JWT_COOKIE_SECURE = False


class ProductionConfig(Config):
    DEBUG = False


config_lookup = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}


def get_config(name: str | None = None) -> type[Config]:
    if not name:
        name = os.getenv("FLASK_ENV", "development").lower()
    return config_lookup.get(name, DevelopmentConfig)
