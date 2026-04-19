from flask import jsonify, request
from Infrastructure.Setups.ConnectionSetup import context
import traceback
from Services.Services.SurveyService import SurveyService
from Application.Models.Responses.ErrorResponseModel import ErrorResponseModel
from Infrastructure.Setups.LoggerSetup import log

class SurveyController:
    @staticmethod
    def setup_controller(app):
        # 🔹 Criar um novo Survey
        @app.route('/Survey/Survey', methods=['POST'])
        def create_survey():
            try:
                survey_request = request.get_json()

                # Criar a pesquisa (Survey)
                result = SurveyService.create_survey(survey_request)
                if not result["is_valid"]:
                    return jsonify(ErrorResponseModel(Errors=result["errors"]).dict()), 422

                context.session.commit()
                return jsonify({"message": "Pesquisa salva com sucesso!"}), 201

            except Exception as e:
                context.session.rollback()
                log.error(f"{str(e)} | {traceback.format_exc()}")
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500

            finally:
                context.session.remove()

        # 🔹 Buscar todos os Surveys
        @app.route('/Survey/Survey', methods=['GET'])
        def get_surveys():
            try:
                surveys = SurveyService.get_all_surveys()
                return jsonify(surveys), 200

            except Exception as e:
                context.session.rollback()
                log.error(f"{str(e)} | {traceback.format_exc()}")
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500

            finally:
                context.session.remove()

        @app.route('/Survey/SurveyByDate/<int:date_id>', methods=['GET'])
        def get_surveys_by_date(date_id):
            try:
                date_map = {
                    1: '2025-04-03',
                    2: '2025-04-04',
                    3: '2025-04-05'
                }

                selected_date = date_map.get(date_id)
                if not selected_date:
                    return jsonify(ErrorResponseModel(Errors=['Parâmetro de data inválido']).dict()), 400

                result = SurveyService.get_surveys_by_date(selected_date)
                return jsonify(result), 200

            except Exception as e:
                context.session.rollback()
                log.error(f"{str(e)} | {traceback.format_exc()}")
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500

            finally:
                context.session.remove()