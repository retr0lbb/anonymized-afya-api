from flask import jsonify, send_file
from Services.Services.DataService import DataService
from Application.Models.Responses.ErrorResponseModel import ErrorResponseModel
from Infrastructure.Setups.LoggerSetup import log

class DataController:
    @staticmethod
    def setup_controller(app):
        @app.route('/data/update', methods=['GET'])
        def get_data():
            try:
                data = DataService.get_all_data()
                status = DataService.transform_data_into_excel(data)

                if(status == False):
                    return jsonify(ErrorResponseModel(Errors=['Erro no processamento do arquivo']).dict()), 500
                    
                path = "Services/Services/utils/out/AFYA_Atualizado.xlsx"
                return send_file(
                    path_or_file=path,
                    as_attachment=True,
                    download_name=f"Afya_atualizado.xlsx",
                    mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            except Exception as e:
                print(e)
                return jsonify(ErrorResponseModel(Errors=['Erro interno']).dict()), 500