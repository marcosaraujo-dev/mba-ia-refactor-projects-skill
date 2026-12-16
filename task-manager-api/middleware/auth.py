"""Autenticação por token assinado e helpers de autorização (dono, papel, X-Admin-Token)."""
import functools
import hmac

from flask import current_app, g, request

from constants import PRIVILEGED_ROLES
from exceptions import ForbiddenError, UnauthorizedError

ACCESS_DENIED = 'Acesso negado'
BEARER_PREFIX = 'Bearer '


def _settings():
    return current_app.config['SETTINGS']


def _auth_service():
    return current_app.extensions['auth_service']


def login_required(view):
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        header = request.headers.get('Authorization', '')
        if not header:
            raise UnauthorizedError('Autenticação necessária')
        claims = _auth_service().read_token(header[len(BEARER_PREFIX):]) if header.startswith(BEARER_PREFIX) else None
        if not claims or not _auth_service().find_active_user(claims['uid']):
            raise UnauthorizedError('Token inválido ou expirado')
        g.user_id = claims['uid']
        g.role = claims['role']
        return view(*args, **kwargs)
    return wrapper


def privileged_required(view):
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        require_privileged()
        return view(*args, **kwargs)
    return wrapper


def admin_token_valid():
    expected = _settings().admin_token
    sent = request.headers.get('X-Admin-Token', '')
    return bool(expected) and hmac.compare_digest(sent.encode(), expected.encode())


def is_privileged():
    return g.role in PRIVILEGED_ROLES or admin_token_valid()


def require_privileged():
    if not is_privileged():
        raise ForbiddenError(ACCESS_DENIED)


def require_admin_token():
    if not admin_token_valid():
        raise ForbiddenError(ACCESS_DENIED)


def require_owner_or_privileged(owner_id):
    """Dono do recurso ou privilegiado; recurso sem dono (None) só o privilegiado acessa."""
    if owner_id is None or g.user_id != owner_id:
        require_privileged()


def require_can_assign(new_user_id, current_user_id=None):
    """Atribuir uma tarefa a outro usuário (ou desatribuí-la) é ato de privilegiado."""
    if new_user_id != current_user_id and new_user_id != g.user_id:
        require_privileged()
