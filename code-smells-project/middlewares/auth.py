"""Autenticação (token Bearer assinado), autorização por papel/dono e token administrativo."""
import functools
import hmac

from flask import current_app, g, request
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from constants import TIPO_ADMIN
from exceptions import ForbiddenError, UnauthorizedError

SALT_TOKEN = "auth"
PREFIXO_BEARER = "Bearer "
CLAIMS_ADMIN_TOKEN = {"uid": None, "role": TIPO_ADMIN}


def _settings():
    return current_app.config["SETTINGS"]


def _serializador():
    return URLSafeTimedSerializer(_settings().secret_key, salt=SALT_TOKEN)


def emitir_token(usuario):
    return _serializador().dumps({"uid": usuario["id"], "role": usuario["tipo"]})


def _claims_do_bearer():
    cabecalho = request.headers.get("Authorization", "")
    if not cabecalho.startswith(PREFIXO_BEARER):
        return None
    try:
        return _serializador().loads(cabecalho[len(PREFIXO_BEARER):], max_age=_settings().token_ttl)
    except (BadSignature, SignatureExpired):
        return None


def admin_token_valido():
    """Compara X-Admin-Token com ADMIN_TOKEN em tempo constante; sem ADMIN_TOKEN, sempre falso."""
    esperado = _settings().admin_token
    enviado = request.headers.get("X-Admin-Token", "")
    return bool(esperado) and hmac.compare_digest(enviado.encode(), esperado.encode())


def autenticado(view):
    """Exige token Bearer válido (ou X-Admin-Token válido); 401 caso contrário."""
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        claims = _claims_do_bearer() or (CLAIMS_ADMIN_TOKEN if admin_token_valido() else None)
        if not claims:
            raise UnauthorizedError("Autenticação necessária")
        g.claims = claims
        return view(*args, **kwargs)
    return wrapper


def privilegiado(view):
    """Exige papel admin no token (ou X-Admin-Token válido); 401 sem credencial, 403 sem privilégio."""
    @autenticado
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        if g.claims["role"] != TIPO_ADMIN:
            raise ForbiddenError("Acesso negado")
        return view(*args, **kwargs)
    return wrapper


def admin_token_obrigatorio(view):
    """Rotas /admin: só com X-Admin-Token; desabilitadas (403) quando ADMIN_TOKEN não está definido."""
    @functools.wraps(view)
    def wrapper(*args, **kwargs):
        if not admin_token_valido():
            raise ForbiddenError("Acesso negado")
        return view(*args, **kwargs)
    return wrapper


def exigir_dono_ou_privilegiado(usuario_id):
    """Chamada pelo controller com o id do dono do recurso (requer @autenticado na rota)."""
    if g.claims["uid"] != usuario_id and g.claims["role"] != TIPO_ADMIN:
        raise ForbiddenError("Acesso negado")
