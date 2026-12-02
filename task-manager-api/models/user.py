import hashlib
import hmac
import re

from werkzeug.security import check_password_hash, generate_password_hash

from database import db
from utils.clock import utcnow
from utils.constants import ROLE_USER

LEGACY_MD5_PATTERN = re.compile(r'^[0-9a-f]{32}$')


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    @classmethod
    def find_by_id(cls, user_id):
        return db.session.get(cls, user_id)

    @classmethod
    def find_by_email(cls, email):
        return cls.query.filter_by(email=email).first()

    @classmethod
    def list_all(cls):
        return cls.query.all()

    @classmethod
    def count(cls):
        return cls.query.count()

    def to_dict(self):
        """Campos públicos; a senha nunca é serializada."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at),
        }

    def set_password(self, raw_password):
        self.password = generate_password_hash(raw_password)

    def has_legacy_password(self):
        return bool(LEGACY_MD5_PATTERN.match(self.password or ''))

    def check_password(self, raw_password):
        if self.has_legacy_password():
            # Somente para verificar hashes antigos, regravados no próximo login.
            digest = hashlib.md5(raw_password.encode()).hexdigest()
            return hmac.compare_digest(self.password, digest)
        return check_password_hash(self.password, raw_password)
