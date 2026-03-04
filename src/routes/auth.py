"""Rotas de autenticação: registro, login, logout, recuperação de senha."""
import re
import secrets
from flask import Blueprint, jsonify, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from src.extensions import db
from src.models.user import User

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    if not data:
        return jsonify({'error': 'Dados inválidos'}), 400

    if not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Nome de usuário, email e senha são obrigatórios'}), 400

    email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(email_regex, data['email']):
        return jsonify({'error': 'Formato de email inválido'}), 400

    if len(data['password']) < 6:
        return jsonify({'error': 'A senha deve ter pelo menos 6 caracteres'}), 400

    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Usuário já existe'}), 400

    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email já cadastrado'}), 400

    hashed_password = generate_password_hash(data['password'])
    user = User(
        username=data['username'],
        email=data['email'],
        password=hashed_password,
        card_balance=0.0
    )

    db.session.add(user)
    db.session.commit()

    return jsonify({
        'message': 'Usuário criado com sucesso',
        'user': user.to_dict()
    }), 201


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data['username']).first()

    if user and check_password_hash(user.password, data['password']):
        session['user_id'] = user.id
        return jsonify({
            'message': 'Login realizado com sucesso',
            'user': user.to_dict()
        }), 200

    return jsonify({'error': 'Credenciais inválidas'}), 401


@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'message': 'Logout realizado com sucesso'}), 200


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    data = request.json
    email = data.get('email')

    if not email:
        return jsonify({'error': 'Email é obrigatório'}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({'message': 'Se o email estiver cadastrado, você receberá instruções para redefinir sua senha'}), 200

    reset_token = secrets.token_urlsafe(32)
    # Em produção: salvar token no banco com expiração e enviar por email

    return jsonify({
        'message': 'Se o email estiver cadastrado, você receberá instruções para redefinir sua senha'
    }), 200


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    data = request.json
    user_id = data.get('user_id')
    new_password = data.get('new_password')
    confirm_password = data.get('confirm_password')

    if not user_id or not new_password or not confirm_password:
        return jsonify({'error': 'Todos os campos são obrigatórios'}), 400

    if new_password != confirm_password:
        return jsonify({'error': 'As senhas não coincidem'}), 400

    if len(new_password) < 6:
        return jsonify({'error': 'A senha deve ter pelo menos 6 caracteres'}), 400

    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    user.password = generate_password_hash(new_password)

    try:
        db.session.commit()
        return jsonify({'message': 'Senha redefinida com sucesso'}), 200
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Erro ao redefinir senha'}), 500
