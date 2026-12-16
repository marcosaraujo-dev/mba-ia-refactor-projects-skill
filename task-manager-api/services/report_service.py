from datetime import timedelta

from sqlalchemy import case, func, select

from constants import (HIGH_PRIORITY_LIMIT, PRIORITY_LABELS, RECENT_DAYS, STATUS_CANCELLED, STATUS_DONE,
                       STATUS_IN_PROGRESS, STATUS_PENDING)
from exceptions import NotFoundError
from models.category import Category
from models.task import Task
from models.user import User
from utils.clock import utc_now
from utils.stats import completion_rate


class ReportService:
    def __init__(self, session):
        self.session = session

    def summary(self):
        now = utc_now()
        status_counts = self._count_by(Task.status)
        priority_counts = self._count_by(Task.priority)
        overdue = self._overdue_tasks(now)
        week_ago = now - timedelta(days=RECENT_DAYS)
        return {
            'generated_at': str(now),
            'overview': {
                'total_tasks': sum(status_counts.values()),
                'total_users': self._count(User),
                'total_categories': self._count(Category),
            },
            'tasks_by_status': {
                STATUS_PENDING: status_counts.get(STATUS_PENDING, 0),
                STATUS_IN_PROGRESS: status_counts.get(STATUS_IN_PROGRESS, 0),
                STATUS_DONE: status_counts.get(STATUS_DONE, 0),
                STATUS_CANCELLED: status_counts.get(STATUS_CANCELLED, 0),
            },
            'tasks_by_priority': {label: priority_counts.get(level, 0) for level, label in PRIORITY_LABELS.items()},
            'overdue': {
                'count': len(overdue),
                'tasks': [{'id': task.id, 'title': task.title, 'due_date': str(task.due_date),
                           'days_overdue': (now - task.due_date).days} for task in overdue],
            },
            'recent_activity': {
                'tasks_created_last_7_days': self._count_where(Task.created_at >= week_ago),
                'tasks_completed_last_7_days': self._count_where(
                    Task.status == STATUS_DONE, Task.updated_at >= week_ago),
            },
            'user_productivity': self._user_productivity(),
        }

    def user_report(self, user):
        tasks = self.session.execute(select(Task).where(Task.user_id == user.id)).scalars().all()
        now = utc_now()
        total = len(tasks)
        done = sum(1 for task in tasks if task.status == STATUS_DONE)
        return {
            'user': {'id': user.id, 'name': user.name, 'email': user.email},
            'statistics': {
                'total_tasks': total,
                'done': done,
                'pending': sum(1 for task in tasks if task.status == STATUS_PENDING),
                'in_progress': sum(1 for task in tasks if task.status == STATUS_IN_PROGRESS),
                'cancelled': sum(1 for task in tasks if task.status == STATUS_CANCELLED),
                'overdue': sum(1 for task in tasks if task.is_overdue(now)),
                'high_priority': sum(1 for task in tasks
                                     if task.priority is not None and task.priority <= HIGH_PRIORITY_LIMIT),
                'completion_rate': completion_rate(done, total),
            },
        }

    def get_user(self, user_id):
        user = self.session.get(User, user_id)
        if not user:
            raise NotFoundError('Usuário não encontrado')
        return user

    def _user_productivity(self):
        completed = func.sum(case((Task.status == STATUS_DONE, 1), else_=0))
        rows = self.session.execute(
            select(Task.user_id, func.count(), completed).group_by(Task.user_id)).all()
        totals = {user_id: (total, int(done or 0)) for user_id, total, done in rows}
        users = self.session.execute(select(User).order_by(User.id)).scalars().all()
        stats = []
        for user in users:
            total, done = totals.get(user.id, (0, 0))
            stats.append({
                'user_id': user.id,
                'user_name': user.name,
                'total_tasks': total,
                'completed_tasks': done,
                'completion_rate': completion_rate(done, total),
            })
        return stats

    def _overdue_tasks(self, now):
        query = select(Task).where(Task.due_date.is_not(None)).order_by(Task.id)
        return [task for task in self.session.execute(query).scalars().all() if task.is_overdue(now)]

    def _count_by(self, column):
        return dict(self.session.execute(select(column, func.count()).group_by(column)).all())

    def _count(self, model):
        return self.session.execute(select(func.count()).select_from(model)).scalar_one()

    def _count_where(self, *conditions):
        return self.session.execute(select(func.count()).select_from(Task).where(*conditions)).scalar_one()
