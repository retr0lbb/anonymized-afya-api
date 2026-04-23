from flask import Flask
from flask_cors import CORS

from app.config import Config
from app.extensions import db
from app.api import register_blueprints
from app.errors.handlers import register_error_handlers


def create_app():
    """Application factory — creates and configures the Flask app."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Extensions
    db.init_app(app)

    # CORS
    CORS(
        app,
        origins=Config.CORS_ORIGINS,
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )

    # Blueprints
    register_blueprints(app)

    # Error handlers
    register_error_handlers(app)

    # Ensure tables exist
    with app.app_context():
        # Import models so SQLAlchemy knows about them
        from app import models  # noqa: F401
        db.create_all()

    return app
