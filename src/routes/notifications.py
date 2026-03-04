"""Rotas de notificações."""
from flask import Blueprint, jsonify, session
from src.models.notification import Notification
from src.utils.decorators import login_required

notifications_bp = Blueprint('notifications', __name__)


@notifications_bp.route('/notifications', methods=['GET'])
@login_required
def get_notifications():
    notifications = Notification.query.filter_by(
        user_id=session['user_id']
    ).order_by(Notification.created_at.desc()).all()
    return jsonify([n.to_dict() for n in notifications])
