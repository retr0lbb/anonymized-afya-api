from app.extensions import db


class MomentModel(db.Model):
    __tablename__ = "moments"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    description = db.Column(db.String(50), nullable=False)
