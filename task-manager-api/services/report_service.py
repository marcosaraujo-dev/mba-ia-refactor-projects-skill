from datetime import timedelta

from models import Category, Task, User
from services import task_service, user_service
from utils import constants
from utils.clock import utcnow
from utils.metrics import completion_rate


def _overdue_section(now):
    overdue = [task for task in Task.list_with_due_date() if task.is_overdue(now)]
    return {
        'count': len(overdue),
        'tasks': [{
            'id': task.id,
            'title': task.title,
            'due_date': str(task.due_date),
            'days_overdue': (now - task.due_date).days,
        } for task in overdue],
    }


def _recent_activity(now):
    since = now - timedelta(days=constants.RECENT_ACTIVITY_DAYS)
    return {
        'tasks_created_last_7_days': Task.count_created_since(since),
        'tasks_completed_last_7_days': Task.count_completed_since(since),
    }


def _user_productivity():
    totals = Task.count_grouped_by(Task.user_id)
    by_user_and_status = Task.count_grouped_by(Task.user_id, Task.status)
    productivity = []
    for user in User.list_all():
        total = totals.get(user.id, 0)
        completed = by_user_and_status.get((user.id, constants.STATUS_DONE), 0)
        productivity.append({
            'user_id': user.id,
            'user_name': user.name,
            'total_tasks': total,
            'completed_tasks': completed,
            'completion_rate': completion_rate(completed, total),
        })
    return productivity


def summary():
    now = utcnow()
    by_status = Task.count_grouped_by(Task.status)
    by_priority = Task.count_grouped_by(Task.priority)
    return {
        'generated_at': str(now),
        'overview': {
            'total_tasks': Task.count(),
            'total_users': User.count(),
            'total_categories': Category.count(),
        },
        'tasks_by_status': {status: by_status.get(status, 0) for status in constants.VALID_STATUSES},
        'tasks_by_priority': {
            label: by_priority.get(priority, 0) for priority, label in constants.PRIORITY_LABELS.items()
        },
        'overdue': _overdue_section(now),
        'recent_activity': _recent_activity(now),
        'user_productivity': _user_productivity(),
    }


def user_report(user_id):
    user = user_service.get_user(user_id)
    tasks = Task.list_by_user(user_id)
    statuses = [task.status for task in tasks]
    done = statuses.count(constants.STATUS_DONE)
    return {
        'user': {'id': user.id, 'name': user.name, 'email': user.email},
        'statistics': {
            'total_tasks': len(tasks),
            'done': done,
            'pending': statuses.count(constants.STATUS_PENDING),
            'in_progress': statuses.count(constants.STATUS_IN_PROGRESS),
            'cancelled': statuses.count(constants.STATUS_CANCELLED),
            'overdue': task_service.count_overdue(tasks),
            'high_priority': sum(1 for task in tasks if task.priority <= constants.HIGH_PRIORITY_LIMIT),
            'completion_rate': completion_rate(done, len(tasks)),
        },
    }
