from flask import Blueprint, jsonify

from app.extensions import db
from app.errors.models import ErrorResponseModel
from app.services.FacultyInterestService import FacultyInterestService

faculty_interest_bp = Blueprint("faculty_interest", __name__)


@faculty_interest_bp.route("/interests", methods=["GET"])
def get_faculty_interests():
    try:
        result = FacultyInterestService.get_all()
        if len(result) <= 0:
            return jsonify(ErrorResponseModel(Errors=["Opções de faculty não encontrados"]).model_dump()), 404
        return jsonify(result), 200

    except Exception as e:
        print(f"Erro: {e}")
        return jsonify(ErrorResponseModel(Errors=["Erro ao buscar interesses acadêmicos"]).model_dump()), 500

    finally:
        db.session.remove()
