from flask import Blueprint

from middlewares.auth import login_required, privileged_required


def create_user_blueprint(controller):
    bp = Blueprint('users', __name__)
    bp.add_url_rule('/users', 'list', privileged_required(controller.list), methods=['GET'])
    bp.add_url_rule('/users/<int:user_id>', 'get', login_required(controller.get), methods=['GET'])
    # cadastro de conta: público; papel privilegiado exige X-Admin-Token (conferido no controller)
    bp.add_url_rule('/users', 'create', controller.create, methods=['POST'])
    bp.add_url_rule('/users/<int:user_id>', 'update', login_required(controller.update), methods=['PUT'])
    bp.add_url_rule('/users/<int:user_id>', 'delete', login_required(controller.delete), methods=['DELETE'])
    bp.add_url_rule('/users/<int:user_id>/tasks', 'tasks', login_required(controller.tasks), methods=['GET'])
    return bp
