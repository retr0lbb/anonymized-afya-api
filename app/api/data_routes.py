from flask import Blueprint, jsonify, send_file

from app.errors.models import ErrorResponseModel
from app.services.DataService import DataService
from flask import current_app

data_bp = Blueprint("data", __name__)


@data_bp.route("/data/update", methods=["GET"])
def get_data():
    """Fetch today's survey data and return it as a downloadable Excel file."""
    try:
        data = DataService.get_all_data()
        status = DataService.transform_data_into_excel(data)

        if not status:
            return jsonify(ErrorResponseModel(Errors=["Erro no processamento do arquivo"]).model_dump()), 500

        output_path = current_app.config["EXCEL_OUTPUT"]
        return send_file(
            path_or_file=output_path,
            as_attachment=True,
            download_name="Afya_atualizado.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    except Exception as e:
        print(f"Erro: {e}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500
