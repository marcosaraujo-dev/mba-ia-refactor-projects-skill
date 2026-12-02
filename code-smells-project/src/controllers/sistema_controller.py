import logging

from flask import jsonify

from src.errors import MENSAGEM_ERRO_INTERNO

logger = logging.getLogger(__name__)


class SistemaController:
    def __init__(self, saude, settings):
        self.saude = saude
        self.settings = settings

    def index(self):
        return jsonify({
            "mensagem": "Bem-vindo à API da Loja",
            "versao": self.settings.version,
            "endpoints": {
                "produtos": "/produtos",
                "usuarios": "/usuarios",
                "pedidos": "/pedidos",
                "login": "/login",
                "relatorios": "/relatorios/vendas",
                "health": "/health",
            },
        })

    def health(self):
        # o health tem formato próprio de erro, diferente do handler central
        try:
            return jsonify(self.saude.verificar()), 200
        except Exception:
            logger.exception("health check falhou")
            return jsonify({"status": "erro", "detalhes": MENSAGEM_ERRO_INTERNO}), 500
