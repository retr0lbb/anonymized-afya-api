from sqlalchemy.sql import text
from Domain.Entities.SurveyModel import SurveyModel
from Infrastructure.Setups.ConnectionSetup import context
from Application.Models.Responses.ErrorResponseModel import ErrorResponseModel

class SurveyService:
    @staticmethod
    def create_survey(data):
        errors = []

        # ✅ Atualizar os campos obrigatórios
        required_fields = ["user_id", "moment_id", "faculty_interest_ids", "knows_afya", "uses_afya_products", "stars", "choice_ids"]
        if not all(field in data for field in required_fields):
            errors.append("Todos os campos são necessários")
            return {"is_valid": False, "errors": errors}

        if not (1 <= data["stars"] <= 5):
            errors.append("A quantidade de estrelas deve ser entre 1 e 5")
            return {"is_valid": False, "errors": errors}

        # ✅ Verificar se o usuário existe
        user_exists = context.session.execute(
            text("SELECT id FROM users WHERE id = :user_id"),
            {"user_id": data["user_id"]}
        ).fetchone()

        if not user_exists:
            errors.append("Usuário não encontrado")
            return {"is_valid": False, "errors": errors}

        # ✅ Verificar se o momento existe
        moment_exists = context.session.execute(
            text("SELECT id FROM moments WHERE id = :moment_id"),
            {"moment_id": data["moment_id"]}
        ).fetchone()

        if not moment_exists:
            errors.append("Momento não encontrado")
            return {"is_valid": False, "errors": errors}

        # ✅ Verificar se todos os interesses acadêmicos existem
        for fid in data["faculty_interest_ids"]:
            exists = context.session.execute(
                text("SELECT id FROM faculty_interests WHERE id = :fid"),
                {"fid": fid}
            ).fetchone()
            if not exists:
                errors.append(f"Interesse acadêmico com ID {fid} não encontrado")

        if errors:
            return {"is_valid": False, "errors": errors}

        # ✅ Criar o Survey (sem campo faculty_interest_id)
        new_survey = SurveyModel(
            user_id=data["user_id"],
            moment_id=data["moment_id"],
            knows_afya=data["knows_afya"],
            uses_afya_products=data["uses_afya_products"],
            stars=data["stars"]
        )

        context.session.add(new_survey)
        context.session.flush()
        survey_id = new_survey.id

        # ✅ Inserir os interesses acadêmicos
        for fid in data.get("faculty_interest_ids", []):
            context.session.execute(
                text("INSERT INTO survey_faculty_interests (survey_id, faculty_interest_id) VALUES (:survey_id, :fid)"),
                {"survey_id": survey_id, "fid": fid}
            )

        # ✅ Inserir as escolhas
        for choice_id in data.get("choice_ids", []):
            context.session.execute(
                text("INSERT INTO survey_choices (survey_id, choice_id) VALUES (:survey_id, :choice_id)"),
                {"survey_id": survey_id, "choice_id": choice_id}
            )

        return {"is_valid": True, "survey_id": survey_id}

    @staticmethod
    def get_all_surveys():
        surveys = context.session.query(SurveyModel).all()
        surveys_list = []

        for survey in surveys:
            survey_id = survey.id

            # 🔹 Momento
            moment = context.session.execute(
                text("SELECT id, description FROM moments WHERE id = :moment_id"),
                {"moment_id": survey.moment_id}
            ).fetchone()
            moment_info = {"id": moment[0], "description": moment[1]} if moment else None

            # 🔹 Interesses acadêmicos (agora múltiplos)
            faculty_interests = context.session.execute(
                text("SELECT fi.id, fi.description FROM faculty_interests fi "
                     "JOIN survey_faculty_interests sfi ON fi.id = sfi.faculty_interest_id "
                     "WHERE sfi.survey_id = :survey_id"),
                {"survey_id": survey_id}
            ).fetchall()

            faculty_list = [{"id": fi[0], "description": fi[1]} for fi in faculty_interests]

            # 🔹 Choices
            choices = context.session.execute(
                text("SELECT c.id, c.description FROM choices c "
                     "JOIN survey_choices sc ON c.id = sc.choice_id "
                     "WHERE sc.survey_id = :survey_id"),
                {"survey_id": survey_id}
            ).fetchall()

            choice_list = [{"id": c[0], "description": c[1]} for c in choices]

            # 🔹 Resposta final
            surveys_list.append({
                "id": survey.id,
                "user_id": survey.user_id,
                "knows_afya": survey.knows_afya,
                "uses_afya_products": survey.uses_afya_products,
                "stars": survey.stars,
                "moment": moment_info,
                "faculty_interests": faculty_list,
                "choices": choice_list,
                "updated_date": str(survey.updated_date)
            })

        return surveys_list

    @staticmethod
    def get_surveys_by_date(date_str: str):
        from datetime import datetime, timedelta

        target_date = datetime.strptime(date_str, "%Y-%m-%d")
        next_day = target_date + timedelta(days=1)

        surveys = context.session.query(SurveyModel).filter(
            SurveyModel.updated_date >= target_date,
            SurveyModel.updated_date < next_day
        ).all()

        surveys_list = []
        for survey in surveys:
            survey_id = survey.id

            moment = context.session.execute(
                text("SELECT id, description FROM moments WHERE id = :moment_id"),
                {"moment_id": survey.moment_id}
            ).fetchone()
            moment_info = {"id": moment[0], "description": moment[1]} if moment else None

            faculty_interests = context.session.execute(
                text("SELECT fi.id, fi.description FROM faculty_interests fi "
                     "JOIN survey_faculty_interests sfi ON fi.id = sfi.faculty_interest_id "
                     "WHERE sfi.survey_id = :survey_id"),
                {"survey_id": survey_id}
            ).fetchall()
            faculty_list = [{"id": fi[0], "description": fi[1]} for fi in faculty_interests]

            choices = context.session.execute(
                text("SELECT c.id, c.description FROM choices c "
                     "JOIN survey_choices sc ON c.id = sc.choice_id "
                     "WHERE sc.survey_id = :survey_id"),
                {"survey_id": survey_id}
            ).fetchall()
            choice_list = [{"id": c[0], "description": c[1]} for c in choices]

            surveys_list.append({
                "id": survey.id,
                "user_id": survey.user_id,
                "knows_afya": survey.knows_afya,
                "uses_afya_products": survey.uses_afya_products,
                "stars": survey.stars,
                "moment": moment_info,
                "faculty_interests": faculty_list,
                "choices": choice_list,
                "updated_date": survey.updated_date.strftime("%Y-%m-%d %H:%M:%S")
            })

        return surveys_list
