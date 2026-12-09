from flask import jsonify

from controllers._request import json_body


class CategoryController:
    def __init__(self, category_service):
        self.categories = category_service

    def list(self):
        return jsonify(self.categories.list_categories()), 200

    def create(self):
        category = self.categories.create(json_body())
        return jsonify(category.to_dict()), 201

    def update(self, cat_id):
        category = self.categories.get(cat_id)
        self.categories.update(category, json_body(allow_empty=True))
        return jsonify(category.to_dict()), 200

    def delete(self, cat_id):
        category = self.categories.get(cat_id)
        self.categories.delete(category)
        return jsonify({'message': 'Categoria deletada'}), 200
