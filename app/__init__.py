import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager

# Extensions (initialized here, configured in create_app)
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'


def create_app():
    """Create and configure the Flask app."""
    app = Flask(__name__, static_folder='static', template_folder='templates')

    # Basic configuration
    app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret')

    # Database configuration (default to sqlite file)
    db_path = os.environ.get('DATABASE_URL', f"sqlite:///{os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data', 'app.db'))}")
    app.config['SQLALCHEMY_DATABASE_URI'] = db_path
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Upload and export folders
    base = os.path.abspath(os.path.dirname(__file__))
    app.config['UPLOAD_FOLDER'] = os.path.join(base, '..', 'uploads')
    app.config['EXPORT_FOLDER'] = os.path.join(base, '..', 'exports')
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['EXPORT_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(base, '..', 'data'), exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Register blueprints
    from .routes import main_bp
    app.register_blueprint(main_bp)

    # Import and register auth blueprint
    from .auth import auth_bp
    app.register_blueprint(auth_bp)

    return app
