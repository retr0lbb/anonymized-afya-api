import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Unified application configuration loaded from environment variables."""

    # Database
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://admin:admin@mysql:3306/afya"
    )
    print(f"SQLALCHEMY_DATABASE_URI: {SQLALCHEMY_DATABASE_URI}")

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # CORS
    CORS_ORIGINS = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:3003",
        "http://localhost:3004",
        "http://localhost:3005",
        "http://localhost:3006",
        "https://afya.picbrand.dev.br",
        "https://afya-dashboard.picbrand.dev.br",
    ]

    # Paths
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    INPUT_DIR = os.path.join(DATA_DIR, "input")
    OUTPUT_DIR = os.path.join(DATA_DIR, "output")
    CSV_PATH = os.path.join(OUTPUT_DIR, "merged.csv")
    EXCEL_TEMPLATE = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "utils", "templates", "Afya_Base_100.xlsx"
    )
    EXCEL_OUTPUT = os.path.join(OUTPUT_DIR, "AFYA_Atualizado.xlsx")