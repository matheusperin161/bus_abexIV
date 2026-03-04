"""Registro centralizado de todos os blueprints."""
from src.routes.auth import auth_bp
from src.routes.profile import profile_bp
from src.routes.balance import balance_bp
from src.routes.notifications import notifications_bp
from src.routes.ratings import ratings_bp
from src.routes.tracking import tracking_bp
from src.routes.admin import admin_bp
from src.routes.views import views_bp


def register_blueprints(app):
    """Registra todos os blueprints no app Flask."""
    
    # Registrar rotas de Frontend no dominio raiz '/'
    app.register_blueprint(views_bp)
    
    blueprints = [
        auth_bp,
        profile_bp,
        balance_bp,
        notifications_bp,
        ratings_bp,
        tracking_bp,
        admin_bp,
    ]
    for bp in blueprints:
        app.register_blueprint(bp, url_prefix='/api')
