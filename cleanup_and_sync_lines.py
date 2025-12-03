#!/usr/bin/env python3
"""
Script para limpar linhas antigas e sincronizar apenas as linhas
que aparecem no acompanhamento de ônibus
"""

from src.models.user import db, BusRoute
from src.main import app

def cleanup_and_sync_lines():
    """Remove linhas antigas e mantém apenas as do acompanhamento"""
    
    # Linhas que aparecem no acompanhamento.html
    acompanhamento_lines = [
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
        print('=== LIMPEZA E SINCRONIZAÇÃO DE LINHAS ===\n')
        
        # Desativar todas as linhas antigas (em vez de deletar para preservar histórico)
        old_routes = BusRoute.query.filter(
            ~BusRoute.route_number.in_(['01', '02', '03', '04'])
        ).all()
        
        for route in old_routes:
            route.active = False
            print(f'✓ Linha {route.route_number} - {route.route_name} desativada')
        
        # Adicionar ou atualizar linhas do acompanhamento
        for line_data in acompanhamento_lines:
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
                print(f'✓ Linha {line_data["route_number"]} - {line_data["route_name"]} atualizada')
            else:
                # Criar nova linha
                new_line = BusRoute(**line_data)
                db.session.add(new_line)
                print(f'✓ Linha {line_data["route_number"]} - {line_data["route_name"]} criada')
        
        # Salvar alterações
        db.session.commit()
        print('\n✓ Sincronização concluída com sucesso!')
        
        # Listar apenas as linhas ativas
        print('\n=== LINHAS ATIVAS NO SISTEMA ===')
        active_routes = BusRoute.query.filter_by(active=True).order_by(BusRoute.route_number).all()
        for route in active_routes:
            print(f'  • {route.route_number} - {route.route_name} ({route.origin})')
        print(f'\nTotal: {len(active_routes)} linhas ativas')

if __name__ == '__main__':
    cleanup_and_sync_lines()
