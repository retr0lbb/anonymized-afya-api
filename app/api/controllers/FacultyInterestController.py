from flask import jsonify
from sqlalchemy.sql import text
from app._error.serverError import ErrorResponseModel
from app.services.FacultyInterestService import FacultyInterestService

class FacultyInterestController:
    @staticmethod
    def setup_controller(app):
        @app.route("/interests/interests", methods=["GET"])
        def get_faculty_interests():
            return FacultyInterestService.get_all()