"""Validação de tarefas, compartilhada entre criar, atualizar e buscar."""
from datetime import datetime

from constants import (DEFAULT_PRIORITY, DUE_DATE_FORMAT, MAX_PRIORITY, MAX_TITLE_LENGTH, MIN_PRIORITY,
                       MIN_TITLE_LENGTH, STATUS_PENDING, TASK_STATUSES)
from exceptions import ValidationError

PRIORITY_RANGE_MESSAGE = 'Prioridade deve ser entre 1 e 5'


def validate_title(title):
    if not isinstance(title, str):
        raise ValidationError('Título inválido')
    if len(title) < MIN_TITLE_LENGTH:
        raise ValidationError('Título muito curto')
    if len(title) > MAX_TITLE_LENGTH:
        raise ValidationError('Título muito longo')
    return title


def validate_description(description):
    if description is not None and not isinstance(description, str):
        raise ValidationError('Descrição inválida')
    return description


def validate_status(status):
    if status not in TASK_STATUSES:
        raise ValidationError('Status inválido')
    return status


def validate_priority(priority):
    is_number = isinstance(priority, int) and not isinstance(priority, bool)
    if not is_number or priority < MIN_PRIORITY or priority > MAX_PRIORITY:
        raise ValidationError(PRIORITY_RANGE_MESSAGE)
    return priority


def parse_due_date(value, message):
    try:
        return datetime.strptime(value, DUE_DATE_FORMAT)
    except (TypeError, ValueError) as error:
        raise ValidationError(message) from error


def normalize_tags(tags):
    if isinstance(tags, list):
        if not all(isinstance(tag, str) for tag in tags):
            raise ValidationError('Tags inválidas')
        return ','.join(tags)
    if tags is None or isinstance(tags, str):
        return tags
    raise ValidationError('Tags inválidas')


def validate_create(data):
    """Checagens que não dependem do banco, na ordem original."""
    if not data:
        raise ValidationError('Dados inválidos')
    title = data.get('title')
    if not title:
        raise ValidationError('Título é obrigatório')
    validate_title(title)
    description = validate_description(data.get('description', ''))
    status = validate_status(data.get('status', STATUS_PENDING))
    priority = validate_priority(data.get('priority', DEFAULT_PRIORITY))
    return {
        'title': title,
        'description': description,
        'status': status,
        'priority': priority,
        'user_id': data.get('user_id') or None,
        'category_id': data.get('category_id') or None,
        'due_date': data.get('due_date'),
        'tags': data.get('tags'),
    }


def parse_search_filters(args):
    filters = {'q': args.get('q', ''), 'status': args.get('status', ''), 'priority': None, 'user_id': None}
    priority = args.get('priority', '')
    if priority:
        filters['priority'] = _to_int(priority, 'Prioridade inválida')
    user_id = args.get('user_id', '')
    if user_id:
        filters['user_id'] = _to_int(user_id, 'Usuário inválido')
    return filters


def _to_int(value, message):
    try:
        return int(value)
    except ValueError as error:
        raise ValidationError(message) from error
