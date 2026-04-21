from flask import Blueprint, jsonify

from app.errors.models import ErrorResponseModel
from app.services.ChoicesService import ChoicesService

choices_bp = Blueprint("choices", __name__)


@choices_bp.route("/choices", methods=["GET"])
def get_choices():
    try:
        choices = ChoicesService.get_all_choices()
        return jsonify(choices), 200
    except Exception as e:
        print(f"Erro: {e}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500
