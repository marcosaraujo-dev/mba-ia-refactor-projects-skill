import logging

from sqlalchemy import func, or_, select
from sqlalchemy.orm import joinedload

from constants import STATUS_CANCELLED, STATUS_DONE, STATUS_IN_PROGRESS, STATUS_PENDING
from exceptions import NotFoundError
from models.category import Category
from models.task import Task
from models.user import User
from services.persistence import commit_or_fail
from utils.clock import utc_now
from utils.stats import completion_rate
from validators import task_validator

logger = logging.getLogger(__name__)


class TaskService:
    def __init__(self, session):
        self.session = session

    def list_all(self):
        query = select(Task).options(joinedload(Task.user), joinedload(Task.category)).order_by(Task.id)
        return self.session.execute(query).scalars().all()

    def get(self, task_id):
        task = self.session.get(Task, task_id)
        if not task:
            raise NotFoundError('Task não encontrada')
        return task

    def search(self, filters):
        query = select(Task).order_by(Task.id)
        if filters['q']:
            pattern = f"%{filters['q']}%"
            query = query.where(or_(Task.title.like(pattern), Task.description.like(pattern)))
        if filters['status']:
            query = query.where(Task.status == filters['status'])
        if filters['priority'] is not None:
            query = query.where(Task.priority == filters['priority'])
        if filters['user_id'] is not None:
            query = query.where(Task.user_id == filters['user_id'])
        return self.session.execute(query).scalars().all()

    def create(self, payload):
        self._ensure_user_exists(payload['user_id'])
        self._ensure_category_exists(payload['category_id'])
        task = Task(title=payload['title'], description=payload['description'], status=payload['status'],
                    priority=payload['priority'], user_id=payload['user_id'], category_id=payload['category_id'])
        if payload['due_date']:
            task.due_date = task_validator.parse_due_date(
                payload['due_date'], 'Formato de data inválido. Use YYYY-MM-DD')
        if payload['tags']:
            task.tags = task_validator.normalize_tags(payload['tags'])
        self.session.add(task)
        commit_or_fail(self.session, 'Erro ao criar task')
        logger.info('Task criada: %s - %s', task.id, task.title)
        return task

    def update(self, task, data):
        changes = self._collect_changes(data)
        for field, value in changes.items():
            setattr(task, field, value)
        task.updated_at = utc_now()
        commit_or_fail(self.session, 'Erro ao atualizar')
        logger.info('Task atualizada: %s', task.id)
        return task

    def delete(self, task):
        self.session.delete(task)
        commit_or_fail(self.session, 'Erro ao deletar')
        logger.info('Task deletada: %s', task.id)

    def stats(self):
        counts = self._count_by(Task.status)
        total = sum(counts.values())
        done = counts.get(STATUS_DONE, 0)
        return {
            'total': total,
            'pending': counts.get(STATUS_PENDING, 0),
            'in_progress': counts.get(STATUS_IN_PROGRESS, 0),
            'done': done,
            'cancelled': counts.get(STATUS_CANCELLED, 0),
            'overdue': self._overdue_count(),
            'completion_rate': completion_rate(done, total),
        }

    def _collect_changes(self, data):
        """Valida na ordem original e só devolve os campos presentes no corpo."""
        changes = {}
        if 'title' in data:
            changes['title'] = task_validator.validate_title(data['title'])
        if 'description' in data:
            changes['description'] = task_validator.validate_description(data['description'])
        if 'status' in data:
            changes['status'] = task_validator.validate_status(data['status'])
        if 'priority' in data:
            changes['priority'] = task_validator.validate_priority(data['priority'])
        if 'user_id' in data:
            changes['user_id'] = data['user_id'] or None
            self._ensure_user_exists(changes['user_id'])
        if 'category_id' in data:
            changes['category_id'] = data['category_id'] or None
            self._ensure_category_exists(changes['category_id'])
        if 'due_date' in data:
            changes['due_date'] = self._parse_optional_date(data['due_date'])
        if 'tags' in data:
            changes['tags'] = task_validator.normalize_tags(data['tags'])
        return changes

    @staticmethod
    def _parse_optional_date(value):
        if not value:
            return None
        return task_validator.parse_due_date(value, 'Formato de data inválido')

    def _ensure_user_exists(self, user_id):
        if user_id is not None and not self._exists(User, user_id):
            raise NotFoundError('Usuário não encontrado')

    def _ensure_category_exists(self, category_id):
        if category_id is not None and not self._exists(Category, category_id):
            raise NotFoundError('Categoria não encontrada')

    def _exists(self, model, identifier):
        if not isinstance(identifier, int) or isinstance(identifier, bool):
            return False
        return self.session.get(model, identifier) is not None

    def _count_by(self, column):
        rows = self.session.execute(select(column, func.count()).group_by(column)).all()
        return {value: count for value, count in rows}

    def _overdue_count(self):
        now = utc_now()
        tasks = self.session.execute(select(Task).where(Task.due_date.is_not(None))).scalars().all()
        return sum(1 for task in tasks if task.is_overdue(now))
