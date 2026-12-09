"""Exceções de aplicação: cada uma carrega o status HTTP da resposta."""


class AppError(Exception):
    status = 400

    def __init__(self, message):
        super().__init__(message)
        self.message = message


class ValidationError(AppError):
    status = 400


class UnauthorizedError(AppError):
    status = 401


class ForbiddenError(AppError):
    status = 403

    def __init__(self, message='Acesso negado'):
        super().__init__(message)


class NotFoundError(AppError):
    status = 404


class ConflictError(AppError):
    status = 409


class ServerError(AppError):
    status = 500
