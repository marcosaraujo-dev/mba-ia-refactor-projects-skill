from flask import Blueprint

from middleware.auth import login_required, privileged_required


def create_category_blueprint(controller):
    blueprint = Blueprint('categories', __name__)
    privileged = lambda view: login_required(privileged_required(view))
    blueprint.add_url_rule('/categories', 'list_categories', login_required(controller.list_categories),
                           methods=['GET'])
    blueprint.add_url_rule('/categories', 'create_category', privileged(controller.create_category), methods=['POST'])
    blueprint.add_url_rule('/categories/<int:cat_id>', 'update_category', privileged(controller.update_category),
                           methods=['PUT'])
    blueprint.add_url_rule('/categories/<int:cat_id>', 'delete_category', privileged(controller.delete_category),
                           methods=['DELETE'])
    return blueprint
