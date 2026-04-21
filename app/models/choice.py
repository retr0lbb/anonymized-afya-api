from app.extensions import db


class ChoiceModel(db.Model):
    __tablename__ = "choices"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    description = db.Column(db.String(50), nullable=False)
