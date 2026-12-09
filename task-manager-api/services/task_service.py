"""Regras de tasks: CRUD, busca e estatísticas."""
import logging

from sqlalchemy.orm import joinedload

from database import db
from models.category import Category
from models.task import Task
from models.user import User
from services.transaction import transaction
from utils.calculations import percentage
from utils.clock import utc_now
from utils.constants import (
    DEFAULT_PRIORITY, STATUS_CANCELLED, STATUS_DONE, STATUS_IN_PROGRESS, STATUS_PENDING,
)
from utils.errors import ForbiddenError, NotFoundError, ValidationError
from utils.validators import (
    as_entity_id, normalize_tags, parse_due_date, validate_priority, validate_status,
    validate_title,
)

logger = logging.getLogger(__name__)


class TaskService:
    def get(self, task_id):
        task = db.session.get(Task, task_id)
        if not task:
            raise NotFoundError('Task não encontrada')
        return task

    def list_tasks(self):
        query = db.select(Task).options(joinedload(Task.user), joinedload(Task.category))
        tasks = db.session.execute(query.order_by(Task.id)).scalars().all()
        return [task.to_list_dict() for task in tasks]

    def create(self, data, actor_id, privileged):
        title = data.get('title')
        if not title:
            raise ValidationError('Título é obrigatório')
        validate_title(title)

        status = validate_status(data.get('status', STATUS_PENDING))
        priority = validate_priority(data.get('priority', DEFAULT_PRIORITY))
        user_id = self._resolve_assignee(data.get('user_id'), actor_id, privileged)
        category_id = self._resolve_category(data.get('category_id'))

        task = Task(title=title, description=data.get('description', ''), status=status,
                    priority=priority, user_id=user_id, category_id=category_id)
        if data.get('due_date'):
            task.due_date = parse_due_date(data['due_date'],
                                           'Formato de data inválido. Use YYYY-MM-DD')
        if data.get('tags'):
            task.tags = normalize_tags(data['tags'])

        with transaction('Erro ao criar task'):
            db.session.add(task)
        logger.info('task criada: %s', task.id)
        return task

    def update(self, task, data, actor_id, privileged):
        with transaction('Erro ao atualizar'):
            self._apply_changes(task, data, actor_id, privileged)
            task.updated_at = utc_now()
        logger.info('task atualizada: %s', task.id)
        return task

    def delete(self, task):
        task_id = task.id
        with transaction('Erro ao deletar'):
            db.session.delete(task)
        logger.info('task deletada: %s', task_id)

    def search(self, args):
        query = db.select(Task)
        text = args.get('q', '')
        if text:
            query = query.where(db.or_(Task.title.like(f'%{text}%'),
                                       Task.description.like(f'%{text}%')))
        if args.get('status', ''):
            query = query.where(Task.status == args['status'])
        if args.get('priority', ''):
            query = query.where(Task.priority == self._int_arg(args['priority'], 'Prioridade inválida'))
        if args.get('user_id', ''):
            query = query.where(Task.user_id == self._int_arg(args['user_id'], 'user_id inválido'))
        return [task.to_dict() for task in db.session.execute(query.order_by(Task.id)).scalars()]

    def stats(self):
        by_status = Task.count_grouped_by(Task.status)
        total = sum(by_status.values())
        done = by_status.get(STATUS_DONE, 0)
        overdue = db.session.scalar(
            db.select(db.func.count()).select_from(Task).where(Task.overdue_filter(utc_now())))
        return {
            'total': total,
            'pending': by_status.get(STATUS_PENDING, 0),
            'in_progress': by_status.get(STATUS_IN_PROGRESS, 0),
            'done': done,
            'cancelled': by_status.get(STATUS_CANCELLED, 0),
            'overdue': overdue,
            'completion_rate': percentage(done, total),
        }

    # ---- privados ----

    def _apply_changes(self, task, data, actor_id, privileged):
        if 'title' in data:
            task.title = validate_title(data['title'])
        if 'description' in data:
            task.description = data['description']
        if 'status' in data:
            task.status = validate_status(data['status'])
        if 'priority' in data:
            task.priority = validate_priority(data['priority'])
        if 'user_id' in data:
            task.user_id = self._resolve_assignee(data['user_id'], actor_id, privileged)
        if 'category_id' in data:
            task.category_id = self._resolve_category(data['category_id'])
        if 'due_date' in data:
            task.due_date = (parse_due_date(data['due_date'], 'Formato de data inválido')
                             if data['due_date'] else None)
        if 'tags' in data:
            task.tags = normalize_tags(data['tags'])

    def _resolve_assignee(self, user_id, actor_id, privileged):
        if not user_id:
            return None
        resolved_id = as_entity_id(user_id)
        if not privileged and resolved_id != actor_id:
            raise ForbiddenError()
        if resolved_id is None or not db.session.get(User, resolved_id):
            raise NotFoundError('Usuário não encontrado')
        return resolved_id

    def _resolve_category(self, category_id):
        if not category_id:
            return None
        resolved_id = as_entity_id(category_id)
        if resolved_id is None or not db.session.get(Category, resolved_id):
            raise NotFoundError('Categoria não encontrada')
        return resolved_id

    def _int_arg(self, value, error_message):
        try:
            return int(value)
        except ValueError:
            raise ValidationError(error_message)
