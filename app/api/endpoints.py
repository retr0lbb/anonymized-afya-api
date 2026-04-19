from flask import Flask, jsonify, request
from app.bot.bot_service import ScrapeService
from app.api.controllers.ChoicesController import choices_controller
from app.api.controllers.SurveyController import survey_controller
from app.api.controllers.PersonController import person_controller
from app.api.controllers.MomentsController import moments_controller
from app.api.controllers.DataController import data_controller

app = Flask(__name__)
bot = ScrapeService()

# Registrar controladores no app
app.register_blueprint(choices_controller, url_prefix='/api')
app.register_blueprint(survey_controller, url_prefix='/api')
app.register_blueprint(person_controller, url_prefix='/api')
app.register_blueprint(moments_controller, url_prefix='/api')
app.register_blueprint(data_controller, url_prefix='/api')

# Endpoint para buscar médico via CRM
@app.route('/doctors/<crm>', methods=['GET'])
def get_doctor(crm):
    doctor = bot.scrape_site(crm)
    if doctor:
        return jsonify({'crm': crm, 'name': doctor}), 200
    return jsonify({'error': 'CRM not found'}), 404

# Endpoint para listar/add médicos a partir do CSV
@app.route('/doctors', methods=['GET', 'POST'])
def manage_doctors():
    if request.method == 'GET':
        # Aqui faremos a leitura do CSV
        return jsonify({'message': 'Listar médicos trabalhando...'}), 200
    if request.method == 'POST':
        # Aqui adicionaremos médicos no CSV
        return jsonify({'message': 'Adicionar médico trabalhando...'}), 201