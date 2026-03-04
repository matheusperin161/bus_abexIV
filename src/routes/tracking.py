"""Rotas de rastreamento em tempo real de ônibus."""
from flask import Blueprint, request, jsonify
from flask_socketio import emit
from datetime import datetime
from src.extensions import db, socketio
from src.models.bus import BusLocation
from src.models.tracking import Route, StopPoint
from src.config import GOOGLE_API_KEY, ROUTE_ORIGIN_LAT, ROUTE_ORIGIN_LON, ROUTE_DEST_LAT, ROUTE_DEST_LON
from src.utils.geo import calculate_speed, find_next_stops_with_eta
import requests as http_requests

tracking_bp = Blueprint("tracking", __name__)


@tracking_bp.route("/update_location", methods=["POST"])
def update_location():
    data = request.get_json()
    if not data or 'bus_id' not in data or 'latitude' not in data or 'longitude' not in data:
        return jsonify({"error": "Invalid data"}), 400

    bus_location = BusLocation.query.filter_by(bus_id=data['bus_id']).first()

    speed_kmh = 0.0
    if bus_location:
        prev_lat = bus_location.latitude
        prev_lon = bus_location.longitude
        prev_time = bus_location.timestamp

        time_diff = (datetime.utcnow() - prev_time).total_seconds()

        if time_diff > 0:
            speed_kmh = calculate_speed(prev_lat, prev_lon, data['latitude'], data['longitude'], time_diff)

        bus_location.latitude = data['latitude']
        bus_location.longitude = data['longitude']
        bus_location.speed = speed_kmh
    else:
        route = Route.query.filter_by(route_name=f"Linha_{data['bus_id']}").first()
        if not route:
            return jsonify({"error": f"Route for bus_id {data['bus_id']} not found"}), 404

        bus_location = BusLocation(
            bus_id=data['bus_id'],
            route_id=route.id,
            bus_number=data.get('bus_number', 'N/A'),
            latitude=data['latitude'],
            longitude=data['longitude'],
            speed=speed_kmh
        )
        db.session.add(bus_location)

    db.session.commit()

    route = Route.query.filter_by(route_name=f"Linha_{data['bus_id']}").first()
    if route:
        stops_with_eta = find_next_stops_with_eta(
            data['latitude'],
            data['longitude'],
            speed_kmh if speed_kmh > 0 else 30.0,
            route
        )

        location_data = bus_location.to_dict()

        if stops_with_eta:
            next_stop_info = stops_with_eta[0]
            location_data['next_stop'] = next_stop_info['stop'].to_dict(eta_minutes=next_stop_info['eta_minutes'])
            location_data['distance_to_stop'] = next_stop_info['distance_meters']

            location_data['all_stops_eta'] = [
                {
                    **s['stop'].to_dict(eta_minutes=s['eta_minutes']),
                    'distance_meters': s['distance_meters']
                }
                for s in stops_with_eta
            ]

        socketio.emit('location_update', location_data, namespace='/tracking')

    return jsonify({"success": True, "data": bus_location.to_dict()}), 200


@tracking_bp.route("/route/<int:bus_id>", methods=["GET"])
def get_route(bus_id):
    route_name = f"Linha_{bus_id}"
    route_data = Route.query.filter_by(route_name=route_name).first()

    if not route_data:
        route_data = Route(
            route_name=route_name,
            origin_lat=ROUTE_ORIGIN_LAT,
            origin_lon=ROUTE_ORIGIN_LON,
            destination_lat=ROUTE_DEST_LAT,
            destination_lon=ROUTE_DEST_LON
        )
        db.session.add(route_data)
        db.session.commit()

        stop_points_data = [
            {'name': 'Ponto de partida', 'latitude': -27.10597, 'longitude': -52.61336, 'order': 1},
            {'name': 'P283 - Praça Central', 'latitude': -27.103, 'longitude': -52.618, 'order': 2},
            {'name': 'P856 - Rua Principal', 'latitude': -27.101, 'longitude': -52.621, 'order': 3},
            {'name': 'P855 - Ponto de Embarque', 'latitude': -27.098, 'longitude': -52.624, 'order': 4},
            {'name': 'P848 - Estádio Municipal', 'latitude': -27.095, 'longitude': -52.627, 'order': 5},
            {'name': 'P282 - Bairro Novo', 'latitude': -27.092, 'longitude': -52.63, 'order': 6},
            {'name': 'Nova Parada Solicitada', 'latitude': -27.079233206847512, 'longitude': -52.62424415706215, 'order': 7},
            {'name': 'P281 - Última Parada', 'latitude': -27.085, 'longitude': -52.633, 'order': 8},
            {'name': 'Ponto final', 'latitude': -27.07171, 'longitude': -52.63635, 'order': 9}
        ]

        for sp_data in stop_points_data:
            stop_point = StopPoint(route_id=route_data.id, **sp_data)
            db.session.add(stop_point)
        db.session.commit()

    if route_data and route_data.polyline:
        stop_points = [sp.to_dict() for sp in sorted(route_data.stop_points, key=lambda sp: sp.order)]
        return jsonify({"polyline": route_data.polyline, "stop_points": stop_points, "cached": True}), 200

    try:
        origin = f"{route_data.origin_lat},{route_data.origin_lon}"
        destination = f"{route_data.destination_lat},{route_data.destination_lon}"

        url = "https://maps.googleapis.com/maps/api/directions/json"
        params = {
            "origin": origin,
            "destination": destination,
            "mode": "driving",
            "key": GOOGLE_API_KEY
        }

        response = http_requests.get(url, params=params)
        data = response.json()

        if data['status'] == 'OK' and data['routes']:
            polyline = data['routes'][0]['overview_polyline']['points']
            route_data.polyline = polyline
            db.session.commit()

            stop_points = [sp.to_dict() for sp in sorted(route_data.stop_points, key=lambda sp: sp.order)]
            return jsonify({"polyline": polyline, "stop_points": stop_points, "cached": False}), 200
        else:
            return jsonify({"error": "Erro ao buscar rota na Google API", "details": data.get('error_message', data.get('status'))}), 500

    except Exception as e:
        return jsonify({"error": f"Erro interno ao processar rota: {str(e)}"}), 500


# ── Socket.IO handlers ─────────────────────────────────────

def register_socketio_handlers(socket_instance):
    """Registra os handlers do Socket.IO."""
    @socket_instance.on('connect', namespace='/tracking')
    def handle_connect():
        print('Client connected')

    @socket_instance.on('disconnect', namespace='/tracking')
    def handle_disconnect():
        print('Client disconnected')
