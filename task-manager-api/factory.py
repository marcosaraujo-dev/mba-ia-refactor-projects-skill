"""Composition root: cria config, banco, services e rotas."""
from datetime import datetime

from flask import Flask
from flask_cors import CORS

import models  # noqa: F401  (registra as tabelas em db.metadata antes do create_all)
from config import Settings
from database import db
from middleware.errors import register_error_handlers
from routes import register_routes
from services.auth_service import AuthService
from services.category_service import CategoryService
from services.notification_service import NotificationService
from services.report_service import ReportService
from services.task_service import TaskService
from services.user_service import UserService
from utils.logging_config import configure_logging


def create_app(settings=None):
    settings = settings or Settings()
    configure_logging(settings.log_level)
    app = Flask(__name__)
    app.config['SETTINGS'] = settings
    app.config['SQLALCHEMY_DATABASE_URI'] = settings.database_uri
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = settings.secret_key

    CORS(app, origins=settings.cors_origins)
    db.init_app(app)
    register_error_handlers(app)

    auth_service = AuthService(db.session, settings)
    app.extensions['auth_service'] = auth_service
    app.extensions['notification_service'] = NotificationService(settings)
    register_routes(app, {
        'auth': auth_service,
        'tasks': TaskService(db.session),
        'users': UserService(db.session),
        'categories': CategoryService(db.session),
        'reports': ReportService(db.session),
    })
    _register_public_routes(app)

    with app.app_context():
        db.create_all()
    return app


def _register_public_routes(app):
    @app.route('/health')
    def health():
        return {'status': 'ok', 'timestamp': str(datetime.now())}

    @app.route('/')
    def index():
        return {'message': 'Task Manager API', 'version': '1.0'}
