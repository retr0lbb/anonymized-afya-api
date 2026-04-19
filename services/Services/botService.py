from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.select import Select
import csv
import os
from requests import request

def find_doctor_by_crm(csv_file_path: str, crm: str) -> str:
    """
    Searches for a doctor by CRM number (last value in the row).
    
    Args:
        csv_file_path (str): Path to the CSV file.
        crm (str): The CRM number to search for (e.g., "189701").
        
    Returns:
        str: The doctor's name if found, otherwise None.
    """
    with open(csv_file_path, mode='r', encoding='utf-8') as file:
        reader = csv.reader(file)
        for row in reader:
            if not row or len(row) < 3:
                continue  # Skip empty/malformed rows
            
            current_crm = row[2].strip()  # CRM is the 3rd column
            if current_crm == crm:
                return row[0].strip()  # Return the name (1st column)
    
    return None  # CRM not found

class ScrapeService:
    def __init__(self):
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")  
        options.add_argument("--no-sandbox")   
        options.add_argument("--disable-dev-shm-usage")  
        options.add_argument("--window-size=1920,1080")  
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.url_state = 2  # Estado inicial para alternância
        
        self.driver.execute_cdp_cmd("Network.enable", {})
        self.driver.execute_cdp_cmd(
            "Network.setBlockedURLs", {"urls": ["*.css"]}
        )
    
    def try_to_get_from_csv(self, crm):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # Caminho correto para o CSV dentro da pasta output/
        csv_file = os.path.join(base_dir, "output", "merged.csv")
        crm_to_find = crm  # Example: Looking for CRM "189701"
        doctor_name = find_doctor_by_crm(csv_file, crm_to_find)
        return doctor_name
    
    def scrape_site(self, crm):
        try:
            foundCrm = self.try_to_get_from_csv(crm)
            if foundCrm is not None:
                return foundCrm
            if self.url_state == 1:
                result = self.scrap_using_url1(crm)
            else:
                result = self.scrap_using_url2(crm)
            
            # Alterna o estado para a próxima requisição
            # self.url_state = 1 - self.url_state
            return result
        except Exception as e:
            print(f"Erro: {e}")
            return None
    
    def scrap_using_url1(self, crm: str, uf: str):
        print("begin of scrape1")
        try:
            url1 = "https://portal.cfm.org.br/busca-medicos"            
            self.driver.get(url1)
            
            input_field = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.ID, "crm"))
            )
            input_field.send_keys(crm)

            selectInput = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.ID, "uf"))
            )

            select = Select(selectInput)
            select.select_by_value(uf)
            
            submit_button = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button.w-100.btn-buscar.btnPesquisar"))
            )
            submit_button.click()

            medic_name = WebDriverWait(self.driver, 7).until(
                EC.presence_of_element_located((By.TAG_NAME, "h4"))
            )
            return medic_name.text
        except Exception as e:
            print(f"Erro no scraping (URL1): {e}")
            return None
    
    def scrap_using_url2(self, crm: str):
        print("begin of scrape2")
        try:
            url2 = "https://guiamedico.cremesp.org.br/"            
            self.driver.get(url2)
            
            input_field = WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.ID, "crm"))
            )
            input_field.send_keys(crm)
            
            submit_button = WebDriverWait(self.driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, "button.btn-crm.mt-sm-1.mt-xs-1.btn-light.btn"))
            )
            submit_button.click()

            name_td = WebDriverWait(self.driver, 7).until(
                EC.presence_of_element_located((By.XPATH, "//tr[contains(@class, 'pointer')]/td[1]"))
            )
            if name_td.text or name_td.text is not "null":
                return name_td.text
            return None
        except Exception as e:
            print(f"Erro no scraping (URL2): {e}")
            return None
        
    
    
    def close(self):
        self.driver.quit()