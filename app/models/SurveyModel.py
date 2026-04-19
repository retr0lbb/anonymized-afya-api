from app.db.setup.connection import context
from sqlalchemy import Table, Column, Integer, ForeignKey
from sqlalchemy.orm import relationship
from models.FacultyInterestModel import FacultyInterestModel

survey_faculty_interests = Table(
    "survey_faculty_interests",
    context.metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("survey_id", Integer, ForeignKey("surveys.id", ondelete="CASCADE")),
    Column("faculty_interest_id", Integer, ForeignKey("faculty_interests.id", ondelete="CASCADE"))
)

class SurveyModel(context.Model):
    __tablename__ = 'surveys'

    id = context.Column(context.Integer, primary_key=True, autoincrement=True)
    user_id = context.Column(context.Integer, context.ForeignKey("users.id"), nullable=False)
    moment_id = context.Column(context.Integer, context.ForeignKey("moments.id"), nullable=False)
    knows_afya = context.Column(context.Boolean, nullable=False, default=False)
    uses_afya_products = context.Column(context.Boolean, nullable=False, default=False)
    stars = context.Column(context.Integer, nullable=False)
    updated_date = context.Column(context.TIMESTAMP, server_default=context.func.current_timestamp(), onupdate=context.func.current_timestamp())

    user = context.relationship("PersonModel", back_populates="surveys")
    moment = context.relationship("MomentModel")

    faculty_interests = context.relationship(
        FacultyInterestModel,
        secondary=survey_faculty_interests,
        back_populates="surveys"
    )