from Infrastructure.Setups.ConnectionSetup import context

class FacultyInterestModel(context.Model):
    __tablename__ = "faculty_interests"

    id = context.Column(context.Integer, primary_key=True, autoincrement=True)
    description = context.Column(context.String(100), nullable=False)

    # 🔁 Relacionamento N:N com SurveyModel
    surveys = context.relationship(
        "SurveyModel",
        secondary="survey_faculty_interests",
        back_populates="faculty_interests"
    )