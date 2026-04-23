from flask import Blueprint, jsonify, request
from app.providers.fakerProvider import fake
import traceback
from datetime import datetime

from app.extensions import db
from app.errors.models import ErrorResponseModel
from app.models import PersonModel, SurveyModel, survey_faculty_interests, survey_choices

seed_bp = Blueprint("seed", __name__)

@seed_bp.route("/seed", methods=["POST"])
def seed_bulk():
    try:
        data = request.get_json() or {}
        count = data.get("count", 1)
        
        if not isinstance(count, int) or count <= 0:
            return jsonify(ErrorResponseModel(Errors=["O campo 'count' deve ser um inteiro positivo"]).model_dump()), 400

        chunk_size = 500
        total_created = 0

        for i in range(0, count, chunk_size):
            current_chunk_size = min(chunk_size, count - i)
            
            # Batch of persons
            persons = []
            for _ in range(current_chunk_size):
                p_data = fake.generatePerson()
                person = PersonModel(
                    name=p_data["name"],
                    cpf=p_data["cpf"],
                    birth_date=p_data["birth_date"],
                    phone=p_data["phone"],
                    email=p_data["email"],
                    privacy_policy=p_data["privacy_policy"],
                    afya_research=p_data["afya_research"],
                    crm=p_data["crm"],
                    is_doctor=p_data["is_doctor"]
                )
                persons.append(person)
            
            db.session.add_all(persons)
            db.session.flush() # Populate IDs

            # Batch of surveys and their association data
            surveys = []
            faculty_interests_data = []
            choices_data = []

            for person in persons:
                s_data = fake.generateSurvey(person.id)
                survey = SurveyModel(
                    user_id=person.id,
                    moment_id=s_data["moment_id"],
                    knows_afya=s_data["knows_afya"],
                    uses_afya_products=s_data["uses_afya_products"],
                    stars=s_data["stars"]
                )
                surveys.append(survey)
                
                # Store relationship data to be inserted after surveys get IDs
                # We can't use survey.id yet because they aren't flushed
                # So we'll store (index, ids) and populate after flush
                faculty_interests_data.append(s_data["faculty_interest_ids"])
                choices_data.append(s_data["choice_ids"])

            db.session.add_all(surveys)
            db.session.flush() # Populate Survey IDs

            # Batch insert association tables using raw inserts for speed
            fi_batch = []
            c_batch = []
            
            for idx, survey in enumerate(surveys):
                for fi_id in faculty_interests_data[idx]:
                    fi_batch.append({"survey_id": survey.id, "faculty_interest_id": fi_id})
                for choice_id in choices_data[idx]:
                    c_batch.append({"survey_id": survey.id, "choice_id": choice_id})

            if fi_batch:
                db.session.execute(survey_faculty_interests.insert(), fi_batch)
            if c_batch:
                db.session.execute(survey_choices.insert(), c_batch)

            total_created += current_chunk_size
            db.session.commit()
            print(f"Seeded {total_created}/{count} records...")

        return jsonify({
            "message": f"Successfully seeded {total_created} users and surveys.",
            "count": total_created
        }), 201

    except Exception as e:
        db.session.rollback()
        print(f"Seed Error: {str(e)} | {traceback.format_exc()}")
        return jsonify(ErrorResponseModel(Errors=[f"Erro interno no seed: {str(e)}"]).model_dump()), 500

    finally:
        db.session.remove()