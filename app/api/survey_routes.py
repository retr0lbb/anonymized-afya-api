from flask import Blueprint, jsonify, request
import traceback

from app.extensions import db
from app.errors.models import ErrorResponseModel
from app.services.SurveyService import SurveyService

survey_bp = Blueprint("survey", __name__)


@survey_bp.route("/surveys", methods=["POST"])
def create_survey():
    try:
        survey_request = request.get_json()

        result = SurveyService.create_survey(survey_request)
        if not result["is_valid"]:
            return jsonify(ErrorResponseModel(Errors=result["errors"]).model_dump()), 422

        db.session.commit()
        return jsonify({"message": "Pesquisa salva com sucesso!"}), 201

    except Exception as e:
        db.session.rollback()
        print(f"{str(e)} | {traceback.format_exc()}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500

    finally:
        db.session.remove()


@survey_bp.route("/surveys", methods=["GET"])
def get_surveys():
    try:
        surveys = SurveyService.get_all_surveys()
        return jsonify(surveys), 200

    except Exception as e:
        db.session.rollback()
        print(f"{str(e)} | {traceback.format_exc()}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500

    finally:
        db.session.remove()


@survey_bp.route("/surveys/by-date", methods=["GET"])
def get_surveys_by_date():
    """Filter surveys by date. Pass ?date=YYYY-MM-DD as query parameter."""
    try:
        date_str = request.args.get("date")
        if not date_str:
            return jsonify(ErrorResponseModel(Errors=["Parâmetro 'date' é obrigatório (formato: YYYY-MM-DD)"]).model_dump()), 400

        result = SurveyService.get_surveys_by_date(date_str)
        return jsonify(result), 200

    except ValueError:
        return jsonify(ErrorResponseModel(Errors=["Formato de data inválido. Use YYYY-MM-DD"]).model_dump()), 400

    except Exception as e:
        db.session.rollback()
        print(f"{str(e)} | {traceback.format_exc()}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500

    finally:
        db.session.remove()
