"""Configuração da aplicação, lida do ambiente (ver .env.example)."""
import os
import secrets

AMBIENTES_PRODUCAO = ("production", "producao")
TOKEN_TTL_PADRAO_SEGUNDOS = 8 * 60 * 60


class Settings:
    def __init__(self, env=None):
        env = os.environ if env is None else env
        app_env = env.get("APP_ENV", "")
        self.environment = app_env or "producao"  # valor exposto em /health (mantém o original)
        self.production = app_env.lower() in AMBIENTES_PRODUCAO
        self.secret_key = env.get("SECRET_KEY") or self._segredo_de_desenvolvimento()
        self.admin_token = env.get("ADMIN_TOKEN", "")
        self.database_path = env.get("DATABASE_PATH", "loja.db")
        self.debug = env.get("APP_DEBUG", "false").lower() == "true"
        self.host = env.get("HOST", "127.0.0.1")
        self.port = int(env.get("PORT", "5000"))
        self.cors_origins = [o.strip() for o in env.get("CORS_ORIGINS", "*").split(",") if o.strip()]
        self.token_ttl = int(env.get("TOKEN_TTL_SECONDS", TOKEN_TTL_PADRAO_SEGUNDOS))

    def _segredo_de_desenvolvimento(self):
        if self.production:
            raise RuntimeError("SECRET_KEY é obrigatória em produção")
        return secrets.token_hex(32)
