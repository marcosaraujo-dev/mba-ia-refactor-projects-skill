from flask import Blueprint

from middlewares.auth import login_required, privileged_required


def create_task_blueprint(controller):
    bp = Blueprint('tasks', __name__)
    bp.add_url_rule('/tasks', 'list', privileged_required(controller.list), methods=['GET'])
    bp.add_url_rule('/tasks/<int:task_id>', 'get', login_required(controller.get), methods=['GET'])
    bp.add_url_rule('/tasks', 'create', login_required(controller.create), methods=['POST'])
    bp.add_url_rule('/tasks/<int:task_id>', 'update', login_required(controller.update), methods=['PUT'])
    bp.add_url_rule('/tasks/<int:task_id>', 'delete', login_required(controller.delete), methods=['DELETE'])
    bp.add_url_rule('/tasks/search', 'search', privileged_required(controller.search), methods=['GET'])
    bp.add_url_rule('/tasks/stats', 'stats', privileged_required(controller.stats), methods=['GET'])
    return bp
