"""Regras de categorias."""
from database import db
from models.category import Category
from models.task import Task
from services.transaction import transaction
from utils.constants import DEFAULT_COLOR
from utils.errors import NotFoundError, ValidationError


class CategoryService:
    def get(self, category_id):
        category = db.session.get(Category, category_id)
        if not category:
            raise NotFoundError('Categoria não encontrada')
        return category

    def list_categories(self):
        categories = db.session.execute(db.select(Category).order_by(Category.id)).scalars().all()
        task_counts = Task.count_grouped_by(Task.category_id)
        result = []
        for category in categories:
            data = category.to_dict()
            data['task_count'] = task_counts.get(category.id, 0)
            result.append(data)
        return result

    def create(self, data):
        name = data.get('name')
        if not name:
            raise ValidationError('Nome é obrigatório')
        category = Category(name=name, description=data.get('description', ''),
                            color=data.get('color', DEFAULT_COLOR))
        with transaction('Erro ao criar categoria'):
            db.session.add(category)
        return category

    def update(self, category, data):
        with transaction('Erro ao atualizar'):
            for field in ('name', 'description', 'color'):
                if field in data:
                    setattr(category, field, data[field])
        return category

    def delete(self, category):
        """Desvincula as tasks da categoria e a remove na mesma transação."""
        with transaction('Erro ao deletar'):
            db.session.execute(
                db.update(Task).where(Task.category_id == category.id).values(category_id=None))
            db.session.delete(category)
