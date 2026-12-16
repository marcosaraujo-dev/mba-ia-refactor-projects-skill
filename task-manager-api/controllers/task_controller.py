from flask import jsonify, request

from controllers.request_utils import json_body
from middleware import auth
from validators import task_validator


class TaskController:
    def __init__(self, task_service):
        self.service = task_service

    def list_tasks(self):
        return jsonify([task.to_listing_dict() for task in self.service.list_all()]), 200

    def get_task(self, task_id):
        task = self.service.get(task_id)
        auth.require_owner_or_privileged(task.user_id)
        return jsonify(task.to_dict_with_overdue()), 200

    def create_task(self):
        payload = task_validator.validate_create(json_body())
        auth.require_can_assign(payload['user_id'])
        task = self.service.create(payload)
        return jsonify(task.to_dict()), 201

    def update_task(self, task_id):
        task = self.service.get(task_id)
        auth.require_owner_or_privileged(task.user_id)
        data = json_body()
        if not data:
            return jsonify({'error': 'Dados inválidos'}), 400
        if 'user_id' in data:
            auth.require_can_assign(data['user_id'] or None, task.user_id)
        return jsonify(self.service.update(task, data).to_dict()), 200

    def delete_task(self, task_id):
        task = self.service.get(task_id)
        auth.require_owner_or_privileged(task.user_id)
        self.service.delete(task)
        return jsonify({'message': 'Task deletada com sucesso'}), 200

    def search_tasks(self):
        filters = task_validator.parse_search_filters(request.args)
        if filters['user_id'] is None:
            auth.require_privileged()
        else:
            auth.require_owner_or_privileged(filters['user_id'])
        return jsonify([task.to_dict() for task in self.service.search(filters)]), 200

    def task_stats(self):
        return jsonify(self.service.stats()), 200
