"""Validação única por campo, compartilhada entre criar e atualizar."""
import re
from datetime import datetime

from utils.constants import (
    DATE_FORMAT, EMAIL_PATTERN, PRIORITY_MAX, PRIORITY_MIN, TASK_STATUSES,
    TITLE_MAX_LENGTH, TITLE_MIN_LENGTH,
)
from utils.errors import ValidationError


def validate_title(title):
    if not isinstance(title, str):
        raise ValidationError('Título inválido')
    if len(title) < TITLE_MIN_LENGTH:
        raise ValidationError('Título muito curto')
    if len(title) > TITLE_MAX_LENGTH:
        raise ValidationError('Título muito longo')
    return title


def validate_status(status):
    if status not in TASK_STATUSES:
        raise ValidationError('Status inválido')
    return status


def validate_priority(priority):
    is_number = isinstance(priority, (int, float)) and not isinstance(priority, bool)
    if not is_number or priority < PRIORITY_MIN or priority > PRIORITY_MAX:
        raise ValidationError('Prioridade deve ser entre 1 e 5')
    return priority


def parse_due_date(value, error_message):
    try:
        return datetime.strptime(value, DATE_FORMAT)
    except (ValueError, TypeError):
        raise ValidationError(error_message)


def normalize_tags(tags):
    if isinstance(tags, list):
        return ','.join(str(tag) for tag in tags)
    return tags


def validate_email_format(email):
    if not isinstance(email, str) or not re.match(EMAIL_PATTERN, email):
        raise ValidationError('Email inválido')
    return email


def as_entity_id(value):
    """Converte o id recebido do cliente em int; None se não for um id válido."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().isdigit():
        return int(value)
    return None
