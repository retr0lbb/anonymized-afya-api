# Serviço para lidar com Choices
# Originalmente em services/Services/ChoicesService.py

from app.models.ChoiceModel import ChoiceModel

class ChoicesService:
    def __init__(self):
        self.choices = []

    def add_choice(self, choice_id: int, description: str):
        choice = ChoiceModel(choice_id, description)
        self.choices.append(choice)

    def list_choices(self):
        return [choice.to_dict() for choice in self.choices]