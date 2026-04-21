from app.db.setup.connection import context
from sqlalchemy.sql import text
from flask import jsonify

class FacultyInterestService:
    @staticmethod
    def get_all():
        try:
            result = context.session.execute(text("SELECT id, description FROM faculty_interests")).fetchall()

            faculty_list = [{"id": row[0], "description": row[1]} for row in result]

            if len(faculty_list) <= 0:
                return jsonify(ErrorResponseModel(Errors=["Opções de faculty nao encontrados"]).dict()), 500
                
            return jsonify(faculty_list), 200

        except Exception as e:
            return jsonify(ErrorResponseModel(Errors=["Erro ao buscar interesses acadêmicos"]).dict()), 500

        finally:
            context.session.remove()