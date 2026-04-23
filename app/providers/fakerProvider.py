import json
from faker import Faker
from faker.providers import BaseProvider

# 1. Instancia o Faker
fake = Faker("pt_BR")

class FakerProvider(BaseProvider):
    def medicalMoments(self) -> int:
        return self.random_element([1, 2, 3, 4])

    def facultyInterests(self):
        # random_elements retorna uma lista por padrão
        elements = self.random_elements(elements=[1, 2, 3, 4], unique=True)
        if 4 in elements:
            return [4]
        return elements

    def generatePerson(self):
        first_name = self.generator.first_name()
        last_name = self.generator.last_name()
        full_name = f"{first_name} {last_name}"
        user_part = f"{first_name.lower()}.{last_name.lower()}"
        email = f"{user_part}@{self.generator.free_email_domain()}"
    
        is_doctor = self.generator.boolean()
    
        return {
            "name": full_name,
            "cpf": self.generator.ssn(),
            "birth_date": self.generator.date_of_birth(minimum_age=18).isoformat(),
            "phone": self.generator.bothify("###########"),
            "email": email, # Agora o e-mail bate com o nome!
            "privacy_policy": self.generator.boolean(),
            "afya_research": self.generator.boolean(),
            "crm": self.generator.bothify(text='#####') if is_doctor else None,
            "is_doctor": is_doctor
        }

    def generateSurvey(self, userid):
        return {
            "user_id": userid,
            "moment_id": self.medicalMoments(),
            "faculty_interest_ids": self.facultyInterests(),
            "knows_afya": self.generator.boolean(),
            "uses_afya_products": self.generator.boolean(),
            "stars": self.generator.random_int(min=1, max=5),
            "choice_ids": self.generator.random_elements(elements=[1, 2, 3, 4, 5, 6], length=3)
        }

    def generateBulk(self, count):
        persons = []
        for _ in range(count):
            persons.append(self.generatePerson())
        return persons

fake.add_provider(FakerProvider)