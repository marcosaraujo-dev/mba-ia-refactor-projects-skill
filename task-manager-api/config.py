"""Configuração lida do ambiente (.env opcional); nenhum segredo no código."""
import os
import secrets

from dotenv import load_dotenv

DEFAULT_DATABASE_URI = 'sqlite:///tasks.db'
DEFAULT_HOST = '127.0.0.1'
DEFAULT_PORT = 5000
DEFAULT_TOKEN_TTL_SECONDS = 8 * 60 * 60
DEFAULT_SMTP_HOST = 'smtp.gmail.com'
DEFAULT_SMTP_PORT = 587
TRUE_VALUES = ('1', 'true', 'yes')


class Settings:
    def __init__(self, env=None):
        if env is None:
            load_dotenv()
            env = os.environ
        self.production = env.get('APP_ENV') == 'production'
        self.debug = env.get('FLASK_DEBUG', 'false').lower() in TRUE_VALUES
        self.host = env.get('HOST', DEFAULT_HOST)
        self.port = int(env.get('PORT', DEFAULT_PORT))
        self.database_uri = env.get('DATABASE_URL', DEFAULT_DATABASE_URI)
        self.secret_key = env.get('SECRET_KEY') or self._ephemeral_secret()
        self.admin_token = env.get('ADMIN_TOKEN', '')
        self.token_ttl = int(env.get('TOKEN_TTL', DEFAULT_TOKEN_TTL_SECONDS))
        self.cors_origins = env.get('CORS_ORIGINS', '*')
        self.log_level = env.get('LOG_LEVEL', 'INFO').upper()
        self.smtp_host = env.get('SMTP_HOST', DEFAULT_SMTP_HOST)
        self.smtp_port = int(env.get('SMTP_PORT', DEFAULT_SMTP_PORT))
        self.smtp_user = env.get('SMTP_USER', '')
        self.smtp_password = env.get('SMTP_PASSWORD', '')

    def _ephemeral_secret(self):
        if self.production:
            raise RuntimeError('SECRET_KEY é obrigatória em produção')
        return secrets.token_hex(32)

    def flask_config(self):
        return {
            'SQLALCHEMY_DATABASE_URI': self.database_uri,
            'SQLALCHEMY_TRACK_MODIFICATIONS': False,
            'SECRET_KEY': self.secret_key,
            'ADMIN_TOKEN': self.admin_token,
            'TOKEN_TTL': self.token_ttl,
        }

    def cors_origin_list(self):
        if self.cors_origins.strip() == '*':
            return '*'
        return [origin.strip() for origin in self.cors_origins.split(',') if origin.strip()]
