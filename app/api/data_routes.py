from flask import Blueprint, jsonify, send_file, stream_with_context, Response
import time

from app.errors.models import ErrorResponseModel
from app.services.DataService import DataService

data_bp = Blueprint("data", __name__)


@data_bp.route("/data/update", methods=["GET"])
def get_data():
    """Fetch survey data and stream it as a downloadable Excel file."""
    try:
        t0 = time.time()
        df = DataService.get_all_data_pd()
        t1 = time.time()
        print(f"⏱ get_all_data: {t1 - t0:.2f}s")

        if df.empty:
            return jsonify(ErrorResponseModel(Errors=["Sem dados para processar"]).model_dump()), 404

        excel_buffer = DataService.transform_data_into_excel_buffer_optimized(df)
        t2 = time.time()
        print(f"⏱ transform_data_into_excel_buffer: {t2 - t1:.2f}s")

        if excel_buffer is None:
            return jsonify(ErrorResponseModel(Errors=["Erro no processamento do arquivo"]).model_dump()), 500

        return send_file(
            path_or_file=excel_buffer,
            as_attachment=True,
            download_name="Afya_atualizado.xlsx",
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    except Exception as e:
        print(f"Erro: {e}")
        return jsonify(ErrorResponseModel(Errors=["Erro interno"]).model_dump()), 500