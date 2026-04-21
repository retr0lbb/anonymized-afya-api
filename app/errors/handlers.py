from flask import jsonify
from app.errors.models import ErrorResponseModel


def register_error_handlers(app):
    """Register global error handlers on the Flask app."""

    @app.errorhandler(404)
    def not_found(error):
        return jsonify(ErrorResponseModel(Errors=["Recurso não encontrado"]).model_dump()), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify(ErrorResponseModel(Errors=["Erro interno do servidor"]).model_dump()), 500

    @app.errorhandler(422)
    def unprocessable(error):
        return jsonify(ErrorResponseModel(Errors=["Dados inválidos"]).model_dump()), 422
