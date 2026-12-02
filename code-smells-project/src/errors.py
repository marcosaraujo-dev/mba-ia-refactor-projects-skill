"""Exceções da aplicação e tratamento central de erros."""
import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)

MENSAGEM_ERRO_INTERNO = "Erro interno do servidor"


class AppError(Exception):
    status = 400

    def __init__(self, mensagem, informar_sucesso=False):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.informar_sucesso = informar_sucesso

    def corpo(self):
        corpo = {"erro": self.mensagem}
        if self.informar_sucesso:
            corpo["sucesso"] = False
        return corpo


class ValidationError(AppError):
    status = 400


class BusinessError(AppError):
    status = 400

    def __init__(self, mensagem):
        super().__init__(mensagem, informar_sucesso=True)


class UnauthorizedError(AppError):
    status = 401


class ForbiddenError(AppError):
    status = 403


class NotFoundError(AppError):
    status = 404


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def tratar_erro_da_aplicacao(error):
        return jsonify(error.corpo()), error.status

    @app.errorhandler(Exception)
    def tratar_erro_inesperado(error):
        # 404, 405, 415 etc. mantêm a resposta padrão do Flask
        if isinstance(error, HTTPException):
            return error
        logger.exception("erro não tratado")
        return jsonify({"erro": MENSAGEM_ERRO_INTERNO}), 500
