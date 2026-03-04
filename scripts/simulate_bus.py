#!/usr/bin/env python3
"""
Script de simulação de movimento do ônibus
Envia atualizações de localização para testar o rastreamento em tempo real
"""

import requests
import time
import json

# Configuração
BASE_URL = "http://localhost:8080"
BUS_ID = 1

# Rota simulada (pontos ao longo da rota)
route_points = [
    {'latitude': -27.10597, 'longitude': -52.61336},  # Ponto de partida
    {'latitude': -27.10606, 'longitude': -52.61335},#
    {'latitude': -27.10615, 'longitude': -52.61381},#
    {'latitude': -27.10601, 'longitude': -52.61385},#
    {'latitude': -27.10584, 'longitude': -52.61389},#  
    {'latitude': -27.105553,'longitude': -52.61398},#
    {'latitude': -27.10522, 'longitude': -52.61408},#  
    {'latitude': -27.10486, 'longitude': -52.61420},#
    {'latitude': -27.10457, 'longitude': -52.61428},#
    {'latitude': -27.10420, 'longitude': -52.61438},#  
    {'latitude': -27.10405, 'longitude': -52.61442},#
    {'latitude': -27.10364, 'longitude': -52.61453},#
    {'latitude': -27.10332, 'longitude': -52.61462},# 
    {'latitude': -27.10303, 'longitude': -52.61470},#
    {'latitude': -27.10262, 'longitude': -52.61480},#
    {'latitude': -27.10208, 'longitude': -52.61495},#  
    {'latitude': -27.10198, 'longitude': -52.61497},#
    {'latitude': -27.10134, 'longitude': -52.61514},#
    {'latitude': -27.10076, 'longitude': -52.61532},#
    {'latitude': -27.10048, 'longitude': -52.61539},#
    {'latitude': -27.10004, 'longitude': -52.61552},#  
    {'latitude': -27.09944, 'longitude': -52.61572},#
    {'latitude': -27.09892, 'longitude': -52.61586},#
    {'latitude': -27.09798, 'longitude': -52.61614},#
    {'latitude': -27.09717, 'longitude': -52.61635},#
    {'latitude': -27.09664, 'longitude': -52.61647},#
    {'latitude': -27.09593, 'longitude': -52.61669},#
    {'latitude': -27.09540, 'longitude': -52.61683},#
    {'latitude': -27.09459, 'longitude': -52.61705},#
    {'latitude': -27.09417, 'longitude': -52.61716},#
    {'latitude': -27.09344, 'longitude': -52.61734},#
    {'latitude': -27.09287, 'longitude': -52.61749},#
    {'latitude': -27.09210, 'longitude': -52.61770},#
    {'latitude': -27.09168, 'longitude': -52.61781},#
    {'latitude': -27.09102, 'longitude': -52.61799},#
    {'latitude': -27.09046, 'longitude': -52.61814},#
    {'latitude': -27.08985, 'longitude': -52.61834},#
    {'latitude': -27.08899, 'longitude': -52.61856},#
    {'latitude': -27.08835, 'longitude': -52.61876},#
    {'latitude': -27.08772, 'longitude': -52.61893},#
    {'latitude': -27.08697, 'longitude': -52.61911},#
    {'latitude': -27.08697, 'longitude': -52.61911},#
    {'latitude': -27.08697, 'longitude': -52.61911},#
    {'latitude': -27.08639, 'longitude': -52.61930},#
    {'latitude': -27.08563, 'longitude': -52.61951},#
    {'latitude': -27.08488, 'longitude': -52.61973},#
    {'latitude': -27.08428, 'longitude': -52.61989},#
    {'latitude': -27.08354, 'longitude': -52.62008},#
    {'latitude': -27.08316, 'longitude': -52.62019},#
    {'latitude': -27.08252, 'longitude': -52.62037},#
    {'latitude': -27.08183, 'longitude': -52.62055},#
    {'latitude': -27.08126, 'longitude': -52.62072},#
    {'latitude': -27.08060, 'longitude': -52.62090},#
    {'latitude': -27.08020, 'longitude': -52.62101},#
    {'latitude': -27.07997, 'longitude': -52.62107},#
    {'latitude': -27.08002, 'longitude': -52.62127},#
    {'latitude': -27.07994, 'longitude': -52.62172},#
    {'latitude': -27.07988, 'longitude': -52.62223},#
    {'latitude': -27.07979, 'longitude': -52.62289},#
    {'latitude': -27.07965, 'longitude': -52.62405},#
    {'latitude': -27.07958, 'longitude': -52.62417},#
    {'latitude': -27.07920, 'longitude': -52.62428},#
    {'latitude': -27.07920, 'longitude': -52.62428},#
    {'latitude': -27.07920, 'longitude': -52.62428},#
    {'latitude': -27.07854, 'longitude': -52.62456},#
    {'latitude': -27.07809, 'longitude': -52.62474},#
    {'latitude': -27.07755, 'longitude': -52.62495},#
    {'latitude': -27.07682, 'longitude': -52.62520},#
    {'latitude': -27.07609, 'longitude': -52.62548},#
    {'latitude': -27.07576, 'longitude': -52.62559},#
    {'latitude': -27.07534, 'longitude': -52.62574},#
    {'latitude': -27.07534, 'longitude': -52.62574},#
    {'latitude': -27.07534, 'longitude': -52.62574},#
    {'latitude': -27.07496, 'longitude': -52.62588},#
    {'latitude': -27.07436, 'longitude': -52.62612},#
    {'latitude': -27.07393, 'longitude': -52.62628},#
    {'latitude': -27.07347, 'longitude': -52.62648},#
    {'latitude': -27.07322, 'longitude': -52.62655},#
    {'latitude': -27.07277, 'longitude': -52.62674},#
    {'latitude': -27.07199, 'longitude': -52.62700},#
    {'latitude': -27.07162, 'longitude': -52.62717},#
    {'latitude': -27.07126, 'longitude': -52.62731},#
    {'latitude': -27.07102, 'longitude': -52.62732},#
    {'latitude': -27.07128, 'longitude': -52.62770},#
    {'latitude': -27.07162, 'longitude': -52.62850},#
    {'latitude': -27.07187, 'longitude': -52.62906},#
    {'latitude': -27.07205, 'longitude': -52.62955},#
    {'latitude': -27.07229, 'longitude': -52.63014},#
    {'latitude': -27.07256, 'longitude': -52.63080},#
    {'latitude': -27.07256, 'longitude': -52.63080},#
    {'latitude': -27.07256, 'longitude': -52.63080},#
    {'latitude': -27.07288, 'longitude': -52.63165},#
    {'latitude': -27.07322, 'longitude': -52.63253},#
    {'latitude': -27.07338, 'longitude': -52.63298},#
    {'latitude': -27.07281, 'longitude': -52.63327},#
    {'latitude': -27.07247, 'longitude': -52.63340},#
    {'latitude': -27.07203, 'longitude': -52.63353},#
    {'latitude': -27.07160, 'longitude': -52.63375},#
    {'latitude': -27.07121, 'longitude': -52.63395},#
    {'latitude': -27.07085, 'longitude': -52.63416},#
    {'latitude': -27.07105, 'longitude': -52.63470},#
    {'latitude': -27.07132, 'longitude': -52.63636},#
    {'latitude': -27.07156, 'longitude': -52.63595},#
    {'latitude': -27.07171, 'longitude': -52.63635},
    
]

def send_location_update(bus_id, latitude, longitude):
    """Envia atualização de localização para o servidor"""
    url = f"{BASE_URL}/api/update_location"
    data = {
        'bus_id': bus_id,
        'latitude': latitude,
        'longitude': longitude
    }
    
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print(f"✓ Localização atualizada: lat={latitude:.5f}, lon={longitude:.5f}")
            
            if 'data' in result and 'speed' in result['data']:
                print(f"  Velocidade: {result['data']['speed']:.1f} km/h")
            
            return True
        else:
            print(f"✗ Erro ao atualizar localização: {response.status_code}")
            print(f"  Resposta: {response.text}")
            return False
    except Exception as e:
        print(f"✗ Erro de conexão: {e}")
        return False

def main():
    print("=" * 60)
    print("SIMULADOR DE MOVIMENTO DO ÔNIBUS")
    print("=" * 60)
    print(f"Bus ID: {BUS_ID}")
    print(f"Total de pontos na rota: {len(route_points)}")
    print(f"URL do servidor: {BASE_URL}")
    print("=" * 60)
    print()
    
    # Verificar se o servidor está rodando
    try:
        response = requests.get(f"{BASE_URL}/")
        print("✓ Servidor está online")
    except:
        print("✗ Servidor não está respondendo. Certifique-se de que o servidor está rodando.")
        print("  Execute: python3 src/main.py")
        return
    
    print()
    print("Iniciando simulação...")
    print("Pressione Ctrl+C para parar")
    print()
    
    try:
        point_index = 0
        while True:
            # Pegar o ponto atual
            point = route_points[point_index]
            
            # Enviar atualização
            print(f"[Ponto {point_index + 1}/{len(route_points)}]", end=" ")
            send_location_update(BUS_ID, point['latitude'], point['longitude'])
            
            # Avançar para o próximo ponto
            point_index = (point_index + 1) % len(route_points)
            
            # Se completou a rota, avisar
            if point_index == 0:
                print()
                print("🔄 Rota completa! Reiniciando do início...")
                print()
                time.sleep(3)  # Pausa maior ao reiniciar
            
            # Aguardar antes do próximo update (simula movimento)
            time.sleep(2)  # 2 segundos entre cada atualização
            
    except KeyboardInterrupt:
        print()
        print()
        print("=" * 60)
        print("Simulação interrompida pelo usuário")
        print("=" * 60)

if __name__ == "__main__":
    main()
