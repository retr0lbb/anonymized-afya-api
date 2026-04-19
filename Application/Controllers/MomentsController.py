from flask import jsonify
from Services.Services.MomentsService import MomentsService
from Application.Models.Responses.ErrorResponseModel import ErrorResponseModel
from Infrastructure.Setups.LoggerSetup import log

class MomentsController:
    @staticmethod
    def setup_controller(app):
        @app.route('/moments/moments', methods=['GET'])
        def get_moments():
            try:
                moments = MomentsService.get_all_moments()
                if len(moments) <= 0:
                    return jsonify(ErrorResponseModel(Errors=["Momentos nao encontrados"]).dict()), 404
                return jsonify(moments), 200

            except Exception as e:
                log.error(f"{str(e)}")
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500