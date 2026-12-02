from flask import jsonify, request

from middlewares.admin_token import has_admin_token
from services import user_service


def list_users():
    users = user_service.list_users_with_task_count()
    return jsonify([dict(user.to_dict(), task_count=count) for user, count in users]), 200


def get_user(user_id):
    user = user_service.get_user(user_id)
    tasks = user_service.get_user_tasks(user_id)
    return jsonify(dict(user.to_dict(), tasks=[task.to_dict() for task in tasks])), 200


def create_user():
    user = user_service.create_user(request.get_json(), has_admin_token())
    return jsonify(user.to_dict()), 201


def update_user(user_id):
    user = user_service.update_user(user_id, request.get_json, has_admin_token())
    return jsonify(user.to_dict()), 200


def delete_user(user_id):
    user_service.delete_user(user_id)
    return jsonify({'message': 'Usuário deletado com sucesso'}), 200


def get_user_tasks(user_id):
    return jsonify([task.to_user_task_dict() for task in user_service.get_user_tasks(user_id)]), 200
