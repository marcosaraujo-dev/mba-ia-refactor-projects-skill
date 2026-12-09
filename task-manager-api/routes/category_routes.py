from flask import Blueprint

from middlewares.auth import login_required, privileged_required


def create_category_blueprint(controller):
    bp = Blueprint('categories', __name__)
    bp.add_url_rule('/categories', 'list', login_required(controller.list), methods=['GET'])
    bp.add_url_rule('/categories', 'create', privileged_required(controller.create), methods=['POST'])
    bp.add_url_rule('/categories/<int:cat_id>', 'update', privileged_required(controller.update), methods=['PUT'])
    bp.add_url_rule('/categories/<int:cat_id>', 'delete', privileged_required(controller.delete), methods=['DELETE'])
    return bp
