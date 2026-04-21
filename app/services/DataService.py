import shutil
from openpyxl import load_workbook
from datetime import datetime, timedelta

from app.extensions import db
from sqlalchemy import text
from flask import current_app


class DataService:
    """Fetches survey data from DB and exports it to an Excel file."""

    # Translation map for moment descriptions
    MOMENT_MAP = {
        "Student": "Estudante",
        "Generalist": "Generalista",
        "Specialist": "Especialista",
        "Other": "Outro",
    }

    @staticmethod
    def get_all_data() -> list:
        """Fetch all survey data joined across tables for today."""
        hoje = datetime.now()
        inicio = hoje.replace(hour=0, minute=0, second=0, microsecond=0)
        fim = inicio + timedelta(days=1)

        query = text("""
            SELECT
                users.updated_date   AS user_updated_date,
                surveys.updated_date AS survey_updated_date,
                users.id,
                users.name,
                users.phone,
                users.email,
                users.privacy_policy,
                users.afya_research,
                users.crm,
                users.is_doctor,
                moments.description AS moment,
                surveys.knows_afya,
                surveys.uses_afya_products,
                surveys.stars,
                surveys.updated_date,
                GROUP_CONCAT(DISTINCT choices.description SEPARATOR ', ') AS choices,
                GROUP_CONCAT(DISTINCT faculty_interests.description SEPARATOR ', ') AS survey_faculty_interests
            FROM users
            JOIN surveys ON surveys.user_id = users.id
            JOIN moments ON surveys.moment_id = moments.id
            LEFT JOIN survey_choices ON survey_choices.survey_id = surveys.id
            LEFT JOIN choices ON choices.id = survey_choices.choice_id
            LEFT JOIN survey_faculty_interests ON survey_faculty_interests.survey_id = surveys.id
            LEFT JOIN faculty_interests ON faculty_interests.id = survey_faculty_interests.faculty_interest_id
            WHERE surveys.updated_date >= :inicio
              AND surveys.updated_date <  :fim
            GROUP BY
                users.id,
                users.name,
                users.phone,
                users.email,
                users.privacy_policy,
                users.afya_research,
                users.crm,
                users.is_doctor,
                moments.description,
                surveys.knows_afya,
                surveys.uses_afya_products,
                surveys.stars,
                surveys.updated_date;
        """)

        data = db.session.execute(query, {"inicio": inicio, "fim": fim})

        mapped_data = []
        for row in data.fetchall():
            pt_moment = DataService.MOMENT_MAP.get(row.moment, row.moment)

            mapped_data.append({
                "name": row.name,
                "phone": row.phone,
                "email": row.email,
                "privacy_policy": bool(row.privacy_policy),
                "afya_research": bool(row.afya_research),
                "crm": row.crm,
                "medic": bool(row.is_doctor),
                "updated_date": (
                    row.user_updated_date.strftime("%Y-%m-%d %H:%M:%S")
                    if row.user_updated_date else None
                ),
                "moment": pt_moment,
                "knows_afya": bool(row.knows_afya),
                "uses_afya_products": bool(row.uses_afya_products),
                "stars": row.stars,
                "survey_updated_date": (
                    row.survey_updated_date.strftime("%Y-%m-%d %H:%M:%S")
                    if row.survey_updated_date else None
                ),
                "choices": row.choices,
                "survey_faculty_interests": row.survey_faculty_interests,
            })

        return mapped_data

    @staticmethod
    def transform_data_into_excel(data: list) -> bool:
        """Copy the Excel template, clear its rows, and fill with survey data."""
        try:
            template_path = current_app.config["EXCEL_TEMPLATE"]
            output_path = current_app.config["EXCEL_OUTPUT"]

            import os
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            if len(data) <= 0:
                print(" ❌ Não há dados para inserir")
                return False

            shutil.copyfile(template_path, output_path)
            print(f" ✅ 1/3 Arquivo copiado com sucesso para: {output_path}")

            wb = load_workbook(output_path)
            sheet = wb["Unificada"]

            # Clear existing data rows (keep header)
            sheet.delete_rows(2, sheet.max_row)
            wb.save(output_path)
            print(" ✅ 2/3 Limpeza de linhas completa")

            for entry in data:
                sheet.append([
                    entry["name"],
                    entry["phone"],
                    entry["email"],
                    "Sim" if entry["privacy_policy"] else "Não",
                    "Sim" if entry["afya_research"] else "Não",
                    entry["crm"] if entry["crm"] else "",
                    "Sim" if entry["medic"] else "Não",
                    entry["updated_date"],
                    entry["moment"],
                    "Sim" if entry["knows_afya"] else "Não",
                    "Sim" if entry["uses_afya_products"] else "Não",
                    entry["stars"],
                    entry["survey_updated_date"],
                    entry["choices"],
                    entry["survey_faculty_interests"],
                ])

            wb.save(output_path)
            print(" ✅ 3/3 Inserção de dados feita com sucesso")
            return True

        except Exception as e:
            print(f"Erro ao tentar converter os arquivos: {e}")
            return False