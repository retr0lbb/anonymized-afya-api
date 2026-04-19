from flask import jsonify
from Services.Services.ChoicesService import ChoicesService
from Application.Models.Responses.ErrorResponseModel import ErrorResponseModel
from Infrastructure.Setups.LoggerSetup import log

class ChoicesController:
    @staticmethod
    def setup_controller(app):
        @app.route('/choices/choices', methods=['GET'])
        def get_choices():
            try:
                choices = ChoicesService.get_all_choices()
                return jsonify(choices), 200

            except Exception as e:
                log.error(f"{str(e)}")
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500