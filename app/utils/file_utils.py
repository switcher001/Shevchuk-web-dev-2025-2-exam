import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app


def allowed_file(filename):
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_animal_image(file, animal_id):
    if file and allowed_file(file.filename):
        upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(animal_id))
        os.makedirs(upload_dir, exist_ok=True)

        file_ext = file.filename.rsplit('.', 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{file_ext}"
        filepath = os.path.join(upload_dir, filename)

        file.save(filepath)
        return filename
    return None


def delete_animal_images(animal_id):
    try:
        upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(animal_id))
        if os.path.exists(upload_dir):
            for filename in os.listdir(upload_dir):
                filepath = os.path.join(upload_dir, filename)
                if os.path.isfile(filepath):
                    os.remove(filepath)
            os.rmdir(upload_dir)
        return True
    except Exception as e:
        print(f"Error deleting animal images: {e}")
        return False


def get_animal_image_path(animal_id, filename):
    return os.path.join(current_app.config['UPLOAD_FOLDER'], str(animal_id), filename)