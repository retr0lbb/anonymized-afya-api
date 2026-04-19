# Controlador para Choices
from flask import Blueprint, jsonify, request
from app.services.ChoicesService import ChoicesService

choices_controller = Blueprint('choices', __name__)
choices_service = ChoicesService()

@choices_controller.route('/choices', methods=['GET'])
def list_choices():
    return jsonify(choices_service.list_choices())

@choices_controller.route('/choices', methods=['POST'])
def add_choice():
    data = request.get_json()
    choices_service.add_choice(data['choice_id'], data['description'])
    return jsonify({'message': 'Choice added successfully'})