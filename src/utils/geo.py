"""Funções utilitárias de geolocalização."""
from math import radians, sin, cos, sqrt, atan2


def haversine(lat1, lon1, lat2, lon2):
    """Calcula a distância entre dois pontos geográficos em metros (fórmula de Haversine)."""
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
    return distance * 1000  # Retorna a distância em metros


def calculate_speed(prev_lat, prev_lon, curr_lat, curr_lon, time_diff_seconds):
    """Calcula a velocidade em km/h baseado na distância e tempo."""
    if time_diff_seconds <= 0:
        return 0.0

    distance_meters = haversine(prev_lat, prev_lon, curr_lat, curr_lon)
    distance_km = distance_meters / 1000.0
    time_hours = time_diff_seconds / 3600.0

    speed_kmh = distance_km / time_hours if time_hours > 0 else 0.0
    return round(speed_kmh, 2)


def calculate_eta(distance_meters, speed_kmh):
    """Calcula o tempo estimado de chegada em minutos."""
    if speed_kmh <= 0:
        speed_kmh = 30.0  # Velocidade média padrão de 30 km/h

    distance_km = distance_meters / 1000.0
    time_hours = distance_km / speed_kmh
    time_minutes = time_hours * 60.0

    return round(time_minutes, 1)


def find_next_stops_with_eta(bus_lat, bus_lon, speed_kmh, route):
    """Encontra as próximas paradas e calcula o ETA para cada uma."""
    stop_points = sorted(route.stop_points, key=lambda sp: sp.order)
    stops_with_eta = []

    # Encontrar a parada mais próxima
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
            distance = haversine(bus_lat, bus_lon, stop.latitude, stop.longitude)
            cumulative_distance = distance
        else:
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
