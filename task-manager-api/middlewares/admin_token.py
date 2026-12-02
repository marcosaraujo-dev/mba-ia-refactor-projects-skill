import hmac

from flask import current_app, request

ADMIN_HEADER = 'X-Admin-Token'


def has_admin_token():
    """Compara em tempo constante o header com ADMIN_TOKEN. Sem variável definida, nega."""
    expected = current_app.extensions['settings'].admin_token
    sent = request.headers.get(ADMIN_HEADER, '')
    return bool(expected) and hmac.compare_digest(sent.encode(), expected.encode())
