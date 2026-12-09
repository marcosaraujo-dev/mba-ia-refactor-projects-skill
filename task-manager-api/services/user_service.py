"""Regras de usuários: cadastro, atualização, exclusão e listagens."""
import logging

from database import db
from models.task import Task
from models.user import User
from services.transaction import transaction
from utils.constants import PASSWORD_MIN_LENGTH, PRIVILEGED_ROLES, ROLE_USER, USER_ROLES
from utils.errors import ConflictError, ForbiddenError, NotFoundError, ValidationError
from utils.validators import validate_email_format

logger = logging.getLogger(__name__)


class UserService:
    def get(self, user_id):
        user = db.session.get(User, user_id)
        if not user:
            raise NotFoundError('Usuário não encontrado')
        return user

    def list_users(self):
        users = db.session.execute(db.select(User).order_by(User.id)).scalars().all()
        task_counts = Task.count_grouped_by(Task.user_id)
        result = []
        for user in users:
            data = user.to_dict()
            data['task_count'] = task_counts.get(user.id, 0)
            result.append(data)
        return result

    def detail(self, user):
        data = user.to_dict()
        data['tasks'] = [task.to_dict() for task in self._tasks_of(user.id)]
        return data

    def list_tasks(self, user):
        return [task.to_summary_dict() for task in self._tasks_of(user.id)]

    def create(self, data, can_assign_privileged_role):
        name, email, password = data.get('name'), data.get('email'), data.get('password')
        role = data.get('role', ROLE_USER)

        self._validate_new_credentials(name, email, password)
        if db.session.execute(db.select(User).filter_by(email=email)).scalars().first():
            raise ConflictError('Email já cadastrado')
        if role not in USER_ROLES:
            raise ValidationError('Role inválido')
        if role in PRIVILEGED_ROLES and not can_assign_privileged_role:
            raise ForbiddenError()

        user = User(name=name, email=email, role=role)
        user.set_password(password)
        with transaction('Erro ao criar usuário'):
            db.session.add(user)
        logger.info('usuário criado: %s', user.id)
        return user

    def update(self, user, data, privileged):
        with transaction('Erro ao atualizar'):
            self._apply_profile_changes(user, data)
            if 'role' in data:
                self._change_role(user, data['role'], privileged)
            if 'active' in data:
                self._change_active(user, data['active'], privileged)
        return user

    def delete(self, user):
        user_id = user.id
        with transaction('Erro ao deletar'):
            db.session.execute(db.delete(Task).where(Task.user_id == user_id))
            db.session.delete(user)
        logger.info('usuário deletado: %s', user_id)

    # ---- privados ----

    def _tasks_of(self, user_id):
        return db.session.execute(
            db.select(Task).filter_by(user_id=user_id).order_by(Task.id)
        ).scalars().all()

    def _validate_new_credentials(self, name, email, password):
        if not name:
            raise ValidationError('Nome é obrigatório')
        if not email:
            raise ValidationError('Email é obrigatório')
        if not password:
            raise ValidationError('Senha é obrigatória')
        if not isinstance(name, str):
            raise ValidationError('Nome inválido')
        validate_email_format(email)
        if not isinstance(password, str):
            raise ValidationError('Senha inválida')
        if len(password) < PASSWORD_MIN_LENGTH:
            raise ValidationError('Senha deve ter no mínimo 4 caracteres')

    def _apply_profile_changes(self, user, data):
        if 'name' in data:
            if not isinstance(data['name'], str):
                raise ValidationError('Nome inválido')
            user.name = data['name']
        if 'email' in data:
            self._change_email(user, data['email'])
        if 'password' in data:
            if not isinstance(data['password'], str):
                raise ValidationError('Senha inválida')
            if len(data['password']) < PASSWORD_MIN_LENGTH:
                raise ValidationError('Senha muito curta')
            user.set_password(data['password'])

    def _change_email(self, user, email):
        validate_email_format(email)
        existing = db.session.execute(db.select(User).filter_by(email=email)).scalars().first()
        if existing and existing.id != user.id:
            raise ConflictError('Email já cadastrado')
        user.email = email

    def _change_role(self, user, role, privileged):
        if role not in USER_ROLES:
            raise ValidationError('Role inválido')
        if not privileged:
            raise ForbiddenError()
        user.role = role

    def _change_active(self, user, active, privileged):
        if not isinstance(active, bool):
            raise ValidationError('Campo active inválido')
        if not privileged:
            raise ForbiddenError()
        user.active = active
