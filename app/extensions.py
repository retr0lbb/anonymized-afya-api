from flask_sqlalchemy import SQLAlchemy

# Single SQLAlchemy instance, initialized without an app.
# Call db.init_app(app) inside the app factory.
# For the database schema, see spec/schema.sql
db = SQLAlchemy(session_options={"expire_on_commit": False})