# Serviço para lidar com People
# Originalmente em services/Services/PersonService.py

from app.models.PersonModel import PersonModel

class PersonService:
    def __init__(self):
        self.people = []

    def add_person(self, person_id: int, name: str):
        person = PersonModel(person_id, name)
        self.people.append(person)

    def list_people(self):
        return [person.to_dict() for person in self.people]