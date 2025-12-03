from flask import Blueprint, request, jsonify
from src.models.user import db, BusLocation
from src.models.bus_location import Route, StopPoint
from src.config import GOOGLE_API_KEY, ROUTE_ORIGIN_LAT, ROUTE_ORIGIN_LON, ROUTE_DEST_LAT, ROUTE_DEST_LON
import requests
from flask_socketio import emit

# socketio será importado dinamicamente
socketio = None

def set_socketio(socket_instance):
    global socketio
    socketio = socket_instance
from math import radians, sin, cos, sqrt, atan2
from datetime import datetime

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

def calculate_speed(prev_lat, prev_lon, curr_lat, curr_lon, time_diff_seconds):
    """Calcula a velocidade em km/h baseado na distância e tempo"""
    if time_diff_seconds <= 0:
        return 0.0
    
    distance_meters = haversine(prev_lat, prev_lon, curr_lat, curr_lon)
    distance_km = distance_meters / 1000.0
    time_hours = time_diff_seconds / 3600.0
    
    speed_kmh = distance_km / time_hours if time_hours > 0 else 0.0
    return round(speed_kmh, 2)

def calculate_eta(distance_meters, speed_kmh):
    """Calcula o tempo estimado de chegada em minutos"""
    if speed_kmh <= 0:
        speed_kmh = 30.0  # Velocidade média padrão de 30 km/h
    
    distance_km = distance_meters / 1000.0
    time_hours = distance_km / speed_kmh
    time_minutes = time_hours * 60.0
    
    return round(time_minutes, 1)

def find_next_stops_with_eta(bus_lat, bus_lon, speed_kmh, route):
    """Encontra as próximas paradas e calcula o ETA para cada uma"""
    stop_points = sorted(route.stop_points, key=lambda sp: sp.order)
    stops_with_eta = []
    
    # Encontrar a parada mais próxima (já passou ou está próximo)
    min_distance = float('inf')
    closest_stop_index = 0
    
    for i, stop in enumerate(stop_points):
        distance = haversine(bus_lat, bus_lon, stop.latitude, stop.longitude)
        if distance < min_distance:
            min_distance = distance
            closest_stop_index = i
    
    # Calcular ETA para todas as paradas a partir da mais próxima
    cumulative_distance = 0
    
    for i in range(closest_stop_index, len(stop_points)):
        stop = stop_points[i]
        
        if i == closest_stop_index:
            # Primeira parada: distância do ônibus até ela
            distance = haversine(bus_lat, bus_lon, stop.latitude, stop.longitude)
            cumulative_distance = distance
        else:
            # Paradas seguintes: adicionar distância da parada anterior
            prev_stop = stop_points[i - 1]
            distance = haversine(prev_stop.latitude, prev_stop.longitude, stop.latitude, stop.longitude)
            cumulative_distance += distance
        
        eta_minutes = calculate_eta(cumulative_distance, speed_kmh)
        
        stops_with_eta.append({
            'stop': stop,
            'distance_meters': cumulative_distance,
            'eta_minutes': eta_minutes
        })
    
    return stops_with_eta

tracking_bp = Blueprint("tracking", __name__)

@tracking_bp.route("/update_location", methods=["POST"])
def update_location():
    data = request.get_json()
    if not data or 'bus_id' not in data or 'latitude' not in data or 'longitude' not in data:
        return jsonify({"error": "Invalid data"}), 400

    bus_location = BusLocation.query.filter_by(bus_id=data['bus_id']).first()
    
    # Calcular velocidade se houver localização anterior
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
            bus_number=data.get('bus_number', 'N/A'), # Adiciona um valor padrão
            latitude=data['latitude'],
            longitude=data['longitude'],
            speed=speed_kmh
        )
        db.session.add(bus_location)

    db.session.commit()

    # Encontrar as próximas paradas e calcular ETA
    route = Route.query.filter_by(route_name=f"Linha_{data['bus_id']}").first()
    if route:
        stops_with_eta = find_next_stops_with_eta(
            data['latitude'], 
            data['longitude'], 
            speed_kmh if speed_kmh > 0 else 30.0,
            route
        )
        
        location_data = bus_location.to_dict()
        
        # Adicionar informações das paradas com ETA
        if stops_with_eta:
            next_stop_info = stops_with_eta[0]
            location_data['next_stop'] = next_stop_info['stop'].to_dict(eta_minutes=next_stop_info['eta_minutes'])
            location_data['distance_to_stop'] = next_stop_info['distance_meters']
            
            # Enviar todas as paradas com ETA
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

# Socket.IO event handlers serão registrados dinamicamente
def handle_connect():
    print('Client connected')

def handle_disconnect():
    print("Client disconnected")

def register_socketio_handlers(socket_instance):
    """Registra os handlers do Socket.IO"""
    socket_instance.on_event('connect', handle_connect, namespace='/tracking')
    socket_instance.on_event('disconnect', handle_disconnect, namespace='/tracking')
