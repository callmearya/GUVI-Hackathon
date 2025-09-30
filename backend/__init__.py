from __future__ import annotations

import sys
from pathlib import Path

if __package__ is None or __package__ == "":
    sys.path.append(str(Path(__file__).resolve().parent))
    from config import get_config
    from extensions import init_extensions
    from session import EncryptedSessionInterface
else:
    from .config import get_config
    from .extensions import init_extensions
    from .session import EncryptedSessionInterface

from flask import Flask


def create_app(config_name: str | None = None) -> Flask:
    app = Flask(__name__)
    config_cls = get_config(config_name)
    app.config.from_object(config_cls)

    EncryptedSessionInterface(app)
    init_extensions(app)

    if __package__ is None or __package__ == "":
        from controllers.auth import auth_bp
        from controllers.conversation import conversation_bp
        from controllers.wellness import wellness_bp
    else:
        from .controllers.auth import auth_bp
        from .controllers.conversation import conversation_bp
        from .controllers.wellness import wellness_bp

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(conversation_bp, url_prefix="/api/conversation")
    app.register_blueprint(wellness_bp, url_prefix="/api/wellness")

    @app.route("/health")
    def health_check():
        return {"status": "ok", "app": app.config.get("APP_NAME")}

    return app
