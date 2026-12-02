from flask import jsonify, request

from services import category_service


def list_categories():
    categories = category_service.list_categories_with_task_count()
    return jsonify([dict(category.to_dict(), task_count=count) for category, count in categories]), 200


def create_category():
    return jsonify(category_service.create_category(request.get_json()).to_dict()), 201


def update_category(cat_id):
    return jsonify(category_service.update_category(cat_id, request.get_json).to_dict()), 200


def delete_category(cat_id):
    category_service.delete_category(cat_id)
    return jsonify({'message': 'Categoria deletada'}), 200
