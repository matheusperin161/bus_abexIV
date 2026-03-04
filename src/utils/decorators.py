from functools import wraps
from flask import session, jsonify
from src.extensions import db


def login_required(f):
    """Decorator que exige autenticação do usuário."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Usuário não autenticado'}), 401
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """Decorator que exige privilégios de administrador."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        from src.models.user import User
        if 'user_id' not in session:
            return jsonify({'error': 'Usuário não autenticado'}), 401
        user = db.session.get(User, session['user_id'])
        if not user or user.role != 'admin':
            return jsonify({'error': 'Acesso negado: Requer privilégios de administrador'}), 403
        return f(*args, **kwargs)
    return decorated_function
