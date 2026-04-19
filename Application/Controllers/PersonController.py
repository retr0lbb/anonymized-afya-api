from flask import jsonify, request
from Infrastructure.Setups.ConnectionSetup import context
import traceback
from Services.Services.PersonService import PersonService
from Application.Models.Responses.ErrorResponseModel import ErrorResponseModel
from Infrastructure.Setups.LoggerSetup import log

class PersonController:
    @staticmethod
    def setup_controller(app):
        @app.route('/Person/Person', methods=['POST'])
        def create_user():
            try:
                user_request = request.get_json()

                result = PersonService.create_person(user_request)
                if not result.get("is_valid", False):
                    return jsonify(ErrorResponseModel(Errors=result["errors"]).dict()), 422

                context.session.commit()
                return jsonify({"message": "Usuário criado com sucesso", "id": result["id"]}), 200

            except Exception as e:
                context.session.rollback()
                log.error(f"{str(e)} | {traceback.format_exc()}")
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500

            finally:
                context.session.remove()

        @app.route('/Person/Person', methods=['GET'])
        def get_users():
            try:
                result = PersonService.get_all_users()
                return jsonify(result), 200

            except Exception as e:
                context.session.rollback()
                log.error(f"{str(e)} | {traceback.format_exc()}")
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500

            finally:
                context.session.remove()

        @app.route('/Person/PersonByDate/<int:date_id>', methods=['GET'])
        def get_users_by_date(date_id):
            try:
                date_map = {
                    1: '2025-04-09',
                    2: '2025-04-10',
                    3: '2025-04-05'
                }

                selected_date = date_map.get(date_id)
                if not selected_date:
                    return jsonify(ErrorResponseModel(Errors=['Parâmetro de data inválido']).dict()), 400

                result = PersonService.get_users_by_date(selected_date)
                return jsonify(result), 200

            except Exception as e:
                context.session.rollback()
                log.error(f"{str(e)} | {traceback.format_exc()}")
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500

            finally:
                context.session.remove()