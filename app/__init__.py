"""Flask application factory"""
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Пожалуйста, войдите для доступа к этой странице.'


def create_app(config_name='default'):
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Ensure data directory exists
    data_dir = os.path.join(app.root_path, '..', 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    
    # Register blueprints
    from app.routes.main import main_bp
    from app.routes.articles import articles_bp
    from app.routes.categories import categories_bp
    from app.routes.auth import auth_bp
    from app.routes.tags import tags_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(articles_bp, url_prefix='/articles')
    app.register_blueprint(categories_bp, url_prefix='/categories')
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(tags_bp, url_prefix='/tags')
    
    # Create database tables
    with app.app_context():
        db.create_all()
    
    return app
