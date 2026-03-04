#!/usr/bin/env python3
"""
Script para popular o banco de dados com as linhas de ônibus
que aparecem no acompanhamento de ônibus
"""

from src.models.user import db, BusRoute
from src.main import app

def populate_bus_lines():
    """Popula o banco de dados com as linhas do acompanhamento"""
    
    # Linhas que aparecem no acompanhamento.html
    bus_lines = [
        {
            'route_number': '01',
            'route_name': 'Cristo Rei',
            'origin': 'Terminal Urbano de Chapecó',
            'destination': 'Cristo Rei',
            'fare': 4.50,
            'active': True
        },
        {
            'route_number': '02',
            'route_name': 'Tomazelli',
            'origin': 'Terminal Urbano de Chapecó',
            'destination': 'Tomazelli',
            'fare': 4.50,
            'active': True
        },
        {
            'route_number': '03',
            'route_name': 'Parque das Palmeiras',
            'origin': 'Terminal Urbano de Chapecó',
            'destination': 'Parque das Palmeiras',
            'fare': 4.50,
            'active': True
        },
        {
            'route_number': '04',
            'route_name': 'Vila Real',
            'origin': 'Terminal Urbano de Chapecó',
            'destination': 'Vila Real',
            'fare': 4.50,
            'active': True
        }
    ]
    
    with app.app_context():
        # Limpar linhas antigas (opcional - comentado para não perder dados)
        # BusRoute.query.delete()
        
        # Verificar se as linhas já existem
        for line_data in bus_lines:
            existing_line = BusRoute.query.filter_by(
                route_number=line_data['route_number']
            ).first()
            
            if existing_line:
                # Atualizar linha existente
                existing_line.route_name = line_data['route_name']
                existing_line.origin = line_data['origin']
                existing_line.destination = line_data['destination']
                existing_line.fare = line_data['fare']
                existing_line.active = line_data['active']
                print(f"✓ Linha {line_data['route_number']} - {line_data['route_name']} atualizada")
            else:
                # Criar nova linha
                new_line = BusRoute(**line_data)
                db.session.add(new_line)
                print(f"✓ Linha {line_data['route_number']} - {line_data['route_name']} criada")
        
        # Salvar alterações
        db.session.commit()
        print("\n✓ Banco de dados atualizado com sucesso!")
        
        # Listar todas as linhas ativas
        print("\nLinhas ativas no sistema:")
        active_routes = BusRoute.query.filter_by(active=True).all()
        for route in active_routes:
            print(f"  • {route.route_number} - {route.route_name}")

if __name__ == '__main__':
    populate_bus_lines()
