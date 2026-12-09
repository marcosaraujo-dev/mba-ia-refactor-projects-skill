from flask import Blueprint

from middlewares.auth import login_required, privileged_required


def create_report_blueprint(controller):
    bp = Blueprint('reports', __name__)
    bp.add_url_rule('/reports/summary', 'summary', privileged_required(controller.summary), methods=['GET'])
    bp.add_url_rule('/reports/user/<int:user_id>', 'user_report',
                    login_required(controller.user_report), methods=['GET'])
    return bp
