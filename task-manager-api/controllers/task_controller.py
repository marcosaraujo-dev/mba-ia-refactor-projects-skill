from flask import jsonify, request

from services import task_service


def list_tasks():
    return jsonify([task.to_listing_dict() for task in task_service.list_tasks()]), 200


def get_task(task_id):
    return jsonify(task_service.get_task(task_id).to_detail_dict()), 200


def create_task():
    return jsonify(task_service.create_task(request.get_json()).to_dict()), 201


def update_task(task_id):
    return jsonify(task_service.update_task(task_id, request.get_json).to_dict()), 200


def delete_task(task_id):
    task_service.delete_task(task_id)
    return jsonify({'message': 'Task deletada com sucesso'}), 200


def search_tasks():
    tasks = task_service.search_tasks(
        text=request.args.get('q', ''),
        status=request.args.get('status', ''),
        priority=request.args.get('priority', ''),
        user_id=request.args.get('user_id', ''),
    )
    return jsonify([task.to_dict() for task in tasks]), 200


def task_stats():
    return jsonify(task_service.statistics()), 200
