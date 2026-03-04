from src.extensions import db
from datetime import datetime, timezone


class Vehicle(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    plate = db.Column(db.String(10), unique=True, nullable=False)
    model = db.Column(db.String(50), nullable=False)
    brand = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    capacity = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default='ativo', nullable=False)
    bus_line = db.Column(db.String(100))
    driver_id = db.Column(db.Integer, db.ForeignKey('driver.id'))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    driver = db.relationship('Driver', backref=db.backref('vehicles', lazy=True))

    def __repr__(self):
        return f'<Vehicle {self.plate} - {self.model}>'

    def to_dict(self):
        return {
            'id': self.id,
            'plate': self.plate,
            'model': self.model,
            'brand': self.brand,
            'year': self.year,
            'capacity': self.capacity,
            'status': self.status,
            'bus_line': self.bus_line,
            'driver_id': self.driver_id,
            'driver_name': self.driver.name if self.driver else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
