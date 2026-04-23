from app.extensions import db
from app.models.survey import SurveyModel, survey_faculty_interests, survey_choices
from sqlalchemy.sql import text
from datetime import datetime, timedelta


from app.utils.pagination import paginate

class SurveyService:
    """Handles Survey creation, validation, and retrieval."""

    @staticmethod
    def create_survey(data: dict) -> dict:
        errors = []

        required_fields = [
            "user_id", "moment_id", "faculty_interest_ids",
            "knows_afya", "uses_afya_products", "stars", "choice_ids",
        ]
        if not all(field in data for field in required_fields):
            errors.append("Todos os campos são necessários")
            return {"is_valid": False, "errors": errors}

        if not (1 <= data["stars"] <= 5):
            errors.append("A quantidade de estrelas deve ser entre 1 e 5")
            return {"is_valid": False, "errors": errors}

        # Verify user exists
        user_exists = db.session.execute(
            text("SELECT id FROM users WHERE id = :user_id"),
            {"user_id": data["user_id"]},
        ).fetchone()
        if not user_exists:
            errors.append("Usuário não encontrado")
            return {"is_valid": False, "errors": errors}

        # Verify moment exists
        moment_exists = db.session.execute(
            text("SELECT id FROM moments WHERE id = :moment_id"),
            {"moment_id": data["moment_id"]},
        ).fetchone()
        if not moment_exists:
            errors.append("Momento não encontrado")
            return {"is_valid": False, "errors": errors}

        # Verify all faculty interests exist
        for fid in data["faculty_interest_ids"]:
            exists = db.session.execute(
                text("SELECT id FROM faculty_interests WHERE id = :fid"),
                {"fid": fid},
            ).fetchone()
            if not exists:
                errors.append(f"Interesse acadêmico com ID {fid} não encontrado")

        if errors:
            return {"is_valid": False, "errors": errors}

        # Create survey
        new_survey = SurveyModel(
            user_id=data["user_id"],
            moment_id=data["moment_id"],
            knows_afya=data["knows_afya"],
            uses_afya_products=data["uses_afya_products"],
            stars=data["stars"],
        )

        db.session.add(new_survey)
        db.session.flush()
        survey_id = new_survey.id

        # Insert faculty interests
        for fid in data.get("faculty_interest_ids", []):
            db.session.execute(
                text(
                    "INSERT INTO survey_faculty_interests (survey_id, faculty_interest_id) "
                    "VALUES (:survey_id, :fid)"
                ),
                {"survey_id": survey_id, "fid": fid},
            )

        # Insert choices
        for choice_id in data.get("choice_ids", []):
            db.session.execute(
                text(
                    "INSERT INTO survey_choices (survey_id, choice_id) "
                    "VALUES (:survey_id, :choice_id)"
                ),
                {"survey_id": survey_id, "choice_id": choice_id},
            )

        return {"is_valid": True, "survey_id": survey_id}

    @staticmethod
    def get_all_surveys(page=1, size=10) -> dict:
        query = db.session.query(SurveyModel)
        paginated = paginate(query, SurveyModel, page, size)

        paginated["items"] = [SurveyService._serialize_survey(s) for s in paginated["items"]]
        return paginated

    @staticmethod
    def get_surveys_by_date(date_str: str) -> list:
        target_date = datetime.strptime(date_str, "%Y-%m-%d")
        next_day = target_date + timedelta(days=1)

        surveys = db.session.query(SurveyModel).filter(
            SurveyModel.updated_date >= target_date,
            SurveyModel.updated_date < next_day,
        ).all()

        return [SurveyService._serialize_survey(s) for s in surveys]

    @staticmethod
    def _serialize_survey(survey: SurveyModel) -> dict:
        survey_id = survey.id

        # Moment
        moment = db.session.execute(
            text("SELECT id, description FROM moments WHERE id = :moment_id"),
            {"moment_id": survey.moment_id},
        ).fetchone()
        moment_info = {"id": moment[0], "description": moment[1]} if moment else None

        # Faculty interests (N:N)
        faculty_interests = db.session.execute(
            text(
                "SELECT fi.id, fi.description FROM faculty_interests fi "
                "JOIN survey_faculty_interests sfi ON fi.id = sfi.faculty_interest_id "
                "WHERE sfi.survey_id = :survey_id"
            ),
            {"survey_id": survey_id},
        ).fetchall()
        faculty_list = [{"id": fi[0], "description": fi[1]} for fi in faculty_interests]

        # Choices (N:N)
        choices = db.session.execute(
            text(
                "SELECT c.id, c.description FROM choices c "
                "JOIN survey_choices sc ON c.id = sc.choice_id "
                "WHERE sc.survey_id = :survey_id"
            ),
            {"survey_id": survey_id},
        ).fetchall()
        choice_list = [{"id": c[0], "description": c[1]} for c in choices]

        return {
            "id": survey.id,
            "user_id": survey.user_id,
            "knows_afya": survey.knows_afya,
            "uses_afya_products": survey.uses_afya_products,
            "stars": survey.stars,
            "moment": moment_info,
            "faculty_interests": faculty_list,
            "choices": choice_list,
            "updated_date": (
                survey.updated_date.strftime("%Y-%m-%d %H:%M:%S")
                if survey.updated_date
                else None
            ),
            "created_at": (
                survey.created_at.strftime("%Y-%m-%d %H:%M:%S")
                if survey.created_at
                else None
            ),
        }