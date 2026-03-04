"""Rotas de avaliações."""
from flask import Blueprint, jsonify, request, session
from datetime import datetime
from sqlalchemy import func
from src.extensions import db
from src.models.rating import Rating
from src.utils.decorators import login_required

ratings_bp = Blueprint('ratings', __name__)


@ratings_bp.route('/submit-rating', methods=['POST'])
@login_required
def submit_rating():
    data = request.json

    overall_rating = data.get('overall_rating')
    if not overall_rating or overall_rating < 1 or overall_rating > 5:
        return jsonify({'error': 'Avaliação geral é obrigatória e deve estar entre 1 e 5'}), 400

    punctuality_rating = data.get('punctuality_rating', 0)
    cleanliness_rating = data.get('cleanliness_rating', 0)
    comfort_rating = data.get('comfort_rating', 0)
    service_rating = data.get('service_rating', 0)

    for r in [punctuality_rating, cleanliness_rating, comfort_rating, service_rating]:
        if r < 0 or r > 5:
            return jsonify({'error': 'Todas as avaliações devem estar entre 0 e 5'}), 400

    trip_date = None
    trip_time = None

    if data.get('trip_date'):
        try:
            trip_date = datetime.strptime(data['trip_date'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'error': 'Formato de data inválido. Use YYYY-MM-DD'}), 400

    if data.get('trip_time'):
        try:
            trip_time = datetime.strptime(data['trip_time'], '%H:%M').time()
        except ValueError:
            return jsonify({'error': 'Formato de hora inválido. Use HH:MM'}), 400

    rating = Rating(
        user_id=session['user_id'],
        overall_rating=overall_rating,
        punctuality_rating=punctuality_rating,
        cleanliness_rating=cleanliness_rating,
        comfort_rating=comfort_rating,
        service_rating=service_rating,
        comments=data.get('comments', ''),
        bus_line=data.get('bus_line', ''),
        trip_date=trip_date,
        trip_time=trip_time
    )

    try:
        db.session.add(rating)
        db.session.commit()
        return jsonify({
            'message': 'Avaliação enviada com sucesso',
            'rating': rating.to_dict()
        }), 201
    except Exception:
        db.session.rollback()
        return jsonify({'error': 'Erro ao salvar avaliação'}), 500


@ratings_bp.route('/ratings', methods=['GET'])
@login_required
def get_user_ratings():
    ratings = Rating.query.filter_by(
        user_id=session['user_id']
    ).order_by(Rating.created_at.desc()).all()
    return jsonify([r.to_dict() for r in ratings])


@ratings_bp.route('/ratings/stats', methods=['GET'])
def get_ratings_stats():
    """Estatísticas gerais das avaliações."""
    total_ratings = Rating.query.count()
    if total_ratings == 0:
        return jsonify({
            'total_ratings': 0,
            'average_overall': 0,
            'average_punctuality': 0,
            'average_cleanliness': 0,
            'average_comfort': 0,
            'average_service': 0
        })

    averages = db.session.query(
        func.avg(Rating.overall_rating).label('avg_overall'),
        func.avg(Rating.punctuality_rating).label('avg_punctuality'),
        func.avg(Rating.cleanliness_rating).label('avg_cleanliness'),
        func.avg(Rating.comfort_rating).label('avg_comfort'),
        func.avg(Rating.service_rating).label('avg_service')
    ).first()

    return jsonify({
        'total_ratings': total_ratings,
        'average_overall': round(averages.avg_overall, 2) if averages.avg_overall else 0,
        'average_punctuality': round(averages.avg_punctuality, 2) if averages.avg_punctuality else 0,
        'average_cleanliness': round(averages.avg_cleanliness, 2) if averages.avg_cleanliness else 0,
        'average_comfort': round(averages.avg_comfort, 2) if averages.avg_comfort else 0,
        'average_service': round(averages.avg_service, 2) if averages.avg_service else 0
    })
