"""Tratamento de erro central: respostas no formato {"erro": ...} do projeto, sem detalhes internos."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

from exceptions import AppError

logger = logging.getLogger(__name__)

MENSAGEM_ERRO_INTERNO = "Erro interno do servidor"


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def tratar_erro_de_aplicacao(erro):
        corpo = {"erro": erro.message}
        if erro.sucesso is not None:
            corpo["sucesso"] = erro.sucesso
        return jsonify(corpo), erro.status

    @app.errorhandler(HTTPException)
    def tratar_erro_http(erro):
        return erro  # 404/405 etc. mantêm a resposta padrão do Flask

    @app.errorhandler(Exception)
    def tratar_erro_inesperado(erro):
        logger.exception("Erro não tratado")
        return jsonify({"erro": MENSAGEM_ERRO_INTERNO}), 500
