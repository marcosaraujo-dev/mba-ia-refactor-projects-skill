from constants import DEFAULT_CATEGORY_COLOR
from exceptions import ValidationError


def _text_or_none(value, message):
    if value is not None and not isinstance(value, str):
        raise ValidationError(message)
    return value


def validate_create(data):
    if not data:
        raise ValidationError('Dados inválidos')
    name = data.get('name')
    if not name:
        raise ValidationError('Nome é obrigatório')
    if not isinstance(name, str):
        raise ValidationError('Nome inválido')
    return {
        'name': name,
        'description': _text_or_none(data.get('description', ''), 'Descrição inválida'),
        'color': _text_or_none(data.get('color', DEFAULT_CATEGORY_COLOR), 'Cor inválida'),
    }


def validate_update(data):
    """Corpo `{}` é aceito (nada a alterar); corpo ausente ou não-objeto, não."""
    if not isinstance(data, dict):
        raise ValidationError('Dados inválidos')
    changes = {}
    if 'name' in data:
        if not isinstance(data['name'], str):
            raise ValidationError('Nome inválido')
        changes['name'] = data['name']
    if 'description' in data:
        changes['description'] = _text_or_none(data['description'], 'Descrição inválida')
    if 'color' in data:
        changes['color'] = _text_or_none(data['color'], 'Cor inválida')
    return changes
