# Controlador para Person
from flask import Blueprint, jsonify, request
from app.services.PersonService import PersonService

person_controller = Blueprint('people', __name__)
person_service = PersonService()

@person_controller.route('/people', methods=['GET'])
def list_people():
    return jsonify(person_service.list_people())

@person_controller.route('/people', methods=['POST'])
def add_person():
    data = request.get_json()
    person_service.add_person(data['person_id'], data['name'])
    return jsonify({'message': 'Person added successfully'})