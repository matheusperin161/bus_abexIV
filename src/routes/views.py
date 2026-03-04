from flask import Blueprint, render_template

views_bp = Blueprint('views', __name__)

# --- Páginas Públicas / Auth ---
@views_bp.route('/')
@views_bp.route('/index.html')
def index():
    return render_template('index.html')

@views_bp.route('/login.html')
def login():
    return render_template('auth/login.html')

@views_bp.route('/register.html')
def register():
    return render_template('auth/register.html')

@views_bp.route('/forgot-password.html')
def forgot_password():
    return render_template('auth/forgot-password.html')

# --- Páginas de Usuário ---
@views_bp.route('/dashboard.html')
def dashboard():
    return render_template('user/dashboard.html',
        header_title='Mobilidade Urbana',
        header_subtitle='Painel de Controle',
        header_icon='bus',
        show_back_button=False)

@views_bp.route('/profile.html')
def profile():
    return render_template('user/profile.html',
        header_title='Meu Perfil',
        header_subtitle='Gerencie sua conta e cartão',
        header_icon='user',
        show_back_button=True)

@views_bp.route('/recarga.html')
def recarga():
    return render_template('user/recarga.html',
        header_title='Recarga de Cartão',
        header_subtitle='Adicione créditos de forma rápida',
        header_icon='credit-card',
        show_back_button=True)

@views_bp.route('/acompanhamento.html')
def acompanhamento():
    return render_template('user/acompanhamento.html',
        header_title='Acompanhamento',
        header_subtitle='Localização em tempo real',
        header_icon='map-pin',
        show_back_button=True)

@views_bp.route('/rota.html')
def rota():
    return render_template('user/rota.html',
        header_title='Planejamento de Rota',
        header_subtitle='Encontre os melhores trajetos',
        header_icon='navigation',
        show_back_button=True)

@views_bp.route('/rating.html')
def rating():
    return render_template('user/rating.html',
        header_title='Avaliações',
        header_subtitle='Avalie os serviços',
        header_icon='star',
        show_back_button=True)

# --- Páginas de Admin ---
@views_bp.route('/add-driver.html')
def add_driver():
    return render_template('admin/add-driver.html',
        header_title='Gerenciar Motoristas',
        header_subtitle='Administre a equipe de motoristas',
        header_icon='users',
        show_back_button=True)

@views_bp.route('/add-vehicle.html')
def add_vehicle():
    return render_template('admin/add-vehicle.html',
        header_title='Gerenciar Frota',
        header_subtitle='Administre os ônibus da frota',
        header_icon='truck',
        show_back_button=True)
    
