from app.extensions import db
from app.models.person import PersonModel
from app.utils.validators import is_valid_cpf, is_valid_phone, is_valid_email
from datetime import datetime, timedelta

from app.utils.pagination import paginate

class PersonService:
    """Handles Person (user) creation, validation, and retrieval."""

    @staticmethod
    def create_person(data: dict) -> dict:
        errors = []

        required_fields = [
            "name", "cpf", "birth_date", "phone", "email",
            "privacy_policy", "afya_research", "crm", "is_doctor",
        ]
        if not all(field in data for field in required_fields):
            errors.append("Todos os campos são obrigatórios.")
            return {"is_valid": False, "errors": errors}

        if not is_valid_cpf(data["cpf"]):
            errors.append("Formato do CPF está inválido.")
            return {"is_valid": False, "errors": errors}

        if not is_valid_phone(data["phone"]):
            errors.append("O telefone está inválido.")
            return {"is_valid": False, "errors": errors}

        if not is_valid_email(data["email"]):
            errors.append("Email está incorreto")
            return {"is_valid": False, "errors": errors}

        existing_user = db.session.query(PersonModel).filter_by(phone=data["phone"]).first()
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
            is_doctor=data["is_doctor"],
        )

        db.session.add(new_user)
        db.session.commit()

        return {"is_valid": True, "id": new_user.id}

    @staticmethod
    def get_all_users(page=1, size=10) -> dict:
        query = db.session.query(PersonModel)
        paginated = paginate(query, PersonModel, page, size)

        paginated["items"] = [PersonService._serialize_user(u) for u in paginated["items"]]
        return paginated

    @staticmethod
    def get_users_by_date(date_str: str) -> list:
        target_date = datetime.strptime(date_str, "%Y-%m-%d")
        next_day = target_date + timedelta(days=1)

        users = db.session.query(PersonModel).filter(
            PersonModel.updated_date >= target_date,
            PersonModel.updated_date < next_day,
        ).all()

        return [PersonService._serialize_user(u) for u in users]

    @staticmethod
    def _serialize_user(user: PersonModel) -> dict:
        return {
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
            "updated_date": (
                user.updated_date.strftime("%Y-%m-%d %H:%M:%S")
                if user.updated_date
                else None
            ),
            "created_at": (
                user.created_at.strftime("%Y-%m-%d %H:%M:%S")
                if user.created_at
                else None
            ),
        }