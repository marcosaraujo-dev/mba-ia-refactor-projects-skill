import logging

from sqlalchemy import func, select, update

from exceptions import NotFoundError
from models.category import Category
from models.task import Task
from services.persistence import commit_or_fail

logger = logging.getLogger(__name__)


class CategoryService:
    def __init__(self, session):
        self.session = session

    def list_with_task_counts(self):
        categories = self.session.execute(select(Category).order_by(Category.id)).scalars().all()
        counts = dict(self.session.execute(
            select(Task.category_id, func.count()).group_by(Task.category_id)).all())
        result = []
        for category in categories:
            item = category.to_dict()
            item['task_count'] = counts.get(category.id, 0)
            result.append(item)
        return result

    def get(self, category_id):
        category = self.session.get(Category, category_id)
        if not category:
            raise NotFoundError('Categoria não encontrada')
        return category

    def create(self, payload):
        category = Category(name=payload['name'], description=payload['description'], color=payload['color'])
        self.session.add(category)
        commit_or_fail(self.session, 'Erro ao criar categoria')
        return category

    def update(self, category, changes):
        for field, value in changes.items():
            setattr(category, field, value)
        commit_or_fail(self.session, 'Erro ao atualizar')
        return category

    def delete(self, category):
        """Desvincula as tarefas e exclui a categoria na mesma transação."""
        self.session.execute(update(Task).where(Task.category_id == category.id).values(category_id=None))
        self.session.delete(category)
        commit_or_fail(self.session, 'Erro ao deletar')
        logger.info('Categoria deletada: %s', category.id)
