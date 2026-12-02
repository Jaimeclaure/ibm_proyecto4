"""Application factory and shared Flask extensions."""

import os

from flask import Flask, jsonify
from flask_cors import CORS
from flask_talisman import Talisman
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def _configured_origins(origins):
    if isinstance(origins, str):
        return [origin.strip() for origin in origins.split(",") if origin.strip()]
    return origins


def create_app(test_config=None):
    """Create and configure the Flask application."""
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=os.getenv(
            "DATABASE_URL", "sqlite:///accounts.db"
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        CORS_ORIGINS=os.getenv("CORS_ORIGINS", "http://localhost:3000"),
        TALISMAN_FORCE_HTTPS=os.getenv("TALISMAN_FORCE_HTTPS", "false").lower()
        in {"1", "true", "yes"},
    )
    if test_config:
        app.config.update(test_config)
    app.config["CORS_ORIGINS"] = _configured_origins(app.config["CORS_ORIGINS"])

    db.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}})
    Talisman(app, force_https=app.config["TALISMAN_FORCE_HTTPS"])

    from service.routes import accounts

    app.register_blueprint(accounts)

    with app.app_context():
        db.create_all()

    @app.get("/health")
    def health():
        return jsonify(status="ok"), 200

    return app


app = create_app()
