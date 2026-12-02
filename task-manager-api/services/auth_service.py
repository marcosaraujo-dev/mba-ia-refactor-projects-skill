from models import User
from services.transaction import unit_of_work
from utils import validators
from utils.errors import ForbiddenError, UnauthorizedError, ValidationError

INVALID_CREDENTIALS = 'Credenciais inválidas'


def authenticate(data):
    validators.require_body(data)
    email = data.get('email')
    password = data.get('password')
    if not email or not password:
        raise ValidationError('Email e senha são obrigatórios')
    if not isinstance(email, str) or not isinstance(password, str):
        raise UnauthorizedError(INVALID_CREDENTIALS)

    user = User.find_by_email(email)
    if not user or not user.check_password(password):
        raise UnauthorizedError(INVALID_CREDENTIALS)
    if not user.active:
        raise ForbiddenError('Usuário inativo')

    if user.has_legacy_password():
        with unit_of_work('Erro interno'):
            user.set_password(password)
    return user
