from flask import jsonify

from controllers._request import json_body
from middlewares.auth import admin_token_valid, ensure_self_or_privileged, is_privileged


class UserController:
    def __init__(self, user_service):
        self.users = user_service

    def list(self):
        return jsonify(self.users.list_users()), 200

    def get(self, user_id):
        ensure_self_or_privileged(user_id)
        user = self.users.get(user_id)
        return jsonify(self.users.detail(user)), 200

    def create(self):
        data = json_body()
        user = self.users.create(data, can_assign_privileged_role=admin_token_valid())
        return jsonify(user.to_dict()), 201

    def update(self, user_id):
        ensure_self_or_privileged(user_id)
        user = self.users.get(user_id)
        data = json_body()
        self.users.update(user, data, privileged=is_privileged())
        return jsonify(user.to_dict()), 200

    def delete(self, user_id):
        ensure_self_or_privileged(user_id)
        user = self.users.get(user_id)
        self.users.delete(user)
        return jsonify({'message': 'Usuário deletado com sucesso'}), 200

    def tasks(self, user_id):
        ensure_self_or_privileged(user_id)
        user = self.users.get(user_id)
        return jsonify(self.users.list_tasks(user)), 200
