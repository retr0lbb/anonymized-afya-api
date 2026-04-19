from flask import jsonify
from Infrastructure.Setups.ConnectionSetup import context
from sqlalchemy.sql import text
from Infrastructure.Setups.LoggerSetup import log
from Application.Models.Responses.ErrorResponseModel import ErrorResponseModel

class FacultyInterestController:
    @staticmethod
    def setup_controller(app):
        @app.route("/interests/interests", methods=["GET"])
        def get_faculty_interests():
            try:
                result = context.session.execute(
                    text("SELECT id, description FROM faculty_interests")
                ).fetchall()

                faculty_list = [{"id": row[0], "description": row[1]} for row in result]

                if len(faculty_list) <= 0:
                    return jsonify(ErrorResponseModel(Errors=["Opções de faculty nao encontrados"]).dict()), 500
                
                return jsonify(faculty_list), 200

            except Exception as e:
                log.error(f"{str(e)}")
                return jsonify(ErrorResponseModel(Errors=["Erro ao buscar interesses acadêmicos"]).dict()), 500

            finally:
                context.session.remove()