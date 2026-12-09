from flask import jsonify, request

from controllers._request import json_body
from middlewares.auth import current_user_id, ensure_self_or_privileged, is_privileged


class TaskController:
    def __init__(self, task_service):
        self.tasks = task_service

    def list(self):
        return jsonify(self.tasks.list_tasks()), 200

    def get(self, task_id):
        task = self._accessible_task(task_id)
        return jsonify(task.to_dict_with_overdue()), 200

    def create(self):
        data = json_body()
        task = self.tasks.create(data, current_user_id(), is_privileged())
        return jsonify(task.to_dict()), 201

    def update(self, task_id):
        task = self._accessible_task(task_id)
        data = json_body()
        self.tasks.update(task, data, current_user_id(), is_privileged())
        return jsonify(task.to_dict()), 200

    def delete(self, task_id):
        task = self._accessible_task(task_id)
        self.tasks.delete(task)
        return jsonify({'message': 'Task deletada com sucesso'}), 200

    def search(self):
        return jsonify(self.tasks.search(request.args)), 200

    def stats(self):
        return jsonify(self.tasks.stats()), 200

    def _accessible_task(self, task_id):
        """Busca a task e confere o acesso: task com dono só para o dono ou privilegiado."""
        task = self.tasks.get(task_id)
        if task.user_id is not None:
            ensure_self_or_privileged(task.user_id)
        return task
