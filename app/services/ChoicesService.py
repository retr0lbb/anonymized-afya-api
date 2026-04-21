from app.extensions import db
from app.models.choice import ChoiceModel


class ChoicesService:
    """Read-only service for the choices lookup table."""

    @staticmethod
    def get_all_choices() -> list:
        choices = db.session.query(ChoiceModel).all()
        return [{"id": c.id, "description": c.description} for c in choices]