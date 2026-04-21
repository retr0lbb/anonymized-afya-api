from app.extensions import db
from app.models.moment import MomentModel


class MomentsService:
    """Read-only service for the moments lookup table."""

    @staticmethod
    def get_all_moments() -> list:
        moments = db.session.query(MomentModel).all()
        return [{"id": m.id, "description": m.description} for m in moments]