from flask import jsonify, request
from Services.Services.ScrapeService import ScrapeService
from Application.Models.Responses.ErrorResponseModel import ErrorResponseModel
from Infrastructure.Setups.LoggerSetup import log

# Criando uma instância única do ScrapeService
scraper_instance = ScrapeService()

class ScrapeController:
    @staticmethod
    def setup_controller(app):
        @app.route('/get-crm-data', methods=['POST'])
        def get_name_by_crm():
            crm_request = request.get_json()

            if not crm_request.get("crm"):
                return jsonify(ErrorResponseModel(Errors=["Erro Cliente CRM deve ser fornecido"]))

            try:
                fullname = scraper_instance.scrape_site(crm_request["crm"])
                if fullname == "null":
                    return jsonify(ErrorResponseModel(Errors=['Erro ao buscar nome por crm']).dict()), 500 
                return jsonify({"name": fullname}), 200

            except Exception as e:
                log.error(f"{str(e)}")
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500