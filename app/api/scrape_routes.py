from flask import Blueprint, jsonify, request

from app.errors.models import ErrorResponseModel
from app.services.scrape_service import ScrapeService

scrape_bp = Blueprint("scrape", __name__)

# Lazy-initialized singleton — Chrome driver starts only on first request
_scraper = None


def _get_scraper():
    global _scraper
    if _scraper is None:
        _scraper = ScrapeService()
    return _scraper


@scrape_bp.route("/doctors/<crm>", methods=["GET"])
def get_doctor_by_crm(crm):
    """Look up a doctor by CRM number (CSV cache → Selenium scrape)."""
    try:
        scraper = _get_scraper()
        doctor = scraper.scrape_site(crm)

        if doctor:
            return jsonify({"crm": crm, "name": doctor}), 200
        return jsonify(ErrorResponseModel(Errors=["CRM não encontrado"]).model_dump()), 404

    except Exception as e:
        print(f"Erro: {e}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500


@scrape_bp.route("/doctors", methods=["POST"])
def get_doctor_by_crm_body():
    """Alternative: pass CRM in the request body as JSON { "crm": "123456" }."""
    crm_request = request.get_json()

    if not crm_request or not crm_request.get("crm"):
        return jsonify(ErrorResponseModel(Errors=["CRM deve ser fornecido"]).model_dump()), 400

    try:
        scraper = _get_scraper()
        fullname = scraper.scrape_site(crm_request["crm"])

        if fullname:
            return jsonify({"name": fullname}), 200
        return jsonify(ErrorResponseModel(Errors=["Erro ao buscar nome por CRM"]).model_dump()), 404

    except Exception as e:
        print(f"Erro: {e}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500
