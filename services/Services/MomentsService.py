from Domain.Entities.MomentModel import MomentModel
from Infrastructure.Setups.ConnectionSetup import context

class MomentsService:
    @staticmethod
    def get_all_moments():
        moments = context.session.query(MomentModel).all()        
        return [{"id": moment.id, "description": moment.description} for moment in moments]