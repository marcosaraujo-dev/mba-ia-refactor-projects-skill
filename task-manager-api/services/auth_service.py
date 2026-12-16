from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy import select

from exceptions import ForbiddenError, UnauthorizedError
from models.user import User
from services.persistence import commit_or_fail

TOKEN_SALT = 'auth'


class AuthService:
    def __init__(self, session, settings):
        self.session = session
        self.settings = settings
        self.serializer = URLSafeTimedSerializer(settings.secret_key, salt=TOKEN_SALT)

    def issue_token(self, user):
        return self.serializer.dumps({'uid': user.id, 'role': user.role})

    def read_token(self, token):
        try:
            return self.serializer.loads(token, max_age=self.settings.token_ttl)
        except (BadSignature, SignatureExpired):
            return None

    def authenticate(self, email, password):
        user = self.session.execute(select(User).filter_by(email=email)).scalars().first()
        if not user or not user.check_password(password):
            raise UnauthorizedError('Credenciais inválidas')
        if not user.active:
            raise ForbiddenError('Usuário inativo')
        if user.uses_legacy_hash():
            user.set_password(password)
            commit_or_fail(self.session, 'Erro ao atualizar credenciais')
        return user

    def find_active_user(self, user_id):
        user = self.session.get(User, user_id)
        return user if user and user.active else None
