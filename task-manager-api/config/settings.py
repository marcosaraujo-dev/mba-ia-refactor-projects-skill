"""Configuração lida do ambiente, com padrões seguros."""
import os
import secrets

TRUE_VALUES = ('1', 'true', 'yes')


class Settings:
    def __init__(self, env=None):
        env = os.environ if env is None else env
        self.production = env.get('APP_ENV') == 'production'
        self.database_url = env.get('DATABASE_URL') or 'sqlite:///tasks.db'
        self.secret_key = env.get('SECRET_KEY') or self._development_secret()
        self.debug = env.get('FLASK_DEBUG', '').lower() in TRUE_VALUES
        self.host = env.get('HOST') or '127.0.0.1'
        self.port = int(env.get('PORT') or 5000)
        self.cors_origins = self._origins(env.get('CORS_ORIGINS') or '*')
        self.admin_token = env.get('ADMIN_TOKEN', '')
        self.token_max_age = int(env.get('TOKEN_MAX_AGE') or 3600)
        self.smtp_host = env.get('SMTP_HOST') or 'smtp.gmail.com'
        self.smtp_port = int(env.get('SMTP_PORT') or 587)
        self.smtp_user = env.get('SMTP_USER', '')
        self.smtp_password = env.get('SMTP_PASSWORD', '')

    def _development_secret(self):
        if self.production:
            raise RuntimeError('SECRET_KEY é obrigatória em produção')
        return secrets.token_hex(32)

    @staticmethod
    def _origins(value):
        if value == '*':
            return value
        return [origin.strip() for origin in value.split(',') if origin.strip()]
