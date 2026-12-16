from flask import jsonify

from controllers.request_utils import json_body
from validators import category_validator


class CategoryController:
    def __init__(self, category_service):
        self.service = category_service

    def list_categories(self):
        return jsonify(self.service.list_with_task_counts()), 200

    def create_category(self):
        payload = category_validator.validate_create(json_body())
        return jsonify(self.service.create(payload).to_dict()), 201

    def update_category(self, cat_id):
        category = self.service.get(cat_id)
        changes = category_validator.validate_update(json_body())
        return jsonify(self.service.update(category, changes).to_dict()), 200

    def delete_category(self, cat_id):
        self.service.delete(self.service.get(cat_id))
        return jsonify({'message': 'Categoria deletada'}), 200
