# Serviço para lidar com Surveys
# Originalmente em services/Services/SurveyService.py

from app.models.SurveyModel import SurveyModel

class SurveyService:
    def __init__(self):
        self.surveys = []

    def add_survey(self, survey_id: int, title: str):
        survey = SurveyModel(survey_id, title)
        self.surveys.append(survey)

    def list_surveys(self):
        return [survey.to_dict() for survey in self.surveys]