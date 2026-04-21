from app.extensions import db
from sqlalchemy.sql import text


class FacultyInterestService:
    """Read-only service for faculty interests lookup table."""

    @staticmethod
    def get_all() -> list:
        result = db.session.execute(
            text("SELECT id, description FROM faculty_interests")
        ).fetchall()

        return [{"id": row[0], "description": row[1]} for row in result]