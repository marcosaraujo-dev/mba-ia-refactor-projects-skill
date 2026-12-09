"""Raiz e health check (públicos)."""
import logging

from flask import current_app, jsonify

from constants import VERSAO_API
from database import get_db
from middlewares.error_handler import MENSAGEM_ERRO_INTERNO
from models import relatorio_model

logger = logging.getLogger(__name__)


def index():
    return jsonify({
        "mensagem": "Bem-vindo à API da Loja",
        "versao": VERSAO_API,
        "endpoints": {
            "produtos": "/produtos",
            "usuarios": "/usuarios",
            "pedidos": "/pedidos",
            "login": "/login",
            "relatorios": "/relatorios/vendas",
            "health": "/health",
        },
    })


def health_check():
    try:
        contagens = relatorio_model.contar_tabelas(get_db())
        return jsonify({
            "status": "ok",
            "database": "connected",
            "counts": contagens,
            "versao": VERSAO_API,
            "ambiente": current_app.config["SETTINGS"].environment,
        }), 200
    except Exception:
        logger.exception("Falha no health check")
        return jsonify({"status": "erro", "detalhes": MENSAGEM_ERRO_INTERNO}), 500
