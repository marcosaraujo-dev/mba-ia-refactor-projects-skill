from models import Category, Task
from services.transaction import unit_of_work
from utils import constants, validators
from utils.errors import NotFoundError

UPDATABLE_FIELDS = ('name', 'description', 'color')


def list_categories_with_task_count():
    counts = Task.count_grouped_by(Task.category_id)
    return [(category, counts.get(category.id, 0)) for category in Category.list_all()]


def get_category(category_id):
    category = Category.find_by_id(category_id)
    if not category:
        raise NotFoundError('Categoria não encontrada')
    return category


def _validate_fields(fields):
    if 'name' in fields:
        validators.required_name(fields['name'])
    if 'description' in fields:
        validators.scalar(fields['description'], 'Descrição inválida')
    if 'color' in fields:
        validators.scalar(fields['color'], 'Cor inválida')
    return fields


def create_category(data):
    validators.require_body(data)
    fields = _validate_fields({
        'name': validators.required(data.get('name'), 'Nome é obrigatório'),
        'description': data.get('description', ''),
        'color': data.get('color', constants.DEFAULT_COLOR),
    })
    category = Category(**fields)
    with unit_of_work('Erro ao criar categoria') as session:
        session.add(category)
    return category


def update_category(category_id, read_body):
    category = get_category(category_id)
    data = validators.update_body(read_body(), UPDATABLE_FIELDS)
    changes = _validate_fields({field: data[field] for field in UPDATABLE_FIELDS if field in data})
    with unit_of_work('Erro ao atualizar'):
        for field, value in changes.items():
            setattr(category, field, value)
    return category


def delete_category(category_id):
    """As tasks da categoria são mantidas e desvinculadas pelo relacionamento."""
    category = get_category(category_id)
    with unit_of_work('Erro ao deletar') as session:
        session.delete(category)
