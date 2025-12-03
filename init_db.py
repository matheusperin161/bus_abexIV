import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from src.models.user import db
from src.models.bus_location import BusLocation, Route, StopPoint
from flask import Flask

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'src', 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()
    print("✓ Banco de dados criado com sucesso!")
    print("✓ Tabelas criadas:")
    print("  - bus_location")
    print("  - route")
    print("  - stop_point")
