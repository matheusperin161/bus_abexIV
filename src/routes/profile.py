"""Rotas de perfil do usuário."""
from flask import Blueprint, jsonify, request, session
from werkzeug.security import generate_password_hash
from src.extensions import db
from src.models.user import User
from src.utils.decorators import login_required

profile_bp = Blueprint('profile', __name__)


@profile_bp.route('/profile', methods=['GET'])
@login_required
def get_profile():
    user = db.session.get(User, session['user_id'])
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    return jsonify(user.to_dict())


@profile_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    user = db.session.get(User, session['user_id'])
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    data = request.json

    if not data.get('username') or not data.get('email'):
        return jsonify({'error': 'Nome de usuário e e-mail são obrigatórios'}), 400

    existing_user = User.query.filter_by(username=data['username']).first()
    if existing_user and existing_user.id != user.id:
        return jsonify({'error': 'Nome de usuário já existe'}), 400

    existing_email = User.query.filter_by(email=data['email']).first()
    if existing_email and existing_email.id != user.id:
        return jsonify({'error': 'E-mail já cadastrado'}), 400

    user.username = data['username']
    user.email = data['email']

    if data.get('password'):
        user.password = generate_password_hash(data['password'])

    try:
        db.session.commit()
        return jsonify({
            'message': 'Perfil atualizado com sucesso',
            'username': user.username,
            'email': user.email
        }), 200
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Erro ao atualizar perfil'}), 500
