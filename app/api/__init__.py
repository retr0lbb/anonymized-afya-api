from app.api.person_routes import person_bp
from app.api.survey_routes import survey_bp
from app.api.choices_routes import choices_bp
from app.api.moments_routes import moments_bp
from app.api.faculty_interest_routes import faculty_interest_bp
from app.api.data_routes import data_bp
from app.api.scrape_routes import scrape_bp
from app.api.seed import seed_bp


def register_blueprints(app):
    """Register all API blueprints on the Flask app under /api prefix."""
    app.register_blueprint(person_bp, url_prefix="/api")
    app.register_blueprint(survey_bp, url_prefix="/api")
    app.register_blueprint(choices_bp, url_prefix="/api")
    app.register_blueprint(moments_bp, url_prefix="/api")
    app.register_blueprint(faculty_interest_bp, url_prefix="/api")
    app.register_blueprint(data_bp, url_prefix="/api")
    app.register_blueprint(scrape_bp, url_prefix="/api")
    app.register_blueprint(seed_bp, url_prefix="/api")