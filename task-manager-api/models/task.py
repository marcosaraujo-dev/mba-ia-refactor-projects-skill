from database import db
from utils.clock import utc_now
from utils.constants import DEFAULT_PRIORITY, FINISHED_STATUSES, STATUS_PENDING


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(50), default=STATUS_PENDING)
    priority = db.Column(db.Integer, default=DEFAULT_PRIORITY)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=utc_now)
    updated_at = db.Column(db.DateTime, default=utc_now, onupdate=utc_now)
    due_date = db.Column(db.DateTime, nullable=True)
    tags = db.Column(db.String(500), nullable=True)

    user = db.relationship('User', backref='tasks')
    category = db.relationship('Category', backref='tasks')

    # ---- regras ----

    def is_overdue(self, now=None):
        if not self.due_date:
            return False
        return self.due_date < (now or utc_now()) and self.status not in FINISHED_STATUSES

    @staticmethod
    def overdue_filter(now):
        """Equivalente SQL de `is_overdue`, para contagens e listagens."""
        return db.and_(Task.due_date.isnot(None), Task.due_date < now,
                       Task.status.notin_(FINISHED_STATUSES))

    @classmethod
    def count_grouped_by(cls, column):
        """Contagem de tasks agrupada por coluna, em uma única consulta."""
        rows = db.session.execute(db.select(column, db.func.count()).group_by(column)).all()
        return {key: total for key, total in rows}

    # ---- serialização ----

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

    def to_dict_with_overdue(self):
        data = self.to_dict()
        data['overdue'] = self.is_overdue()
        return data

    def to_list_dict(self):
        data = self.to_dict_with_overdue()
        data['user_name'] = self.user.name if self.user else None
        data['category_name'] = self.category.name if self.category else None
        return data

    def to_summary_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'created_at': str(self.created_at),
            'due_date': str(self.due_date) if self.due_date else None,
            'overdue': self.is_overdue(),
        }
