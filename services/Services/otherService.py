from requests import request
import xml.etree.ElementTree as ET
import os

class OtherServices:
    def __init__(self):
        pass

    @staticmethod
    def find_doctor_by_crm(crm, uf: str) -> str:
        crm = str(crm).strip()
        file_path = os.path.join(os.path.dirname(__file__), '..', 'input', f'{uf.upper()}.txt')
        try:
            with open(file_path, mode='r', encoding='utf-8') as file:
                for line in file:
                    if not line.strip():
                        continue

                    parts = line.strip().split("!")

                    if len(parts) < 3:
                        continue

                    current_crm = parts[0].strip()

                    if(current_crm == crm):
                        return parts[2].strip()
        except FileNotFoundError:
            print("couldn find from files")

        return None
    


    @staticmethod
    def get_crm_by_api(crm, uf):
        url = "https://ws.cfm.org.br:8080/WebServiceConsultaMedicos/ServicoConsultaMedicos"

        headers = {
            "Content-Type": "text/xml;charset=UTF-8",
            "SOAPAction": "",  # se for necessário, preencha aqui conforme a documentação da API
        }

        xml_body = f"""<?xml version="1.0" encoding="UTF-8"?>
<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/" xmlns:ser="http://servico.cfm.org.br/">
   <soapenv:Header/>
   <soapenv:Body>
      <ser:Consultar>
         <crm>{crm}</crm>
         <uf>{uf}</uf>
         <chave>BV7GJ10U</chave>
      </ser:Consultar>
   </soapenv:Body>
</soapenv:Envelope>"""


        response = request(url=url,data=xml_body.encode("utf-8"), headers=headers, method="post")

        if response.status_code == 200:

            root = ET.fromstring(response.text)
            # Busca o <dadosMedico> ignorando o namespace
            dados_medico = root.find('.//dadosMedico')

            if dados_medico is None:
                print("Resposta XML:")
                print(response.text)
                raise Exception("Não foi possível encontrar os dados do médico.")
            
            
            data = {
                'nome': dados_medico.findtext('nome'),
            }

            return data["nome"]
        else:
            raise Exception(f"Erro na requisição SOAP: {response.status_code} - {response.text}")
        