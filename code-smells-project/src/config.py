"""Configuração lida das variáveis de ambiente, com padrões seguros."""
import os
import secrets

VERSION = "1.0.0"
PRODUCTION_ENVIRONMENTS = ("producao", "production")


class Settings:
    def __init__(self, env=os.environ):
        self.environment = env.get("APP_ENV") or "producao"
        # Exigências de produção só valem quando APP_ENV é declarado explicitamente.
        self.production = env.get("APP_ENV") in PRODUCTION_ENVIRONMENTS
        self.secret_key = env.get("SECRET_KEY") or self._development_secret()
        self.debug = env.get("DEBUG", "false").lower() == "true"
        self.host = env.get("HOST") or "127.0.0.1"
        self.port = int(env.get("PORT") or 5000)
        self.database_path = env.get("DATABASE_PATH") or "loja.db"
        self.admin_token = env.get("ADMIN_TOKEN") or ""
        self.cors_origins = _split(env.get("CORS_ORIGINS")) or "*"
        self.seed_passwords = {
            "admin": env.get("SEED_ADMIN_PASSWORD"),
            "joao": env.get("SEED_JOAO_PASSWORD"),
            "maria": env.get("SEED_MARIA_PASSWORD"),
        }
        self.version = VERSION

    def _development_secret(self):
        if self.production:
            raise RuntimeError("SECRET_KEY é obrigatória em produção")
        return secrets.token_hex(32)


def _split(value):
    return [part.strip() for part in (value or "").split(",") if part.strip()]
