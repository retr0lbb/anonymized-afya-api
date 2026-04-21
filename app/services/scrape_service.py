import csv
import os

from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.select import Select

from flask import current_app


def _find_doctor_in_csv(csv_file_path: str, crm: str):
    """
    Look up a doctor's name by CRM in the merged CSV file.
    CSV format: name, ..., crm  (CRM is the 3rd column, index 2).
    Returns the doctor name if found, None otherwise.
    """
    try:
        with open(csv_file_path, mode="r", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if not row or len(row) < 3:
                    continue
                if row[2].strip() == crm:
                    return row[0].strip()
    except FileNotFoundError:
        print(f"Arquivo CSV não encontrado em {csv_file_path}")
    return None


class ScrapeService:
    """
    Selenium-based CRM scraper with CSV cache.

    The Chrome driver is initialized lazily on first use to avoid
    blocking app startup when Chrome/chromedriver is unavailable.
    """

    def __init__(self):
        self._driver = None

    def _ensure_driver(self):
        """Initialize the headless Chrome driver on first use."""
        if self._driver is not None:
            return

        options = Options()
        options.add_argument("--headless")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument(
            "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36"
        )

        service = Service(ChromeDriverManager().install())
        self._driver = webdriver.Chrome(service=service, options=options)

        # Block CSS for faster page loads
        self._driver.execute_cdp_cmd("Network.enable", {})
        self._driver.execute_cdp_cmd("Network.setBlockedURLs", {"urls": ["*.css"]})

    def scrape_site(self, crm: str):
        """
        Look up a doctor name by CRM.
        Strategy: CSV cache first → Selenium scrape as fallback.
        """
        try:
            # 1. Try CSV cache
            csv_path = current_app.config["CSV_PATH"]
            cached = _find_doctor_in_csv(csv_path, crm)
            if cached is not None:
                return cached

            # 2. Fallback to scraping (try URL2 first — lighter page)
            self._ensure_driver()
            result = self._scrape_cremesp(crm)
            if result:
                return result

            # 3. Second fallback
            result = self._scrape_cfm(crm)
            return result

        except Exception as e:
            print(f"Erro no scraping: {e}")
            return None

    def _scrape_cfm(self, crm: str, uf: str = "SP"):
        """Scrape portal.cfm.org.br for doctor name."""
        print("begin of scrape (CFM)")
        try:
            self._driver.get("https://portal.cfm.org.br/busca-medicos")

            input_field = WebDriverWait(self._driver, 5).until(
                EC.presence_of_element_located((By.ID, "crm"))
            )
            input_field.send_keys(crm)

            select_input = WebDriverWait(self._driver, 5).until(
                EC.presence_of_element_located((By.ID, "uf"))
            )
            Select(select_input).select_by_value(uf)

            submit_btn = WebDriverWait(self._driver, 5).until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, "button.w-100.btn-buscar.btnPesquisar")
                )
            )
            submit_btn.click()

            medic_name = WebDriverWait(self._driver, 7).until(
                EC.presence_of_element_located((By.TAG_NAME, "h4"))
            )
            return medic_name.text

        except Exception as e:
            print(f"Erro no scraping (CFM): {e}")
            return None

    def _scrape_cremesp(self, crm: str):
        """Scrape guiamedico.cremesp.org.br for doctor name."""
        print("begin of scrape (CREMESP)")
        try:
            self._driver.get("https://guiamedico.cremesp.org.br/")

            input_field = WebDriverWait(self._driver, 5).until(
                EC.presence_of_element_located((By.ID, "crm"))
            )
            input_field.send_keys(crm)

            submit_btn = WebDriverWait(self._driver, 5).until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, "button.btn-crm.mt-sm-1.mt-xs-1.btn-light.btn")
                )
            )
            submit_btn.click()

            name_td = WebDriverWait(self._driver, 7).until(
                EC.presence_of_element_located(
                    (By.XPATH, "//tr[contains(@class, 'pointer')]/td[1]")
                )
            )
            # FIX: was using `is not "null"` (identity check) — now uses != (equality)
            if name_td.text and name_td.text != "null":
                return name_td.text
            return None

        except Exception as e:
            print(f"Erro no scraping (CREMESP): {e}")
            return None

    def close(self):
        """Shut down the Chrome driver."""
        if self._driver:
            self._driver.quit()
            self._driver = None
