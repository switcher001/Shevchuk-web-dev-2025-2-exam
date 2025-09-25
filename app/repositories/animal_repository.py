from sqlalchemy import desc, and_, or_
from app.models import db, Animal, AnimalImage, Adoption
from app.utils.file_utils import save_animal_image, delete_animal_images
import os


class AnimalRepository:

    @staticmethod
    def get_all_animals(page=1, per_page=10):
        return Animal.query.order_by(
            desc(Animal.status == 'available'),
            desc(Animal.created_at)
        ).paginate(page=page, per_page=per_page, error_out=False)

    @staticmethod
    def get_animal_by_id(animal_id):
        return Animal.query.get(animal_id)

    @staticmethod
    def create_animal(name, description, age_months, breed, gender, status='available', images=None):
        animal = Animal(
            name=name,
            description=description,
            age_months=age_months,
            breed=breed,
            gender=gender,
            status=status
        )

        db.session.add(animal)
        db.session.flush()

        if images:
            for image in images:
                if image.filename:
                    filename = save_animal_image(image, animal.id)
                    animal_image = AnimalImage(
                        filename=filename,
                        mime_type=image.mimetype,
                        animal_id=animal.id
                    )
                    db.session.add(animal_image)

        db.session.commit()
        return animal

    @staticmethod
    def update_animal(animal_id, **kwargs):
        animal = Animal.query.get(animal_id)
        if not animal:
            return None

        for key, value in kwargs.items():
            if hasattr(animal, key):
                setattr(animal, key, value)

        db.session.commit()
        return animal

    @staticmethod
    def delete_animal(animal_id):
        animal = Animal.query.get(animal_id)
        if not animal:
            return False

        delete_animal_images(animal_id)

        db.session.delete(animal)
        db.session.commit()
        return True

    @staticmethod
    def get_animal_images(animal_id):
        return AnimalImage.query.filter_by(animal_id=animal_id).all()

    @staticmethod
    def get_animals_by_status(status):
        return Animal.query.filter_by(status=status).order_by(Animal.created_at.desc()).all()

    @staticmethod
    def search_animals(search_term, page=1, per_page=10):
        query = Animal.query.filter(
            or_(
                Animal.name.ilike(f'%{search_term}%'),
                Animal.breed.ilike(f'%{search_term}%'),
                Animal.description.ilike(f'%{search_term}%')
            )
        )
        return query.order_by(desc(Animal.created_at)).paginate(page=page, per_page=per_page, error_out=False)