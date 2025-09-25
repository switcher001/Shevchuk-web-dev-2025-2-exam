from flask import Blueprint, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app.repositories.adoption_repository import AdoptionRepository
from app.repositories.animal_repository import AnimalRepository

adoptions_bp = Blueprint('adoptions', __name__)


@adoptions_bp.route('/create', methods=['POST'])
@login_required
def create_adoption():
    if current_user.role.name != 'user':
        return jsonify({'success': False, 'message': 'Недостаточно прав'}), 403

    animal_id = request.form.get('animal_id')
    contact_info = request.form.get('contact_info')

    if not animal_id or not contact_info:
        return jsonify({'success': False, 'message': 'Необходимо заполнить все поля'}), 400

    adoption, error = AdoptionRepository.create_adoption(
        animal_id=int(animal_id),
        user_id=current_user.id,
        contact_info=contact_info
    )

    if error:
        return jsonify({'success': False, 'message': error}), 400

    return jsonify({'success': True, 'message': 'Заявка на усыновление успешно подана'})


@adoptions_bp.route('/<int:adoption_id>/update_status', methods=['POST'])
@login_required
def update_adoption_status(adoption_id):
    if current_user.role.name not in ['admin', 'moderator']:
        return jsonify({'success': False, 'message': 'Недостаточно прав'}), 403

    status = request.form.get('status')
    if status not in ['accepted', 'rejected', 'rejected_adopted']:
        return jsonify({'success': False, 'message': 'Неверный статус'}), 400

    adoption, error = AdoptionRepository.update_adoption_status(adoption_id, status)

    if error:
        return jsonify({'success': False, 'message': error}), 400

    status_messages = {
        'accepted': 'Заявка принята. Животное теперь отмечено как усыновлённое.',
        'rejected': 'Заявка отклонена.',
        'rejected_adopted': 'Заявка отклонена (животное уже усыновлено другим пользователем).'
    }

    return jsonify({'success': True, 'message': status_messages[status]})