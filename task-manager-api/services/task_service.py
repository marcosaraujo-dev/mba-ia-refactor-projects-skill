import logging

from models import Category, Task, User
from services.transaction import unit_of_work
from utils import constants, validators
from utils.clock import utcnow
from utils.errors import NotFoundError
from utils.metrics import completion_rate

logger = logging.getLogger(__name__)

UPDATABLE_FIELDS = ('title', 'description', 'status', 'priority', 'user_id', 'category_id', 'due_date', 'tags')
INVALID_DESCRIPTION = 'Descrição inválida'


def list_tasks():
    return Task.list_with_relations()


def get_task(task_id):
    task = Task.find_by_id(task_id)
    if not task:
        raise NotFoundError('Task não encontrada')
    return task


def _ensure_reference(model, value, message):
    """None significa sem vínculo; qualquer outro valor precisa apontar para um registro."""
    if value is None:
        return
    if not validators.is_reference(value) or model.find_by_id(value) is None:
        raise NotFoundError(message)


def _ensure_user(user_id):
    _ensure_reference(User, user_id, 'Usuário não encontrado')


def _ensure_category(category_id):
    _ensure_reference(Category, category_id, 'Categoria não encontrada')


def create_task(data):
    validators.require_body(data)
    title = validators.required(data.get('title'), 'Título é obrigatório')
    fields = {
        'title': validators.task_title(title),
        'description': data.get('description', ''),
        'status': validators.task_status(data.get('status', constants.STATUS_PENDING)),
        'priority': validators.task_priority(data.get('priority', constants.DEFAULT_PRIORITY)),
        'user_id': data.get('user_id'),
        'category_id': data.get('category_id'),
    }
    _ensure_user(fields['user_id'])
    _ensure_category(fields['category_id'])
    if data.get('due_date'):
        fields['due_date'] = validators.task_due_date(
            data['due_date'], 'Formato de data inválido. Use YYYY-MM-DD')
    if data.get('tags'):
        fields['tags'] = validators.task_tags(data['tags'])
    validators.scalar(fields['description'], INVALID_DESCRIPTION)

    task = Task(**fields)
    with unit_of_work('Erro ao criar task') as session:
        session.add(task)
    logger.info('task criada: id=%s', task.id)
    return task


def _validate_changes(data):
    """Valida todos os campos antes de alterar a entidade."""
    changes = {}
    if 'title' in data:
        changes['title'] = validators.task_title(data['title'])
    if 'description' in data:
        changes['description'] = data['description']
    if 'status' in data:
        changes['status'] = validators.task_status(data['status'])
    if 'priority' in data:
        changes['priority'] = validators.task_priority(data['priority'])
    if 'user_id' in data:
        _ensure_user(data['user_id'])
        changes['user_id'] = data['user_id']
    if 'category_id' in data:
        _ensure_category(data['category_id'])
        changes['category_id'] = data['category_id']
    if 'due_date' in data:
        changes['due_date'] = (
            validators.task_due_date(data['due_date'], 'Formato de data inválido')
            if data['due_date'] else None)
    if 'tags' in data:
        changes['tags'] = validators.task_tags(data['tags'])
    if 'description' in changes:
        validators.scalar(changes['description'], INVALID_DESCRIPTION)
    return changes


def update_task(task_id, read_body):
    task = get_task(task_id)
    data = read_body()
    validators.require_content(data)
    changes = _validate_changes(validators.update_body(data, UPDATABLE_FIELDS))

    with unit_of_work('Erro ao atualizar'):
        for field, value in changes.items():
            setattr(task, field, value)
        task.updated_at = utcnow()
    logger.info('task atualizada: id=%s', task.id)
    return task


def delete_task(task_id):
    task = get_task(task_id)
    with unit_of_work('Erro ao deletar') as session:
        session.delete(task)
    logger.info('task deletada: id=%s', task_id)


def search_tasks(text, status, priority, user_id):
    return Task.search(
        text=text,
        status=status,
        priority=validators.query_int(priority, 'Prioridade inválida') if priority else None,
        user_id=validators.query_int(user_id, 'Usuário inválido') if user_id else None,
    )


def count_overdue(tasks):
    now = utcnow()
    return sum(1 for task in tasks if task.is_overdue(now))


def statistics():
    total = Task.count()
    by_status = Task.count_grouped_by(Task.status)
    stats = {'total': total}
    stats.update({status: by_status.get(status, 0) for status in constants.VALID_STATUSES})
    stats['overdue'] = count_overdue(Task.list_with_due_date())
    stats['completion_rate'] = completion_rate(stats[constants.STATUS_DONE], total)
    return stats
