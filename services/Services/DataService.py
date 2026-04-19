import shutil
from openpyxl import load_workbook
from datetime import datetime
# from utils import data
from Infrastructure.Setups.ConnectionSetup import context
from sqlalchemy import text
from datetime import datetime, timedelta

class DataService:

    @staticmethod
    def get_all_data():

        hoje = datetime.now()
        inicio = hoje.replace(hour=0, minute=0, second=0, microsecond=0)
        fim = inicio + timedelta(days=1)

        inicio_str = inicio.strftime("%Y-%m-%d %H:%M:%S")
        fim_str = fim.strftime("%Y-%m-%d %H:%M:%S")


        # mapa de tradução moment -> moment_pt
        moment_map = {
            'Student':     'Estudante',
            'Generalist':  'Generalista',
            'Specialist':  'Especialista',
            'Other':       'Outro'
        }

        query = f"""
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
            WHERE surveys.updated_date >= '{inicio_str}'
              AND surveys.updated_date <  '{fim_str}'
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
        """
        userConcat = text(query)
        data = context.session.execute(userConcat)

        mappedData = []
        for row in data.fetchall():
            # traduz o moment
            pt_moment = moment_map.get(row.moment, row.moment)

            mappedData.append({
                "name":                        row.name,
                "phone":                       row.phone,
                "email":                       row.email,
                "privacy_policy":              bool(row.privacy_policy),
                "afya_research":               bool(row.afya_research),
                "crm":                         row.crm,
                "medic":                       bool(row.is_doctor),
                "updated_date":        row.user_updated_date.strftime("%Y-%m-%d %H:%M:%S")    if row.user_updated_date   else None,
                "moment":                      pt_moment,              # usa o valor traduzido
                "knows_afya":                  bool(row.knows_afya),
                "uses_afya_products":          bool(row.uses_afya_products),
                "stars":                       row.stars,
                "survey_updated_date": row.survey_updated_date.strftime("%Y-%m-%d %H:%M:%S") if row.survey_updated_date else None,
                "choices":                     row.choices,
                "survey_faculty_interests":    row.survey_faculty_interests
            })

        return mappedData




    @staticmethod
    def transform_data_into_excel(data):
        try:
            path = "Services/Services/utils/Afya_Base_100.xlsx"
            copy_path = "Services/Services/utils/out/AFYA_Atualizado.xlsx"

            if len(data) <= 0:
                print(" ❌ Nao ha dados para inserir")

            shutil.copyfile(path, copy_path)
            print(f" ✅ 1/3 Arquivo copiado com sucesso para: {copy_path}")

            wb = load_workbook(copy_path)
            sheet = wb["Unificada"]

            lines = list(sheet.iter_rows(min_row=2, values_only=True))

            if not lines:
                print(" ❌ Copia mal sucedida Sem linhas para ler")
            #('Bruno Romeu Zanzini', 11951068306, 'Bruno.romeu79@gmail.com', 'Sim', 'Sim', '184146/sp', 'Sim', datetime.datetime(2025, 4, 3, 11, 12, 47), 'Especialista', 'Sim', 'Sim', 5, datetime.datetime(2025, 4, 3, 11, 13, 57), 'AfyaWhitebook', 'Não tenho interesse')
        
            sheet.delete_rows(2, sheet.max_row)
            wb.save(copy_path)
            print(" ✅ 2/3 Limpeza de linhas completa")

            for entry in data:
                sheet.append([
                    entry["name"],
                    entry["phone"],
                    entry["email"],
                    'Sim' if entry["privacy_policy"] else 'Não',  # Sim/Não para booleanos
                    'Sim' if entry["afya_research"] else 'Não',  # Sim/Não para booleanos
                    entry["crm"] if entry["crm"] else '',
                    'Sim' if entry["medic"] else 'Não',  # Sim/Não para booleanos
                    entry["updated_date"],
                    entry["moment"],
                    'Sim' if entry["knows_afya"] else 'Não',  # Sim/Não para booleanos
                    'Sim' if entry["uses_afya_products"] else 'Não',  # Sim/Não para booleanos
                    entry["stars"],
                    entry["survey_updated_date"],
                    entry["choices"],
                    entry["survey_faculty_interests"]
                ])

            wb.save(copy_path)
            print(" ✅ 3/3 Inserção de dados feita com sucesso")
            return True
        except Exception as e:
            print("Erro ao tentar converter os arquivos")
            return False