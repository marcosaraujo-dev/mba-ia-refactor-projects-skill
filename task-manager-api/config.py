"""Configuração lida do ambiente. Nenhum segredo vive no código."""
import os
import secrets

from dotenv import load_dotenv

DEFAULT_TOKEN_TTL_SECONDS = 8 * 60 * 60
DEFAULT_PORT = 5000
TRUE_VALUES = ('1', 'true', 'yes', 'on')


class Settings:
    def __init__(self, env=None):
        if env is None:
            load_dotenv()
            env = os.environ
        self.production = env.get('APP_ENV', 'development').lower() == 'production'
        self.secret_key = env.get('SECRET_KEY') or self._development_secret()
        self.database_uri = env.get('DATABASE_URI', 'sqlite:///tasks.db')
        self.admin_token = env.get('ADMIN_TOKEN', '')
        self.cors_origins = [o.strip() for o in env.get('CORS_ORIGINS', '*').split(',') if o.strip()]
        self.token_ttl = int(env.get('TOKEN_TTL_SECONDS', DEFAULT_TOKEN_TTL_SECONDS))
        self.debug = env.get('FLASK_DEBUG', 'false').lower() in TRUE_VALUES
        self.host = env.get('APP_HOST', '127.0.0.1')
        self.port = int(env.get('APP_PORT', DEFAULT_PORT))
        self.log_level = env.get('LOG_LEVEL', 'INFO').upper()
        self.email_host = env.get('EMAIL_HOST', 'smtp.gmail.com')
        self.email_port = int(env.get('EMAIL_PORT', 587))
        self.email_user = env.get('EMAIL_USER', '')
        self.email_password = env.get('EMAIL_PASSWORD', '')

    def _development_secret(self):
        if self.production:
            raise RuntimeError('SECRET_KEY é obrigatória em produção')
        return secrets.token_hex(32)
