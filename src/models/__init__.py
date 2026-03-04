"""Re-export de todos os modelos para conveniência de imports."""
from src.models.user import User
from src.models.transaction import Transaction
from src.models.bus import BusRoute, BusLocation
from src.models.tracking import Route, StopPoint
from src.models.notification import Notification
from src.models.driver import Driver
from src.models.vehicle import Vehicle
from src.models.rating import Rating

__all__ = [
    'User', 'Transaction', 'BusRoute', 'BusLocation',
    'Route', 'StopPoint', 'Notification', 'Driver',
    'Vehicle', 'Rating',
]
