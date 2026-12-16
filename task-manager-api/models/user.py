import hashlib
import hmac

from werkzeug.security import check_password_hash, generate_password_hash

from constants import PRIVILEGED_ROLES, ROLE_ADMIN, ROLE_USER
from database import db
from utils.clock import utc_now

CURRENT_HASH_PREFIXES = ('scrypt:', 'pbkdf2:')


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), default=ROLE_USER)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=utc_now)

    def to_dict(self):
        """Lista fechada de campos: senha e hash nunca saem."""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'active': self.active,
            'created_at': str(self.created_at),
        }

    def set_password(self, pwd):
        self.password = generate_password_hash(pwd)

    def check_password(self, pwd):
        if self.uses_legacy_hash():
            return hmac.compare_digest(self.password, self._legacy_digest(pwd))
        return check_password_hash(self.password, pwd)

    def uses_legacy_hash(self):
        """Hash MD5 de bancos criados antes da migração; só é aceito para o login regravá-lo."""
        return not self.password.startswith(CURRENT_HASH_PREFIXES)

    @staticmethod
    def _legacy_digest(pwd):
        return hashlib.md5(pwd.encode()).hexdigest()

    def is_admin(self):
        return self.role == ROLE_ADMIN

    def is_privileged(self):
        return self.role in PRIVILEGED_ROLES
