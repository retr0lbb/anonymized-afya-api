from app.extensions import db


class PersonModel(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False)
    cpf = db.Column(db.String(14), unique=True, nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(255), unique=True, nullable=False)
    privacy_policy = db.Column(db.Boolean, nullable=False, default=False)
    afya_research = db.Column(db.Boolean, nullable=False, default=False)
    crm = db.Column(db.String(50), nullable=True)
    is_doctor = db.Column(db.Boolean, nullable=False, default=False)
    updated_date = db.Column(
        db.TIMESTAMP,
        server_default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )
    created_at = db.Column(
        db.TIMESTAMP,
        server_default=db.func.current_timestamp(),
    )

    surveys = db.relationship("SurveyModel", back_populates="user")
