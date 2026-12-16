from flask import Blueprint

from middleware.auth import login_required, privileged_required


def create_user_blueprint(controller):
    blueprint = Blueprint('users', __name__)
    guarded = login_required
    privileged = lambda view: login_required(privileged_required(view))
    blueprint.add_url_rule('/users', 'list_users', privileged(controller.list_users), methods=['GET'])
    blueprint.add_url_rule('/users/<int:user_id>', 'get_user', guarded(controller.get_user), methods=['GET'])
    blueprint.add_url_rule('/users', 'create_user', controller.create_user, methods=['POST'])
    blueprint.add_url_rule('/users/<int:user_id>', 'update_user', guarded(controller.update_user), methods=['PUT'])
    blueprint.add_url_rule('/users/<int:user_id>', 'delete_user', guarded(controller.delete_user), methods=['DELETE'])
    blueprint.add_url_rule('/users/<int:user_id>/tasks', 'get_user_tasks', guarded(controller.get_user_tasks),
                           methods=['GET'])
    blueprint.add_url_rule('/login', 'login', controller.login, methods=['POST'])
    return blueprint
