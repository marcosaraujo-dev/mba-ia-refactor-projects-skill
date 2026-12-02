from sqlalchemy.orm import joinedload

from database import db
from utils.clock import utcnow
from utils.constants import CLOSED_STATUSES, DEFAULT_PRIORITY, STATUS_DONE, STATUS_PENDING


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    # Consultas

    @classmethod
    def find_by_id(cls, task_id):
        return db.session.get(cls, task_id)

    @classmethod
    def list_all(cls):
        return cls.query.all()

    @classmethod
    def list_with_relations(cls):
        return cls.query.options(joinedload(cls.user), joinedload(cls.category)).all()

    @classmethod
    def list_by_user(cls, user_id):
        return cls.query.filter_by(user_id=user_id).all()

    @classmethod
    def list_with_due_date(cls):
        return cls.query.filter(cls.due_date.isnot(None)).all()

    @classmethod
    def search(cls, text=None, status=None, priority=None, user_id=None):
        query = cls.query
        if text:
            query = query.filter(db.or_(cls.title.like(f'%{text}%'), cls.description.like(f'%{text}%')))
        if status:
            query = query.filter(cls.status == status)
        if priority is not None:
            query = query.filter(cls.priority == priority)
        if user_id is not None:
            query = query.filter(cls.user_id == user_id)
        return query.all()

    @classmethod
    def count(cls):
        return cls.query.count()

    @classmethod
    def count_created_since(cls, moment):
        return cls.query.filter(cls.created_at >= moment).count()

    @classmethod
    def count_completed_since(cls, moment):
        return cls.query.filter(cls.status == STATUS_DONE, cls.updated_at >= moment).count()

    @classmethod
    def count_grouped_by(cls, *columns):
        """Contagem agregada: {valor (ou tupla de valores): quantidade}."""
        rows = db.session.execute(db.select(*columns, db.func.count(cls.id)).group_by(*columns))
        return {(row[0] if len(columns) == 1 else tuple(row[:-1])): row[-1] for row in rows}

    # Regras e serialização

    def is_overdue(self, now=None):
        if not self.due_date:
            return False
        return self.due_date < (now or utcnow()) and self.status not in CLOSED_STATUSES

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'user_id': self.user_id,
            'category_id': self.category_id,
            'created_at': str(self.created_at),
            'updated_at': str(self.updated_at),
            'due_date': str(self.due_date) if self.due_date else None,
            'tags': self.tags.split(',') if self.tags else [],
        }

    def to_detail_dict(self):
        return dict(self.to_dict(), overdue=self.is_overdue())

    def to_listing_dict(self):
        return dict(
            self.to_detail_dict(),
            user_name=self.user.name if self.user_id and self.user else None,
            category_name=self.category.name if self.category_id and self.category else None,
        )

    def to_user_task_dict(self):
        fields = ('id', 'title', 'description', 'status', 'priority', 'created_at', 'due_date', 'overdue')
        data = self.to_detail_dict()
        return {field: data[field] for field in fields}
