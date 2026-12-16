import logging

from sqlalchemy import delete, func, select

from exceptions import NotFoundError
from models.task import Task
from models.user import User
from services.persistence import commit_or_fail
from validators.user_validator import EMAIL_TAKEN_MESSAGE

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, session):
        self.session = session

    def list_with_task_counts(self):
        users = self.session.execute(select(User).order_by(User.id)).scalars().all()
        counts = dict(self.session.execute(select(Task.user_id, func.count()).group_by(Task.user_id)).all())
        result = []
        for user in users:
            item = user.to_dict()
            item['task_count'] = counts.get(user.id, 0)
            result.append(item)
        return result

    def get(self, user_id):
        user = self.session.get(User, user_id)
        if not user:
            raise NotFoundError('Usuário não encontrado')
        return user

    def tasks_of(self, user_id):
        return self.session.execute(select(Task).where(Task.user_id == user_id).order_by(Task.id)).scalars().all()

    def is_email_taken(self, email, ignore_user_id=None):
        existing = self.session.execute(select(User).filter_by(email=email)).scalars().first()
        return existing is not None and existing.id != ignore_user_id

    def create(self, payload):
        user = User(name=payload['name'], email=payload['email'], role=payload['role'])
        user.set_password(payload['password'])
        self.session.add(user)
        commit_or_fail(self.session, 'Erro ao criar usuário', conflict_message=EMAIL_TAKEN_MESSAGE)
        logger.info('Usuário criado: %s - %s', user.id, user.name)
        return user

    def update(self, user, changes):
        for field, value in changes.items():
            if field == 'password':
                user.set_password(value)
            else:
                setattr(user, field, value)
        commit_or_fail(self.session, 'Erro ao atualizar', conflict_message=EMAIL_TAKEN_MESSAGE)
        return user

    def delete(self, user):
        """Remove as tarefas do usuário e o próprio usuário em uma única transação."""
        self.session.execute(delete(Task).where(Task.user_id == user.id))
        self.session.delete(user)
        commit_or_fail(self.session, 'Erro ao deletar')
        logger.info('Usuário deletado: %s', user.id)
