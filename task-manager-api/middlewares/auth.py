"""Guardas de acesso: autenticação por Bearer, privilégio e dono do recurso."""
import functools
import hmac

from flask import current_app, g, request

from database import db
from models.user import User
from services.auth_service import read_token
from utils.errors import ForbiddenError, UnauthorizedError

BEARER_PREFIX = 'Bearer '
ADMIN_TOKEN_HEADER = 'X-Admin-Token'


def admin_token_valid():
    """True quando o header X-Admin-Token confere (comparação em tempo constante)."""
    expected = current_app.config.get('ADMIN_TOKEN') or ''
    sent = request.headers.get(ADMIN_TOKEN_HEADER, '')
    return bool(expected) and hmac.compare_digest(sent.encode(), expected.encode())


def _user_from_bearer():
    header = request.headers.get('Authorization', '')
    if not header.startswith(BEARER_PREFIX):
        return None
    claims = read_token(current_app.config, header[len(BEARER_PREFIX):])
    user = db.session.get(User, claims['uid']) if claims else None
    return user if user and user.active else None


def current_user():
    return g.get('current_user')


def current_user_id():
    user = current_user()
    return user.id if user else None


def is_privileged():
    user = current_user()
    return admin_token_valid() or bool(user and user.is_admin())


def login_required(view):
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        g.current_user = _user_from_bearer()
        if g.current_user is None and not admin_token_valid():
            raise UnauthorizedError('Autenticação necessária')
        return view(*args, **kwargs)
    return wrapper


def privileged_required(view):
    @functools.wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if not is_privileged():
            raise ForbiddenError()
        return view(*args, **kwargs)
    return wrapper


def ensure_self_or_privileged(owner_id):
    """Recurso de um usuário: só o próprio dono ou um privilegiado."""
    if is_privileged() or current_user_id() == owner_id:
        return
    raise ForbiddenError()
