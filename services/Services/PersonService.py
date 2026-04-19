from Domain.Entities.PersonModel import PersonModel
from Infrastructure.Setups.ConnectionSetup import context
import re

class PersonService:
    @staticmethod
    def create_person(data):
        errors = []

        required_fields = ["name", "cpf", "birth_date", "phone", "email", "privacy_policy", "afya_research", "crm", "is_doctor"]
        if not all(field in data for field in required_fields):
            errors.append("Todos os campos são obrigatórios.")
            return {"is_valid": False, "errors": errors}

        if not PersonService.is_valid_cpf(data["cpf"]):
            errors.append("Formato do CPF está inválido.")
            return {"is_valid": False, "errors": errors}

        if not PersonService.is_valid_phone(data["phone"]):
            errors.append("O telefone está inválido.")
            return {"is_valid": False, "errors": errors}

        if not PersonService.is_valid_email(data["email"]):
            errors.append("Email está incorreto")
            return {"is_valid": False, "errors": errors}

        existing_user = context.session.query(PersonModel).filter_by(phone=data["phone"]).first()
        if existing_user:
            errors.append("Usuário já cadastrado")
            return {"is_valid": False, "errors": errors}

        new_user = PersonModel(
            name=data["name"],
            cpf=data["cpf"],
            birth_date=data["birth_date"],
            phone=data["phone"],
            email=data["email"],
            privacy_policy=data["privacy_policy"],
            afya_research=data["afya_research"],
            crm=data["crm"],
            is_doctor=data["is_doctor"]
        )

        context.session.add(new_user)
        context.session.commit()

        return {"is_valid": True, "id": new_user.id}

    @staticmethod
    def is_valid_cpf(cpf: str) -> bool:
        """Valida o CPF com base no formato e nos dígitos verificadores."""
        cpf = re.sub(r'\D', '', cpf)  # Remove caracteres não numéricos

        if len(cpf) != 11 or cpf in [str(i) * 11 for i in range(10)]:
            return False

        # Cálculo do primeiro dígito verificador
        soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
        digito1 = (soma * 10 % 11) % 10

        # Cálculo do segundo dígito verificador
        soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
        digito2 = (soma * 10 % 11) % 10

        return digito1 == int(cpf[9]) and digito2 == int(cpf[10])

    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        return bool(re.fullmatch(r'\d{11}', phone))

    @staticmethod
    def is_valid_email(email: str) -> bool:
        return bool(re.fullmatch(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', email))

    @staticmethod
    def get_all_users():  # 🔹 Nome atualizado para refletir PersonModel
        users = context.session.query(PersonModel).all()
        return [
            {
                "id": user.id,
                "name": user.name,
                "cpf": user.cpf,
                "birth_date": str(user.birth_date),
                "phone": user.phone,
                "email": user.email,
                "privacy_policy": user.privacy_policy,
                "afya_research": user.afya_research,
                "crm": user.crm,
                "is_doctor": user.is_doctor,
                "updated_date": user.updated_date.strftime("%Y-%m-%d %H:%M:%S") if user.updated_date else None
            }
            for user in users
        ]

    @staticmethod
    def get_users_by_date(date_str: str):
        from datetime import datetime, timedelta

        # Converter string para datetime
        target_date = datetime.strptime(date_str, "%Y-%m-%d")
        next_day = target_date + timedelta(days=1)

        users = context.session.query(PersonModel).filter(
            PersonModel.updated_date >= target_date,
            PersonModel.updated_date < next_day
        ).all()

        return [
            {
                "id": user.id,
                "name": user.name,
                "cpf": user.cpf,
                "birth_date": str(user.birth_date),
                "phone": user.phone,
                "email": user.email,
                "privacy_policy": user.privacy_policy,
                "afya_research": user.afya_research,
                "crm": user.crm,
                "is_doctor": user.is_doctor,
                "updated_date": user.updated_date.strftime("%Y-%m-%d %H:%M:%S") if user.updated_date else None
            }
            for user in users
        ]