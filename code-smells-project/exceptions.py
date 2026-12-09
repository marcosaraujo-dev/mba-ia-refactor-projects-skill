"""Exceções de aplicação; o handler central as converte em resposta HTTP."""


class AppError(Exception):
    status = 400

    def __init__(self, message, sucesso=None):
        super().__init__(message)
        self.message = message
        self.sucesso = sucesso  # quando não é None, entra no corpo como "sucesso"


class ValidationError(AppError):
    status = 400


class UnauthorizedError(AppError):
    status = 401


class ForbiddenError(AppError):
    status = 403


class NotFoundError(AppError):
    status = 404
