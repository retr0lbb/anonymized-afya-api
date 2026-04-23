from flask import Blueprint, jsonify, request
import traceback

from app.extensions import db
from app.errors.models import ErrorResponseModel
from app.services.PersonService import PersonService

person_bp = Blueprint("person", __name__)


@person_bp.route("/persons", methods=["POST"])
def create_user():
    try:
        user_request = request.get_json()

        result = PersonService.create_person(user_request)
        if not result.get("is_valid", False):
            return jsonify(ErrorResponseModel(Errors=result["errors"]).model_dump()), 422

        db.session.commit()
        return jsonify({"message": "Usuário criado com sucesso", "id": result["id"]}), 200

    except Exception as e:
        db.session.rollback()
        print(f"{str(e)} | {traceback.format_exc()}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500

    finally:
        db.session.remove()


@person_bp.route("/persons", methods=["GET"])
def get_users():
    try:
        page = request.args.get("page", 1, type=int)
        size = request.args.get("size", 10, type=int)
        result = PersonService.get_all_users(page=page, size=size)
        return jsonify(result), 200

    except Exception as e:
        db.session.rollback()
        print(f"{str(e)} | {traceback.format_exc()}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500

    finally:
        db.session.remove()


@person_bp.route("/persons/by-date", methods=["GET"])
def get_users_by_date():
    """Filter users by date. Pass ?date=YYYY-MM-DD as query parameter."""
    try:
        date_str = request.args.get("date")
        if not date_str:
            return jsonify(ErrorResponseModel(Errors=["Parâmetro 'date' é obrigatório (formato: YYYY-MM-DD)"]).model_dump()), 400

        result = PersonService.get_users_by_date(date_str)
        return jsonify(result), 200

    except ValueError:
        return jsonify(ErrorResponseModel(Errors=["Formato de data inválido. Use YYYY-MM-DD"]).model_dump()), 400

    except Exception as e:
        db.session.rollback()
        print(f"{str(e)} | {traceback.format_exc()}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500

    finally:
        db.session.remove()
