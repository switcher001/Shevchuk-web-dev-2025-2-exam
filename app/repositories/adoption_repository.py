from app.models import db, Adoption, Animal, User
from sqlalchemy import desc, and_
from datetime import date


class AdoptionRepository:

    @staticmethod
    def create_adoption(animal_id, user_id, contact_info):
        existing_adoption = Adoption.query.filter_by(
            animal_id=animal_id,
            user_id=user_id
        ).first()

        if existing_adoption:
            return None, "Adoption request already exists"

        adoption = Adoption(
            animal_id=animal_id,
            user_id=user_id,
            contact_info=contact_info,
            application_date=date.today(),
            status='pending'
        )

        try:
            db.session.add(adoption)

            animal = Animal.query.get(animal_id)
            if animal and animal.status == 'available':
                animal.status = 'adoption'

            db.session.commit()
            return adoption, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def get_adoption_by_id(adoption_id):
        return Adoption.query.get(adoption_id)

    @staticmethod
    def get_adoptions_by_animal(animal_id):
        return Adoption.query.filter_by(animal_id=animal_id).order_by(desc(Adoption.created_at)).all()

    @staticmethod
    def get_adoptions_by_user(user_id):
        return Adoption.query.filter_by(user_id=user_id).order_by(desc(Adoption.created_at)).all()

    @staticmethod
    def get_user_adoption_for_animal(animal_id, user_id):
        return Adoption.query.filter_by(animal_id=animal_id, user_id=user_id).first()

    @staticmethod
    def update_adoption_status(adoption_id, status):
        adoption = Adoption.query.get(adoption_id)
        if not adoption:
            return None, "Adoption not found"

        try:
            old_status = adoption.status
            adoption.status = status

            animal = Animal.query.get(adoption.animal_id)
            if not animal:
                return None, "Animal not found"

            if status == 'accepted':
                animal.status = 'adopted'

                pending_adoptions = Adoption.query.filter(
                    and_(
                        Adoption.animal_id == adoption.animal_id,
                        Adoption.status == 'pending',
                        Adoption.id != adoption_id
                    )
                ).all()

                for pending in pending_adoptions:
                    pending.status = 'rejected_adopted'

            elif status == 'rejected':
                pending_count = Adoption.query.filter(
                    and_(
                        Adoption.animal_id == adoption.animal_id,
                        Adoption.status == 'pending'
                    )
                ).count()

                if pending_count == 0 and animal.status == 'adoption':
                    animal.status = 'available'

            elif status == 'rejected_adopted':
                pass

            db.session.commit()
            return adoption, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def get_pending_adoptions_count(animal_id):
        return Adoption.query.filter_by(animal_id=animal_id, status='pending').count()

    @staticmethod
    def get_all_adoptions(page=1, per_page=20):
        return Adoption.query.order_by(desc(Adoption.created_at)).paginate(
            page=page, per_page=per_page, error_out=False
        )

    @staticmethod
    def cancel_adoption(adoption_id):
        adoption = Adoption.query.get(adoption_id)
        if not adoption:
            return None, "Adoption not found"

        try:
            adoption.status = 'cancelled'

            animal = Animal.query.get(adoption.animal_id)
            if animal:
                pending_count = Adoption.query.filter(
                    and_(
                        Adoption.animal_id == adoption.animal_id,
                        Adoption.status == 'pending'
                    )
                ).count()

                if pending_count == 0 and animal.status == 'adoption':
                    animal.status = 'available'

            db.session.commit()
            return adoption, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)