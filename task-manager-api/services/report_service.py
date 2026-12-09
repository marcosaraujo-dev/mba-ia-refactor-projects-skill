"""Relatórios agregados (consultas por grupo, sem N+1)."""
from datetime import timedelta

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.calculations import percentage
from utils.clock import utc_now
from utils.constants import (
    HIGH_PRIORITY_MAX, PRIORITY_LABELS, RECENT_DAYS, STATUS_CANCELLED, STATUS_DONE,
    STATUS_IN_PROGRESS, STATUS_PENDING,
)
from utils.errors import NotFoundError


class ReportService:
    def summary(self):
        now = utc_now()
        by_status = Task.count_grouped_by(Task.status)
        by_priority = Task.count_grouped_by(Task.priority)
        overdue_tasks = self._overdue_tasks(now)
        since = now - timedelta(days=RECENT_DAYS)

        return {
            'generated_at': str(now),
            'overview': {
                'total_tasks': sum(by_status.values()),
                'total_users': db.session.scalar(db.select(db.func.count()).select_from(User)),
                'total_categories': db.session.scalar(
                    db.select(db.func.count()).select_from(Category)),
            },
            'tasks_by_status': {
                STATUS_PENDING: by_status.get(STATUS_PENDING, 0),
                STATUS_IN_PROGRESS: by_status.get(STATUS_IN_PROGRESS, 0),
                STATUS_DONE: by_status.get(STATUS_DONE, 0),
                STATUS_CANCELLED: by_status.get(STATUS_CANCELLED, 0),
            },
            'tasks_by_priority': {
                label: by_priority.get(priority, 0) for priority, label in PRIORITY_LABELS.items()
            },
            'overdue': {
                'count': len(overdue_tasks),
                'tasks': [self._overdue_entry(task, now) for task in overdue_tasks],
            },
            'recent_activity': {
                'tasks_created_last_7_days': self._count(Task.created_at >= since),
                'tasks_completed_last_7_days': self._count(
                    db.and_(Task.status == STATUS_DONE, Task.updated_at >= since)),
            },
            'user_productivity': self._user_productivity(),
        }

    def user_report(self, user):
        tasks = db.session.execute(db.select(Task).filter_by(user_id=user.id)).scalars().all()
        now = utc_now()
        total = len(tasks)
        count = {status: sum(1 for t in tasks if t.status == status)
                 for status in (STATUS_DONE, STATUS_PENDING, STATUS_IN_PROGRESS, STATUS_CANCELLED)}
        return {
            'user': {'id': user.id, 'name': user.name, 'email': user.email},
            'statistics': {
                'total_tasks': total,
                'done': count[STATUS_DONE],
                'pending': count[STATUS_PENDING],
                'in_progress': count[STATUS_IN_PROGRESS],
                'cancelled': count[STATUS_CANCELLED],
                'overdue': sum(1 for t in tasks if t.is_overdue(now)),
                'high_priority': sum(1 for t in tasks if t.priority <= HIGH_PRIORITY_MAX),
                'completion_rate': percentage(count[STATUS_DONE], total),
            },
        }

    def get_user(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise NotFoundError('Usuário não encontrado')
        return user

    # ---- privados ----

    def _count(self, condition):
        return db.session.scalar(db.select(db.func.count()).select_from(Task).where(condition))

    def _overdue_tasks(self, now):
        query = db.select(Task).where(Task.overdue_filter(now)).order_by(Task.id)
        return db.session.execute(query).scalars().all()

    def _overdue_entry(self, task, now):
        return {
            'id': task.id,
            'title': task.title,
            'due_date': str(task.due_date),
            'days_overdue': (now - task.due_date).days,
        }

    def _user_productivity(self):
        completed = db.case((Task.status == STATUS_DONE, 1), else_=0)
        rows = db.session.execute(
            db.select(Task.user_id, db.func.count(), db.func.sum(completed))
            .where(Task.user_id.isnot(None)).group_by(Task.user_id)
        ).all()
        totals = {user_id: (total, done) for user_id, total, done in rows}
        users = db.session.execute(db.select(User).order_by(User.id)).scalars().all()
        stats = []
        for user in users:
            total, done = totals.get(user.id, (0, 0))
            stats.append({
                'user_id': user.id,
                'user_name': user.name,
                'total_tasks': total,
                'completed_tasks': done,
                'completion_rate': percentage(done, total),
            })
        return stats
