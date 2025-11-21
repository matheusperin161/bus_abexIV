from flask import Blueprint, request, jsonify
from src.models.user import db
from src.models.bus_location import BusLocation, Route, StopPoint
from src.config import GOOGLE_API_KEY, ROUTE_ORIGIN_LAT, ROUTE_ORIGIN_LON, ROUTE_DEST_LAT, ROUTE_DEST_LON
import requests
from main import socketio
from math import radians, sin, cos, sqrt, atan2

def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0  # Raio da Terra em quilômetros

    lat1_rad = radians(lat1)
    lon1_rad = radians(lon1)
    lat2_rad = radians(lat2)
    lon2_rad = radians(lon2)

    dlon = lon2_rad - lon1_rad
    dlat = lat2_rad - lat1_rad

    a = sin(dlat / 2)**2 + cos(lat1_rad) * cos(lat2_rad) * sin(dlon / 2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    distance = R * c
    return distance * 1000 # Retorna a distância em metros

tracking_bp = Blueprint("tracking", __name__)

@tracking_bp.route("/update_location", methods=["POST"])
def update_location():
    data = request.get_json()
    if not data or 'bus_id' not in data or 'latitude' not in data or 'longitude' not in data:
        return jsonify({"error": "Invalid data"}), 400

    bus_location = BusLocation.query.filter_by(bus_id=data['bus_id']).first()
    if not bus_location:
        bus_location = BusLocation(
            bus_id=data['bus_id'],
            latitude=data['latitude'],
            longitude=data['longitude']
        )
        db.session.add(bus_location)
    else:
        bus_location.latitude = data['latitude']
        bus_location.longitude = data['longitude']

    db.session.commit()

    # Encontrar a próxima parada e calcular a distância
    route = Route.query.filter_by(route_name=f"Linha_{data['bus_id']}").first()
    if route:
        stop_points = sorted(route.stop_points, key=lambda sp: sp.order)
        next_stop = None
        min_distance = float('inf')

        for stop in stop_points:
            distance = haversine(data['latitude'], data['longitude'], stop.latitude, stop.longitude)
            if distance < min_distance:
                min_distance = distance
                next_stop = stop
        
        if next_stop:
            location_data = bus_location.to_dict()
            location_data['next_stop'] = next_stop.to_dict()
            location_data['distance_to_stop'] = min_distance
            socketio.emit('location_update', location_data, namespace='/tracking')

    return jsonify({"success": True, "data": bus_location.to_dict()}), 200

@tracking_bp.route("/route/<int:bus_id>", methods=["GET"])
def get_route(bus_id):
    route_name = f"Linha_{bus_id}"
    route_data = Route.query.filter_by(route_name=route_name).first()

    if not route_data:
        # Criar a rota se não existir (simulação)
        route_data = Route(
            route_name=route_name,
            origin_lat=ROUTE_ORIGIN_LAT,
            origin_lon=ROUTE_ORIGIN_LON,
            destination_lat=ROUTE_DEST_LAT,
            destination_lon=ROUTE_DEST_LON
        )
        db.session.add(route_data)
        db.session.commit()

        # Adicionar pontos de parada de exemplo (simulação)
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

        for stop_data in stop_points_data:
            stop_point = StopPoint(
                route_id=route_data.id,
                name=stop_data['name'],
                latitude=stop_data['latitude'],
                longitude=stop_data['longitude'],
                order=stop_data['order']
            )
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
        
        response = requests.get(url, params=params)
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

@socketio.on('connect', namespace='/tracking')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect', namespace='/tracking')
def handle_disconnect():
    print("Client disconnected")
