from flask import jsonify

from constants import ROLE_USER
from controllers.request_utils import json_body
from middleware import auth
from validators import user_validator


class UserController:
    def __init__(self, user_service, auth_service):
        self.service = user_service
        self.auth_service = auth_service

    def list_users(self):
        return jsonify(self.service.list_with_task_counts()), 200

    def get_user(self, user_id):
        user = self.service.get(user_id)
        auth.require_owner_or_privileged(user.id)
        data = user.to_dict()
        data['tasks'] = [task.to_dict() for task in self.service.tasks_of(user.id)]
        return jsonify(data), 200

    def create_user(self):
        payload = user_validator.validate_create(json_body(), self.service.is_email_taken)
        if payload['role'] != ROLE_USER:
            auth.require_admin_token()
        return jsonify(self.service.create(payload).to_dict()), 201

    def update_user(self, user_id):
        user = self.service.get(user_id)
        auth.require_owner_or_privileged(user.id)
        changes = user_validator.validate_update(
            json_body(), lambda email: self.service.is_email_taken(email, user.id))
        if changes.get('role', user.role) != user.role:
            auth.require_admin_token()
        if changes.get('active', user.active) != user.active:
            auth.require_privileged()
        return jsonify(self.service.update(user, changes).to_dict()), 200

    def delete_user(self, user_id):
        user = self.service.get(user_id)
        auth.require_owner_or_privileged(user.id)
        self.service.delete(user)
        return jsonify({'message': 'Usuário deletado com sucesso'}), 200

    def get_user_tasks(self, user_id):
        user = self.service.get(user_id)
        auth.require_owner_or_privileged(user.id)
        return jsonify([task.to_user_task_dict() for task in self.service.tasks_of(user.id)]), 200

    def login(self):
        email, password = user_validator.validate_login(json_body())
        user = self.auth_service.authenticate(email, password)
        return jsonify({
            'message': 'Login realizado com sucesso',
            'user': user.to_dict(),
            'token': self.auth_service.issue_token(user),
        }), 200
