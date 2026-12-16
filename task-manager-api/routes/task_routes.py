from flask import Blueprint

from middleware.auth import login_required, privileged_required


def create_task_blueprint(controller):
    blueprint = Blueprint('tasks', __name__)
    guarded = login_required
    privileged = lambda view: login_required(privileged_required(view))
    blueprint.add_url_rule('/tasks', 'list_tasks', privileged(controller.list_tasks), methods=['GET'])
    blueprint.add_url_rule('/tasks/<int:task_id>', 'get_task', guarded(controller.get_task), methods=['GET'])
    blueprint.add_url_rule('/tasks', 'create_task', guarded(controller.create_task), methods=['POST'])
    blueprint.add_url_rule('/tasks/<int:task_id>', 'update_task', guarded(controller.update_task), methods=['PUT'])
    blueprint.add_url_rule('/tasks/<int:task_id>', 'delete_task', guarded(controller.delete_task), methods=['DELETE'])
    blueprint.add_url_rule('/tasks/search', 'search_tasks', guarded(controller.search_tasks), methods=['GET'])
    blueprint.add_url_rule('/tasks/stats', 'task_stats', privileged(controller.task_stats), methods=['GET'])
    return blueprint
