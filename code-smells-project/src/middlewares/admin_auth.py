"""Proteção das rotas administrativas por token."""
import functools
import hmac

from flask import request

from src.errors import ForbiddenError

CABECALHO = "X-Admin-Token"


def exigir_token_admin(admin_token):
    """Sem ADMIN_TOKEN configurado, as rotas protegidas ficam desabilitadas."""
    def decorar(view):
        @functools.wraps(view)
        def protegida(*args, **kwargs):
            enviado = request.headers.get(CABECALHO, "")
            if not admin_token or not hmac.compare_digest(enviado.encode(), admin_token.encode()):
                raise ForbiddenError("Acesso negado", informar_sucesso=True)
            return view(*args, **kwargs)
        return protegida
    return decorar
