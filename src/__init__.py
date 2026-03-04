"""App factory do BuzzApp."""
import os
from flask import Flask, send_from_directory
from flask_cors import CORS
from src.extensions import db, socketio
from src.config import SECRET_KEY
from src.routes import register_blueprints
from src.routes.tracking import register_socketio_handlers


def create_app():
    """Cria e configura a aplicação Flask."""
    app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'public'))
    app.config['SECRET_KEY'] = SECRET_KEY
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Inicializar extensões
    CORS(app, supports_credentials=True)
    db.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*")

    # Registrar blueprints
    register_blueprints(app)

    # Registrar handlers do SocketIO
    register_socketio_handlers(socketio)

    # Criar tabelas (desenvolvimento)
    with app.app_context():
        # Importar todos os modelos para que sejam registrados
        import src.models  # noqa: F401
        db.create_all()

    return app
