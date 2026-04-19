from flask_sqlalchemy import SQLAlchemy

# Inicializar o SQLAlchemy
context = SQLAlchemy(session_options={"expire_on_commit": False})

# URL de conexão configurável (substituir por variáveis locais apropriadas)
url_context = "mysql+pymysql://user:password@localhost/database"
