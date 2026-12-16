from controllers.category_controller import CategoryController
from controllers.report_controller import ReportController
from controllers.task_controller import TaskController
from controllers.user_controller import UserController
from routes.category_routes import create_category_blueprint
from routes.report_routes import create_report_blueprint
from routes.task_routes import create_task_blueprint
from routes.user_routes import create_user_blueprint


def register_routes(app, services):
    """Monta os controllers com os services recebidos e registra os blueprints."""
    app.register_blueprint(create_task_blueprint(TaskController(services['tasks'])))
    app.register_blueprint(create_user_blueprint(UserController(services['users'], services['auth'])))
    app.register_blueprint(create_category_blueprint(CategoryController(services['categories'])))
    app.register_blueprint(create_report_blueprint(ReportController(services['reports'])))
