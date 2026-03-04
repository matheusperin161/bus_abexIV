"""Rotas de saldo, recarga, uso de transporte e transações."""
from flask import Blueprint, jsonify, request, session
from datetime import datetime
from src.extensions import db
from src.models.user import User
from src.models.transaction import Transaction
from src.models.bus import BusRoute
from src.models.notification import Notification
from src.utils.decorators import login_required

balance_bp = Blueprint('balance', __name__)


def _create_notification(user_id, title, message):
    notification = Notification(user_id=user_id, title=title, message=message)
    db.session.add(notification)
    db.session.commit()


@balance_bp.route('/balance', methods=['GET'])
@login_required
def get_balance():
    user = db.session.get(User, session['user_id'])
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    return jsonify({'balance': user.card_balance})


@balance_bp.route('/recharge', methods=['POST'])
@login_required
def recharge_card():
    data = request.json
    amount = float(data.get('amount', 0))
    payment_method = data.get('payment_method', 'cartao')

    if amount <= 0:
        return jsonify({'error': 'Valor deve ser maior que zero'}), 400

    valid_methods = ['cartao', 'pix', 'boleto']
    if payment_method not in valid_methods:
        return jsonify({'error': 'Método de pagamento inválido'}), 400

    user = db.session.get(User, session['user_id'])
    if not user:
        return jsonify({'error': 'Usuário não encontrado'}), 404

    payment_info = {}

    if payment_method == 'cartao':
        payment_info = {
            'method': 'Cartão de Crédito',
            'status': 'Aprovado',
            'transaction_id': f'CARD_{user.id}_{int(datetime.now().timestamp())}'
        }
    elif payment_method == 'pix':
        payment_info = {
            'method': 'PIX',
            'status': 'Aprovado',
            'transaction_id': f'PIX_{user.id}_{int(datetime.now().timestamp())}',
            'qr_code': 'data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=='
        }
    elif payment_method == 'boleto':
        payment_info = {
            'method': 'Boleto Bancário',
            'status': 'Aprovado',
            'transaction_id': f'BOL_{user.id}_{int(datetime.now().timestamp())}',
            'barcode': '23793.39001 60000.000001 00000.000000 1 84770000010000'
        }

    user.card_balance += amount

    transaction = Transaction(
        user_id=user.id,
        amount=amount,
        transaction_type='recharge',
        description=f'Recarga via {payment_info["method"]} - R$ {amount:.2f}'
    )

    db.session.add(transaction)
    db.session.commit()

    _create_notification(
        user.id,
        'Recarga Realizada',
        f'Sua recarga de R$ {amount:.2f} foi realizada com sucesso via {payment_info["method"]}. Seu novo saldo é de R$ {user.card_balance:.2f}.'
    )

    return jsonify({
        'message': 'Recarga realizada com sucesso',
        'new_balance': user.card_balance,
        'transaction': transaction.to_dict(),
        'payment_info': payment_info
    }), 200


@balance_bp.route('/transactions', methods=['GET'])
@login_required
def get_transactions():
    transactions = Transaction.query.filter_by(user_id=session['user_id']).order_by(Transaction.created_at.desc()).all()
    return jsonify([t.to_dict() for t in transactions])


@balance_bp.route('/routes', methods=['GET'])
def get_bus_routes():
    routes = BusRoute.query.filter_by(active=True).all()
    return jsonify([route.to_dict() for route in routes])


@balance_bp.route('/use-transport', methods=['POST'])
@login_required
def use_transport():
    data = request.json
    route_id = data.get('route_id')

    user = db.session.get(User, session['user_id'])
    route = db.session.get(BusRoute, route_id)

    if not user or not route:
        return jsonify({'error': 'Usuário ou rota não encontrada'}), 404

    if user.card_balance < route.fare:
        return jsonify({'error': 'Saldo insuficiente'}), 400

    user.card_balance -= route.fare

    transaction = Transaction(
        user_id=user.id,
        amount=-route.fare,
        transaction_type='usage',
        description=f'Uso do transporte - Linha {route.route_number}'
    )

    db.session.add(transaction)
    db.session.commit()

    if user.card_balance < 5.0:
        _create_notification(
            user.id,
            'Saldo Baixo',
            f'Seu saldo atual é de R$ {user.card_balance:.2f}. Recarregue para evitar interrupções no serviço.'
        )

    return jsonify({
        'message': 'Transporte utilizado com sucesso',
        'new_balance': user.card_balance,
        'transaction': transaction.to_dict()
    }), 200
