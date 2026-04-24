from io import BytesIO

import pandas as pd

from app.extensions import db
from sqlalchemy import text
from flask import current_app


class DataService:
    """Fetches survey data from DB and exports it to an Excel file."""

    MOMENT_MAP = {
        "Student": "Estudante",
        "Generalist": "Generalista",
        "Specialist": "Especialista",
        "Other": "Outro",
    }

    SQL_COLUMN_ORDER = [
        "user_updated_date", "survey_updated_date", "name", "phone", "email",
        "privacy_policy", "afya_research", "crm", "is_doctor", "moment",
        "knows_afya", "uses_afya_products", "stars", "choices", "survey_faculty_interests"
    ]

    EXCEL_COLUMNS = [
        "Data Atualização Usuário", "Data Atualização Survey", "Nome", "Telefone", "Email",
        "Política de Privacidade", "Pesquisa Afya", "CRM", "Médico", "Momento",
        "Conhece Afya", "Usa Produtos Afya", "Estrelas", "Escolhas", "Interesses Acadêmicos"
    ]

    BOOL_COLS = ["privacy_policy", "afya_research", "is_doctor", "knows_afya", "uses_afya_products"]

    STR_COLS = [
        "Nome", "Telefone", "Email", "Política de Privacidade",
        "Pesquisa Afya", "CRM", "Médico", "Momento", "Conhece Afya",
        "Usa Produtos Afya", "Escolhas", "Interesses Acadêmicos"
    ]

    XLSXWRITER_OPTIONS = {
        "constant_memory": True,
        "strings_to_formulas": False,
        "strings_to_urls": False,
        "strings_to_numbers": False,  # evita conversão desnecessária
    }

    @staticmethod
    def get_all_data_pd() -> pd.DataFrame:
        query = text("""
            SELECT
                users.updated_date   AS user_updated_date,
                surveys.updated_date AS survey_updated_date,
                users.name,
                users.phone,
                users.email,
                users.privacy_policy,
                users.afya_research,
                users.crm,
                users.is_doctor,
                moments.description  AS moment,
                surveys.knows_afya,
                surveys.uses_afya_products,
                surveys.stars,
                GROUP_CONCAT(DISTINCT choices.description ORDER BY choices.description SEPARATOR ', ')                     AS choices,
                GROUP_CONCAT(DISTINCT faculty_interests.description ORDER BY faculty_interests.description SEPARATOR ', ') AS survey_faculty_interests
            FROM surveys
            JOIN users   ON users.id   = surveys.user_id
            JOIN moments ON moments.id = surveys.moment_id
            LEFT JOIN survey_choices           ON survey_choices.survey_id           = surveys.id
            LEFT JOIN choices                  ON choices.id                          = survey_choices.choice_id
            LEFT JOIN survey_faculty_interests ON survey_faculty_interests.survey_id = surveys.id
            LEFT JOIN faculty_interests        ON faculty_interests.id               = survey_faculty_interests.faculty_interest_id
            GROUP BY surveys.id
        """)

        df = pd.read_sql(query, db.engine, columns=DataService.SQL_COLUMN_ORDER)

        # Booleanos: cast direto para uint8 e map — evita replace() que é lento em 50k rows
        bool_map = {1: "Sim", 0: "Não"}
        for col in DataService.BOOL_COLS:
            df[col] = df[col].astype("uint8").map(bool_map)

        # Datas: formato direto sem dt accessor intermediário
        df["user_updated_date"]   = df["user_updated_date"].dt.strftime("%Y-%m-%d %H:%M:%S")
        df["survey_updated_date"] = df["survey_updated_date"].dt.strftime("%Y-%m-%d %H:%M:%S")

        # Momento: map é O(n) e mais rápido que replace para dicts pequenos
        df["moment"] = df["moment"].map(DataService.MOMENT_MAP).fillna(df["moment"])

        df.columns = DataService.EXCEL_COLUMNS

        # astype em bloco é mais rápido que coluna por coluna
        df[DataService.STR_COLS] = df[DataService.STR_COLS].astype("string")

        return df

    @staticmethod
    def transform_data_into_excel_buffer_optimized(df: pd.DataFrame) -> BytesIO:
        buffer = BytesIO()

        with pd.ExcelWriter(
            buffer,
            engine="xlsxwriter",
            engine_kwargs={"options": DataService.XLSXWRITER_OPTIONS}
        ) as writer:
            df.to_excel(writer, sheet_name="Unificada", index=False)

        buffer.seek(0)
        return buffer