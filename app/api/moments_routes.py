from flask import Blueprint, jsonify

from app.errors.models import ErrorResponseModel
from app.services.MomentsService import MomentsService

moments_bp = Blueprint("moments", __name__)


@moments_bp.route("/moments", methods=["GET"])
def get_moments():
    try:
        moments = MomentsService.get_all_moments()
        if len(moments) <= 0:
            return jsonify(ErrorResponseModel(Errors=["Momentos não encontrados"]).model_dump()), 404
        return jsonify(moments), 200
    except Exception as e:
        print(f"Erro: {e}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500
