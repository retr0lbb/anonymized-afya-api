# Serviço para lidar com Moments
# Originalmente em services/Services/MomentsService.py

from app.models.MomentModel import MomentModel

class MomentsService:
    def __init__(self):
        self.moments = []

    def add_moment(self, moment_id: int, event: str):
        moment = MomentModel(moment_id, event)
        self.moments.append(moment)

    def list_moments(self):
        return [moment.to_dict() for moment in self.moments]