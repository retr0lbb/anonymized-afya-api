from app.extensions import db


class FacultyInterestModel(db.Model):
    __tablename__ = "faculty_interests"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    description = db.Column(db.String(100), nullable=False)

    # N:N relationship with SurveyModel
    surveys = db.relationship(
        "SurveyModel",
        secondary="survey_faculty_interests",
        back_populates="faculty_interests",
    )
