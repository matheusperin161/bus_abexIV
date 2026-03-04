from src.extensions import db
from datetime import datetime, timezone


class BusRoute(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    route_number = db.Column(db.String(20), nullable=False)
    route_name = db.Column(db.String(100), nullable=False)
    origin = db.Column(db.String(100), nullable=False)
    destination = db.Column(db.String(100), nullable=False)
    fare = db.Column(db.Float, nullable=False)
    active = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<BusRoute {self.route_number}: {self.route_name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'route_number': self.route_number,
            'route_name': self.route_name,
            'origin': self.origin,
            'destination': self.destination,
            'fare': self.fare,
            'active': self.active
        }


class BusLocation(db.Model):
    __table_args__ = {'extend_existing': True}
    id = db.Column(db.Integer, primary_key=True)
    route_id = db.Column(db.Integer, db.ForeignKey('bus_route.id'), nullable=True)
    bus_number = db.Column(db.String(20), nullable=True)
    bus_id = db.Column(db.Integer, unique=True, nullable=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    speed = db.Column(db.Float, default=0.0)
    last_updated = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    route = db.relationship('BusRoute', backref=db.backref('bus_locations', lazy=True))

    def __repr__(self):
        return f'<BusLocation {self.bus_number or self.bus_id}: {self.latitude}, {self.longitude}>'

    def to_dict(self):
        result = {
            'id': self.id,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'speed': self.speed,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }
        if self.bus_id:
            result['bus_id'] = self.bus_id
        if self.route_id:
            result['route_id'] = self.route_id
        if self.bus_number:
            result['bus_number'] = self.bus_number
        if self.last_updated:
            result['last_updated'] = self.last_updated.isoformat()
        if self.route:
            result['route'] = self.route.to_dict()
        return result
