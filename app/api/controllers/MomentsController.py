# Controlador para Moments
from flask import Blueprint, jsonify, request
from app.services.MomentsService import MomentsService

moments_controller = Blueprint('moments', __name__)
moments_service = MomentsService()

@moments_controller.route('/moments', methods=['GET'])
def list_moments():
    return jsonify(moments_service.list_moments())

@moments_controller.route('/moments', methods=['POST'])
def add_moment():
    data = request.get_json()
    moments_service.add_moment(data['moment_id'], data['event'])
    return jsonify({'message': 'Moment added successfully'})