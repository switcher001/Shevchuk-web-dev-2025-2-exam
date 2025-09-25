from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.repositories.animal_repository import AnimalRepository
from app.repositories.adoption_repository import AdoptionRepository
from app.utils.security import sanitize_html
import bleach

animals_bp = Blueprint('animals', __name__)


@animals_bp.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')

    if search:
        animals_pagination = AnimalRepository.search_animals(search, page=page)
    else:
        animals_pagination = AnimalRepository.get_all_animals(page=page)

    for animal in animals_pagination.items:
        animal.adoption_count = AdoptionRepository.get_pending_adoptions_count(animal.id)

    return render_template('animals/index.html',
                           animals_pagination=animals_pagination,
                           search=search)


@animals_bp.route('/<int:animal_id>')
def animal_detail(animal_id):
    animal = AnimalRepository.get_animal_by_id(animal_id)
    if not animal:
        flash('Животное не найдено', 'danger')
        return redirect(url_for('animals.index'))

    images = AnimalRepository.get_animal_images(animal_id)

    adoptions = None
    user_adoption = None

    if current_user.is_authenticated:
        if current_user.role.name in ['admin', 'moderator']:
            adoptions = AdoptionRepository.get_adoptions_by_animal(animal_id)
        else:
            user_adoption = AdoptionRepository.get_user_adoption_for_animal(animal_id, current_user.id)

    animal.safe_description = sanitize_html(animal.description)

    return render_template('animals/animal_detail.html',
                           animal=animal,
                           images=images,
                           adoptions=adoptions,
                           user_adoption=user_adoption)


@animals_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_animal():
    if current_user.role.name not in ['admin']:
        flash('У вас недостаточно прав для выполнения данного действия', 'danger')
        return redirect(url_for('animals.index'))

    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            description = request.form.get('description', '').strip()
            age_months = request.form.get('age_months', '').strip()
            breed = request.form.get('breed', '').strip()
            gender = request.form.get('gender', '').strip()
            status = request.form.get('status', 'available')

            errors = []
            if not name:
                errors.append('Имя обязательно для заполнения')
            if not description:
                errors.append('Описание обязательно для заполнения')
            if not age_months:
                errors.append('Возраст обязателен для заполнения')
            elif not age_months.isdigit() or not (1 <= int(age_months) <= 240):
                errors.append('Возраст должен быть числом от 1 до 240 месяцев')
            if not breed:
                errors.append('Порода обязательна для заполнения')
            if not gender:
                errors.append('Пол обязателен для выбора')

            if errors:
                for error in errors:
                    flash(error, 'danger')
                return render_template('animals/create.html')

            age_months = int(age_months)
            images = request.files.getlist('images')

            from app.utils.security import sanitize_html
            description = sanitize_html(description)

            animal = AnimalRepository.create_animal(
                name=name,
                description=description,
                age_months=age_months,
                breed=breed,
                gender=gender,
                status=status,
                images=images
            )

            flash('Животное успешно добавлено', 'success')
            return redirect(url_for('animals.animal_detail', animal_id=animal.id))

        except Exception as e:
            print(f"Ошибка: {e}")
            flash('При сохранении данных возникла ошибка. Проверьте корректность введенных данных.', 'danger')

    return render_template('animals/create.html')


@animals_bp.route('/<int:animal_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_animal(animal_id):
    if current_user.role.name not in ['admin', 'moderator']:
        flash('У вас недостаточно прав для выполнения данного действия', 'danger')
        return redirect(url_for('animals.index'))

    animal = AnimalRepository.get_animal_by_id(animal_id)
    if not animal:
        flash('Животное не найдено', 'danger')
        return redirect(url_for('animals.index'))

    if request.method == 'POST':
        try:
            name = request.form.get('name')
            description = sanitize_html(request.form.get('description'))
            age_months = int(request.form.get('age_months'))
            breed = request.form.get('breed')
            gender = request.form.get('gender')
            status = animal.status

            animal = AnimalRepository.update_animal(
                animal_id,
                name=name,
                description=description,
                age_months=age_months,
                breed=breed,
                gender=gender,
                status=status
            )

            flash('Данные животного успешно обновлены', 'success')
            return redirect(url_for('animals.animal_detail', animal_id=animal.id))

        except Exception as e:
            flash('При сохранении данных возникла ошибка. Проверьте корректность введенных данных.', 'danger')

    return render_template('animals/edit.html', animal=animal)


@animals_bp.route('/<int:animal_id>/delete', methods=['POST'])
@login_required
def delete_animal(animal_id):
    if current_user.role.name not in ['admin']:
        return jsonify({'success': False, 'message': 'Недостаточно прав'}), 403

    success = AnimalRepository.delete_animal(animal_id)
    if success:
        flash('Животное успешно удалено', 'success')
        return jsonify({'success': True})
    else:
        return jsonify({'success': False, 'message': 'Животное не найдено'}), 404