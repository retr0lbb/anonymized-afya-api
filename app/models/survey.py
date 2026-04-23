from app.extensions import db

# Association tables for M:N relationships
survey_faculty_interests = db.Table(
    "survey_faculty_interests",
    db.Column("id", db.Integer, primary_key=True, autoincrement=True),
    db.Column(
        "survey_id",
        db.Integer,
        db.ForeignKey("surveys.id", ondelete="CASCADE"),
    ),
    db.Column(
        "faculty_interest_id",
        db.Integer,
        db.ForeignKey("faculty_interests.id", ondelete="CASCADE"),
    ),
)

survey_choices = db.Table(
    "survey_choices",
    db.Column("id", db.Integer, primary_key=True, autoincrement=True),
    db.Column(
        "survey_id",
        db.Integer,
        db.ForeignKey("surveys.id", ondelete="CASCADE"),
    ),
    db.Column(
        "choice_id",
        db.Integer,
        db.ForeignKey("choices.id", ondelete="CASCADE"),
    ),
)


class SurveyModel(db.Model):
    __tablename__ = "surveys"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )
    moment_id = db.Column(
        db.Integer, db.ForeignKey("moments.id"), nullable=False
    )
    knows_afya = db.Column(db.Boolean, nullable=False, default=False)
    uses_afya_products = db.Column(db.Boolean, nullable=False, default=False)
    stars = db.Column(db.Integer, nullable=False)
    updated_date = db.Column(
        db.TIMESTAMP,
        server_default=db.func.current_timestamp(),
        onupdate=db.func.current_timestamp(),
    )
    created_at = db.Column(
        db.TIMESTAMP,
        server_default=db.func.current_timestamp(),
    )

    user = db.relationship("PersonModel", back_populates="surveys")
    moment = db.relationship("MomentModel")

    faculty_interests = db.relationship(
        "FacultyInterestModel",
        secondary=survey_faculty_interests,
        back_populates="surveys",
    )

    choices = db.relationship(
        "ChoiceModel",
        secondary=survey_choices,
    )
