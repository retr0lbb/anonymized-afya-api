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

    BOOL_MAP = {True: "Sim", False: "Não"}

    # Headers fixos — mesma ordem da planilha template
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

    @staticmethod
    def get_all_data() -> list:
        """Fetch all survey data joined across tables."""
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

        rows = db.session.execute(query).fetchall()

        bool_map   = DataService.BOOL_MAP
        moment_map = DataService.MOMENT_MAP

        mapped_data = [
            {
                "name":                     row.name,
                "phone":                    row.phone,
                "email":                    row.email,
                "privacy_policy":           bool_map[bool(row.privacy_policy)],
                "afya_research":            bool_map[bool(row.afya_research)],
                "crm":                      row.crm or "",
                "medic":                    bool_map[bool(row.is_doctor)],
                "updated_date": (
                    row.user_updated_date.strftime("%Y-%m-%d %H:%M:%S")
                    if row.user_updated_date else None
                ),
                "moment":                   moment_map.get(row.moment, row.moment),
                "knows_afya":               bool_map[bool(row.knows_afya)],
                "uses_afya_products":       bool_map[bool(row.uses_afya_products)],
                "stars":                    row.stars,
                "survey_updated_date": (
                    row.survey_updated_date.strftime("%Y-%m-%d %H:%M:%S")
                    if row.survey_updated_date else None
                ),
                "choices":                  row.choices,
                "survey_faculty_interests": row.survey_faculty_interests,
            }
            for row in rows
        ]

        return mapped_data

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
        df = pd.read_sql(query, db.engine)

        df = df[DataService.SQL_COLUMN_ORDER]

        df[['privacy_policy', 'afya_research', 'is_doctor', 'knows_afya', 'uses_afya_products']] = \
            df[['privacy_policy', 'afya_research', 'is_doctor', 'knows_afya', 'uses_afya_products']].replace({
                True: "Sim", False: "Não", 1: "Sim", 0: "Não"
            })
        
        df['user_updated_date'] = df['user_updated_date'].dt.strftime("%Y-%m-%d %H:%M:%S")
        df['survey_updated_date'] = df['survey_updated_date'].dt.strftime("%Y-%m-%d %H:%M:%S")
        df['moment'] = df['moment'].replace(DataService.MOMENT_MAP)

        

        df.columns = DataService.EXCEL_COLUMNS

        cols_to_string = [
        "Nome", "Telefone", "Email", "Política de Privacidade", 
        "Pesquisa Afya", "CRM", "Médico", "Momento", "Conhece Afya", 
        "Usa Produtos Afya", "Escolhas", "Interesses Acadêmicos"
        ]
        
        df[cols_to_string] = df[cols_to_string].astype(str)
        return df




    @staticmethod
    def transform_data_into_excel_buffer_optimized(df: pd.DataFrame) -> BytesIO:
        buffer = BytesIO()
        # Se a velocidade for crítica, use CSV em vez de Excel
        # df.to_csv(buffer, index=False) 

        options = {'constant_memory': True, 'strings_to_formulas': False, 'strings_to_urls': False}

        with pd.ExcelWriter(buffer, engine="xlsxwriter", engine_kwargs={'options': options}) as writer:
            df.to_excel(writer, sheet_name="Unificada", index=False)

        buffer.seek(0)
        return buffer