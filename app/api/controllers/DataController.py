# Controlador para Dados Genéricos
from flask import Blueprint, jsonify, request
from app.services.DataService import DataService

data_controller = Blueprint('data', __name__)
data_service = DataService()

@data_controller.route('/data', methods=['GET'])
def list_data():
    return jsonify(data_service.list_data())

@data_controller.route('/data', methods=['POST'])
def add_data():
    item = request.get_json()  # Expecta um item genérico
    data_service.add_data(item)
    return jsonify({'message': 'Data added successfully'})