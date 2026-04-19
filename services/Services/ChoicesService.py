from Domain.Entities.ChoiceModel import ChoiceModel
from Infrastructure.Setups.ConnectionSetup import context

class ChoicesService:
    @staticmethod
    def get_all_choices():
        choices = context.session.query(ChoiceModel).all()
        return [{"id": choice.id, "description": choice.description} for choice in choices]