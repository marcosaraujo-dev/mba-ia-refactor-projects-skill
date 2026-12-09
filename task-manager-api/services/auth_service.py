"""Login e emissão/leitura de tokens assinados com expiração."""
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from database import db
from models.user import User
from services.transaction import transaction
from utils.errors import ForbiddenError, UnauthorizedError, ValidationError

TOKEN_SALT = 'auth'


def _serializer(config):
    return URLSafeTimedSerializer(config['SECRET_KEY'], salt=TOKEN_SALT)


def issue_token(config, user):
    return _serializer(config).dumps({'uid': user.id, 'role': user.role})


def read_token(config, token):
    try:
        return _serializer(config).loads(token, max_age=config['TOKEN_TTL'])
    except (BadSignature, SignatureExpired):
        return None


class AuthService:
    def __init__(self, config):
        self.config = config

    def login(self, email, password):
        if not email or not password:
            raise ValidationError('Email e senha são obrigatórios')

        user = None
        if isinstance(email, str) and isinstance(password, str):
            user = db.session.execute(db.select(User).filter_by(email=email)).scalars().first()
        if not user or not user.check_password(password):
            raise UnauthorizedError('Credenciais inválidas')
        if not user.active:
            raise ForbiddenError('Usuário inativo')

        self._upgrade_legacy_hash(user, password)
        return {
            'message': 'Login realizado com sucesso',
            'user': user.to_dict(),
            'token': issue_token(self.config, user),
        }

    def _upgrade_legacy_hash(self, user, password):
        if not user.uses_legacy_hash():
            return
        with transaction('Erro ao atualizar'):
            user.set_password(password)
