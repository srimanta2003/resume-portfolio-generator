import os
from flask import Flask


def create_app():
    """Create and configure the Flask app."""
    app = Flask(__name__, static_folder='static', template_folder='templates')

    # Basic configuration
    app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret')

    # Upload and export folders
    base = os.path.abspath(os.path.dirname(__file__))
    app.config['UPLOAD_FOLDER'] = os.path.join(base, '..', 'uploads')
    app.config['EXPORT_FOLDER'] = os.path.join(base, '..', 'exports')
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['EXPORT_FOLDER'], exist_ok=True)

    # Register blueprints
    from .routes import main_bp
    app.register_blueprint(main_bp)

    return app
