"""Validação de entrada, compartilhada entre criação e atualização."""
import re
from datetime import datetime

from utils import constants
from utils.errors import ValidationError

EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+$')
INVALID_DATA = 'Dados inválidos'


def require_content(data):
    if not data:
        raise ValidationError(INVALID_DATA)


def require_body(data):
    """Corpo obrigatório de criação: objeto JSON não vazio."""
    if not data or not isinstance(data, dict):
        raise ValidationError(INVALID_DATA)
    return data


def update_body(data, fields):
    """Corpo de atualização. Texto ou lista sem nenhum campo conhecido não altera nada."""
    if isinstance(data, dict):
        return data
    if isinstance(data, (str, list)) and not any(field in data for field in fields):
        return {}
    raise ValidationError(INVALID_DATA)


def required(value, message):
    if not value:
        raise ValidationError(message)
    return value


def scalar(value, message):
    """Aceita o que cabe em uma coluna; rejeita objetos e listas."""
    if isinstance(value, (dict, list)):
        raise ValidationError(message)
    return value


def required_name(value):
    if value is None or value == '':
        raise ValidationError('Nome é obrigatório')
    return scalar(value, 'Nome inválido')


def _sized_text(value, minimum, short_message, invalid_message):
    if not isinstance(value, (str, list, dict)):
        raise ValidationError(invalid_message)
    if len(value) < minimum:
        raise ValidationError(short_message)
    return value


def task_title(value):
    if value is None:
        raise ValidationError('Título é obrigatório')
    _sized_text(value, constants.MIN_TITLE_LENGTH, 'Título muito curto', 'Título inválido')
    if len(value) > constants.MAX_TITLE_LENGTH:
        raise ValidationError('Título muito longo')
    if not isinstance(value, str):
        raise ValidationError('Título inválido')
    return value


def task_status(value):
    if value not in constants.VALID_STATUSES:
        raise ValidationError('Status inválido')
    return value


def task_priority(value):
    message = 'Prioridade deve ser entre 1 e 5'
    if not isinstance(value, (int, float)):
        raise ValidationError(message)
    if value < constants.MIN_PRIORITY or value > constants.MAX_PRIORITY or value % 1 != 0:
        raise ValidationError(message)
    return value


def task_due_date(value, message):
    if not isinstance(value, str):
        raise ValidationError(message)
    try:
        return datetime.strptime(value, constants.DATE_INPUT_FORMAT)
    except ValueError:
        raise ValidationError(message) from None


def task_tags(value):
    message = 'Tags inválidas'
    if isinstance(value, list):
        if not all(isinstance(tag, str) for tag in value):
            raise ValidationError(message)
        return ','.join(value)
    if isinstance(value, dict):
        raise ValidationError(message)
    return value


def is_reference(value):
    """Formato aceitável de uma chave estrangeira informada pelo cliente."""
    return isinstance(value, (str, int, float)) and bool(value)


def query_int(value, message):
    try:
        return int(value)
    except ValueError:
        raise ValidationError(message) from None


def email(value):
    if not isinstance(value, str) or not EMAIL_PATTERN.match(value):
        raise ValidationError('Email inválido')
    return value


def password(value, short_message):
    _sized_text(value, constants.MIN_PASSWORD_LENGTH, short_message, 'Senha inválida')
    if not isinstance(value, str):
        raise ValidationError('Senha inválida')
    return value


def role(value):
    if value not in constants.VALID_ROLES:
        raise ValidationError('Role inválido')
    return value


def active_flag(value):
    if value not in (None, True, False):
        raise ValidationError('Valor inválido para active')
    return value
