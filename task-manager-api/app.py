"""Composition root: configuração, banco, dependências, rotas e tratamento de erro."""
import logging
import os

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

from config import Settings
from database import db
from middlewares.error_handler import register_error_handlers
from routes.category_routes import category_bp
from routes.report_routes import report_bp
from routes.system_routes import system_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp
from services.token_service import TokenService

BLUEPRINTS = (system_bp, task_bp, user_bp, report_bp, category_bp)


def create_app(settings=None):
    settings = settings or Settings()
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = settings.database_url
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = settings.secret_key
    app.extensions['settings'] = settings
    app.extensions['token_service'] = TokenService(settings.secret_key, settings.token_max_age)

    CORS(app, origins=settings.cors_origins)
    db.init_app(app)
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)
    register_error_handlers(app)

    with app.app_context():
        db.create_all()
    return app


load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env'))
logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
app = create_app()

if __name__ == '__main__':
    server = app.extensions['settings']
    app.run(debug=server.debug, host=server.host, port=server.port)
