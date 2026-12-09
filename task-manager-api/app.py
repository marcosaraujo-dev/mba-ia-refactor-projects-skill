"""Composition root: cria configuração, banco, serviços, controllers e rotas."""
import logging
from types import SimpleNamespace

from flask import Flask
from flask_cors import CORS

from config import Settings
from controllers.auth_controller import AuthController
from controllers.category_controller import CategoryController
from controllers.report_controller import ReportController
from controllers.system_controller import SystemController
from controllers.task_controller import TaskController
from controllers.user_controller import UserController
from database import db
from middlewares.error_handlers import register_error_handlers
from routes import register_routes
from services.auth_service import AuthService
from services.category_service import CategoryService
from services.report_service import ReportService
from services.task_service import TaskService
from services.user_service import UserService


def build_controllers(app):
    return SimpleNamespace(
        system=SystemController(),
        auth=AuthController(AuthService(app.config)),
        tasks=TaskController(TaskService()),
        users=UserController(UserService()),
        reports=ReportController(ReportService()),
        categories=CategoryController(CategoryService()),
    )


def create_app(settings=None):
    settings = settings or Settings()
    logging.basicConfig(level=settings.log_level,
                        format='%(asctime)s %(levelname)s %(name)s: %(message)s')

    app = Flask(__name__)
    app.config.update(settings.flask_config())
    app.extensions['settings'] = settings

    CORS(app, origins=settings.cors_origin_list())
    db.init_app(app)
    register_routes(app, build_controllers(app))
    register_error_handlers(app)

    with app.app_context():
        db.create_all()
    return app


app = create_app()

if __name__ == '__main__':
    settings = app.extensions['settings']
    app.run(debug=settings.debug, host=settings.host, port=settings.port)
