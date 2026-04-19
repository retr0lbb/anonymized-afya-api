# Controlador para Surveys
from flask import Blueprint, jsonify, request
from app.services.SurveyService import SurveyService

survey_controller = Blueprint('surveys', __name__)
survey_service = SurveyService()

@survey_controller.route('/surveys', methods=['GET'])
def list_surveys():
    return jsonify(survey_service.list_surveys())

@survey_controller.route('/surveys', methods=['POST'])
def add_survey():
    data = request.get_json()
    survey_service.add_survey(data['survey_id'], data['title'])
    return jsonify({'message': 'Survey added successfully'})