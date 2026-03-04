from src.extensions import db
from datetime import datetime, timezone


class Rating(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    overall_rating = db.Column(db.Integer, nullable=False)
    punctuality_rating = db.Column(db.Integer, default=0)
    cleanliness_rating = db.Column(db.Integer, default=0)
    comfort_rating = db.Column(db.Integer, default=0)
    service_rating = db.Column(db.Integer, default=0)
    comments = db.Column(db.Text)
    bus_line = db.Column(db.String(100))
    trip_date = db.Column(db.Date)
    trip_time = db.Column(db.Time)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship('User', backref=db.backref('ratings', lazy=True))

    def __repr__(self):
        return f'<Rating {self.id}: {self.overall_rating} stars by user {self.user_id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'overall_rating': self.overall_rating,
            'punctuality_rating': self.punctuality_rating,
            'cleanliness_rating': self.cleanliness_rating,
            'comfort_rating': self.comfort_rating,
            'service_rating': self.service_rating,
            'comments': self.comments,
            'bus_line': self.bus_line,
            'trip_date': self.trip_date.isoformat() if self.trip_date else None,
            'trip_time': self.trip_time.isoformat() if self.trip_time else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
