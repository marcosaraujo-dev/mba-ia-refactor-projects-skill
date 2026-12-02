from itsdangerous import BadData, URLSafeTimedSerializer


class TokenService:
    """Tokens assinados com a SECRET_KEY e com validade limitada."""

    def __init__(self, secret_key, max_age_seconds):
        self._serializer = URLSafeTimedSerializer(secret_key, salt='auth')
        self._max_age = max_age_seconds

    def issue(self, user_id):
        return self._serializer.dumps({'uid': user_id})

    def verify(self, token):
        """Devolve o id do usuário, ou None para token inválido ou expirado."""
        try:
            return self._serializer.loads(token, max_age=self._max_age)['uid']
        except BadData:
            return None
