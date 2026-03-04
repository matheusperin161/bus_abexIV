"""Rotas administrativas: motoristas, veículos, popular dados."""
from flask import Blueprint, jsonify, request
from src.extensions import db
from src.models.driver import Driver
from src.models.vehicle import Vehicle
from src.models.bus import BusRoute, BusLocation
from src.utils.decorators import admin_required

admin_bp = Blueprint('admin', __name__)


# ── Motoristas ──────────────────────────────────────────────

@admin_bp.route('/admin/drivers', methods=['GET'])
@admin_required
def list_drivers():
    drivers = Driver.query.order_by(Driver.created_at.desc()).all()
    return jsonify([d.to_dict() for d in drivers]), 200


@admin_bp.route('/admin/drivers', methods=['POST'])
@admin_required
def add_driver():
    data = request.json

    required_fields = ['name', 'email', 'cpf', 'cnh', 'bus_line', 'code']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Todos os campos são obrigatórios: nome, email, cpf, cnh, linha do ônibus e código'}), 400

    if Driver.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email já cadastrado'}), 400
    if Driver.query.filter_by(cpf=data['cpf']).first():
        return jsonify({'error': 'CPF já cadastrado'}), 400
    if Driver.query.filter_by(cnh=data['cnh']).first():
        return jsonify({'error': 'CNH já cadastrada'}), 400
    if Driver.query.filter_by(code=data['code']).first():
        return jsonify({'error': 'Código já cadastrado'}), 400

    driver = Driver(
        name=data['name'],
        email=data['email'],
        cpf=data['cpf'],
        cnh=data['cnh'],
        bus_line=data['bus_line'],
        code=data['code']
    )

    db.session.add(driver)
    db.session.commit()

    return jsonify({
        'message': 'Motorista cadastrado com sucesso',
        'driver': driver.to_dict()
    }), 201


@admin_bp.route('/admin/drivers/<int:driver_id>', methods=['GET'])
@admin_required
def get_driver(driver_id):
    driver = db.session.get(Driver, driver_id)
    if not driver:
        return jsonify({'error': 'Motorista não encontrado'}), 404
    return jsonify(driver.to_dict())


@admin_bp.route('/admin/drivers/<int:driver_id>', methods=['PUT'])
@admin_required
def edit_driver(driver_id):
    driver = db.session.get(Driver, driver_id)
    if not driver:
        return jsonify({'error': 'Motorista não encontrado'}), 404

    data = request.json

    required_fields = ['name', 'email', 'cpf', 'cnh', 'bus_line', 'code']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Todos os campos são obrigatórios'}), 400

    if Driver.query.filter(Driver.email == data['email'], Driver.id != driver_id).first():
        return jsonify({'error': 'Email já cadastrado por outro motorista'}), 400
    if Driver.query.filter(Driver.cpf == data['cpf'], Driver.id != driver_id).first():
        return jsonify({'error': 'CPF já cadastrado por outro motorista'}), 400
    if Driver.query.filter(Driver.cnh == data['cnh'], Driver.id != driver_id).first():
        return jsonify({'error': 'CNH já cadastrada por outro motorista'}), 400
    if Driver.query.filter(Driver.code == data['code'], Driver.id != driver_id).first():
        return jsonify({'error': 'Código já cadastrado por outro motorista'}), 400

    driver.name = data['name']
    driver.email = data['email']
    driver.cpf = data['cpf']
    driver.cnh = data['cnh']
    driver.bus_line = data['bus_line']
    driver.code = data['code']

    db.session.commit()

    return jsonify({
        'message': 'Motorista atualizado com sucesso',
        'driver': driver.to_dict()
    }), 200


@admin_bp.route('/admin/drivers/<int:driver_id>', methods=['DELETE'])
@admin_required
def delete_driver(driver_id):
    driver = db.session.get(Driver, driver_id)
    if not driver:
        return jsonify({'error': 'Motorista não encontrado'}), 404

    db.session.delete(driver)
    db.session.commit()

    return jsonify({'message': 'Motorista excluído com sucesso'}), 200


# ── Veículos ────────────────────────────────────────────────

@admin_bp.route('/admin/vehicles', methods=['GET'])
@admin_required
def list_vehicles():
    vehicles = Vehicle.query.order_by(Vehicle.created_at.desc()).all()
    return jsonify([v.to_dict() for v in vehicles]), 200


@admin_bp.route('/admin/vehicles', methods=['POST'])
@admin_required
def add_vehicle():
    data = request.json

    required_fields = ['plate', 'model', 'brand', 'year', 'capacity', 'status']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Todos os campos são obrigatórios'}), 400

    if Vehicle.query.filter_by(plate=data['plate']).first():
        return jsonify({'error': 'Placa já cadastrada'}), 400

    try:
        year = int(data['year'])
        capacity = int(data['capacity'])
    except ValueError:
        return jsonify({'error': 'Ano e Capacidade devem ser números inteiros'}), 400

    if data['status'] not in ['ativo', 'inativo', 'manutencao']:
        return jsonify({'error': 'Status inválido. Use: ativo, inativo ou manutencao'}), 400

    vehicle = Vehicle(
        plate=data['plate'],
        model=data['model'],
        brand=data['brand'],
        year=year,
        capacity=capacity,
        status=data['status'],
        bus_line=data.get('bus_line'),
        driver_id=data.get('driver_id')
    )

    db.session.add(vehicle)
    db.session.commit()

    return jsonify({
        'message': 'Veículo cadastrado com sucesso',
        'vehicle': vehicle.to_dict()
    }), 201


@admin_bp.route('/admin/vehicles/<int:vehicle_id>', methods=['GET'])
@admin_required
def get_vehicle(vehicle_id):
    vehicle = db.session.get(Vehicle, vehicle_id)
    if not vehicle:
        return jsonify({'error': 'Veículo não encontrado'}), 404
    return jsonify(vehicle.to_dict())


@admin_bp.route('/admin/vehicles/<int:vehicle_id>', methods=['PUT'])
@admin_required
def edit_vehicle(vehicle_id):
    vehicle = db.session.get(Vehicle, vehicle_id)
    if not vehicle:
        return jsonify({'error': 'Veículo não encontrado'}), 404

    data = request.json

    required_fields = ['plate', 'model', 'brand', 'year', 'capacity', 'status']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Todos os campos são obrigatórios'}), 400

    if Vehicle.query.filter(Vehicle.plate == data['plate'], Vehicle.id != vehicle_id).first():
        return jsonify({'error': 'Placa já cadastrada por outro veículo'}), 400

    try:
        year = int(data['year'])
        capacity = int(data['capacity'])
    except ValueError:
        return jsonify({'error': 'Ano e Capacidade devem ser números inteiros'}), 400

    if data['status'] not in ['ativo', 'inativo', 'manutencao']:
        return jsonify({'error': 'Status inválido'}), 400

    vehicle.plate = data['plate']
    vehicle.model = data['model']
    vehicle.brand = data['brand']
    vehicle.year = year
    vehicle.capacity = capacity
    vehicle.status = data['status']
    vehicle.bus_line = data.get('bus_line')
    vehicle.driver_id = data.get('driver_id')

    db.session.commit()

    return jsonify({
        'message': 'Veículo atualizado com sucesso',
        'vehicle': vehicle.to_dict()
    }), 200


@admin_bp.route('/admin/vehicles/<int:vehicle_id>', methods=['DELETE'])
@admin_required
def delete_vehicle(vehicle_id):
    vehicle = db.session.get(Vehicle, vehicle_id)
    if not vehicle:
        return jsonify({'error': 'Veículo não encontrado'}), 404

    db.session.delete(vehicle)
    db.session.commit()

    return jsonify({'message': 'Veículo excluído com sucesso'}), 200


# ── Popular dados ───────────────────────────────────────────

@admin_bp.route('/admin/populate-routes', methods=['POST'])
@admin_required
def populate_routes():
    if BusRoute.query.count() > 0:
        return jsonify({'message': 'Rotas já existem no banco de dados'}), 200

    routes = [
        BusRoute(route_number='001', route_name='Centro - Zona Norte', origin='Centro', destination='Zona Norte', fare=4.50),
        BusRoute(route_number='002', route_name='Centro - Zona Sul', origin='Centro', destination='Zona Sul', fare=4.50),
        BusRoute(route_number='003', route_name='Zona Leste - Centro', origin='Zona Leste', destination='Centro', fare=4.50),
        BusRoute(route_number='004', route_name='Zona Oeste - Centro', origin='Zona Oeste', destination='Centro', fare=4.50),
        BusRoute(route_number='005', route_name='Circular Shopping', origin='Terminal Central', destination='Shopping Center', fare=3.50),
    ]

    for route in routes:
        db.session.add(route)

    locations = [
        BusLocation(route_id=1, bus_number='1001', latitude=-23.5505, longitude=-46.6333),
        BusLocation(route_id=1, bus_number='1002', latitude=-23.5515, longitude=-46.6343),
        BusLocation(route_id=2, bus_number='2001', latitude=-23.5525, longitude=-46.6353),
        BusLocation(route_id=2, bus_number='2002', latitude=-23.5535, longitude=-46.6363),
        BusLocation(route_id=3, bus_number='3001', latitude=-23.5545, longitude=-46.6373),
    ]

    for location in locations:
        db.session.add(location)

    db.session.commit()

    return jsonify({'message': 'Rotas e localizações criadas com sucesso'}), 201
