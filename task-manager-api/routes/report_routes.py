from flask import Blueprint

from middleware.auth import login_required, privileged_required


def create_report_blueprint(controller):
    blueprint = Blueprint('reports', __name__)
    blueprint.add_url_rule('/reports/summary', 'summary_report',
                           login_required(privileged_required(controller.summary_report)), methods=['GET'])
    blueprint.add_url_rule('/reports/user/<int:user_id>', 'user_report', login_required(controller.user_report),
                           methods=['GET'])
    return blueprint
