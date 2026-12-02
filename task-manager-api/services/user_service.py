import logging

from models import Task, User
from services.transaction import unit_of_work
from utils import constants, validators
from utils.errors import ConflictError, ForbiddenError, NotFoundError

logger = logging.getLogger(__name__)

UPDATABLE_FIELDS = ('name', 'email', 'password', 'role', 'active')


def list_users_with_task_count():
    counts = Task.count_grouped_by(Task.user_id)
    return [(user, counts.get(user.id, 0)) for user in User.list_all()]


def get_user(user_id):
    user = User.find_by_id(user_id)
    if not user:
        raise NotFoundError('Usuário não encontrado')
    return user


def get_user_tasks(user_id):
    get_user(user_id)
    return Task.list_by_user(user_id)


def _ensure_email_available(email, owner_id=None):
    existing = User.find_by_email(email)
    if existing and existing.id != owner_id:
        raise ConflictError('Email já cadastrado')


def _validate_role(role, can_assign_privileged):
    validators.role(role)
    if role in constants.PRIVILEGED_ROLES and not can_assign_privileged:
        raise ForbiddenError('Acesso negado')
    return role


def create_user(data, can_assign_privileged):
    validators.require_body(data)
    name = validators.required(data.get('name'), 'Nome é obrigatório')
    email = validators.required(data.get('email'), 'Email é obrigatório')
    password = validators.required(data.get('password'), 'Senha é obrigatória')
    validators.email(email)
    validators.password(password, 'Senha deve ter no mínimo 4 caracteres')
    _ensure_email_available(email)
    role = _validate_role(data.get('role', constants.ROLE_USER), can_assign_privileged)
    validators.required_name(name)

    user = User(name=name, email=email, role=role)
    user.set_password(password)
    with unit_of_work('Erro ao criar usuário') as session:
        session.add(user)
    logger.info('usuário criado: id=%s', user.id)
    return user


def update_user(user_id, read_body, can_assign_privileged):
    user = get_user(user_id)
    data = read_body()
    validators.require_content(data)
    data = validators.update_body(data, UPDATABLE_FIELDS)

    changes = {}
    if 'email' in data:
        changes['email'] = validators.email(data['email'])
        _ensure_email_available(changes['email'], owner_id=user_id)
    new_password = None
    if 'password' in data:
        new_password = validators.password(data['password'], 'Senha muito curta')
    if 'role' in data:
        changes['role'] = _validate_role(data['role'], can_assign_privileged)
    if 'active' in data:
        changes['active'] = validators.active_flag(data['active'])
    if 'name' in data:
        changes['name'] = validators.required_name(data['name'])

    with unit_of_work('Erro ao atualizar'):
        for field, value in changes.items():
            setattr(user, field, value)
        if new_password is not None:
            user.set_password(new_password)
    return user


def delete_user(user_id):
    """Remove o usuário e suas tasks na mesma transação."""
    user = get_user(user_id)
    with unit_of_work('Erro ao deletar') as session:
        for task in Task.list_by_user(user_id):
            session.delete(task)
        session.delete(user)
    logger.info('usuário deletado: id=%s', user_id)
