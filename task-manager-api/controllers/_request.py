"""Leitura do corpo JSON da requisição."""
from flask import request

from utils.errors import ValidationError


def json_body(allow_empty=False):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or (not data and not allow_empty):
        raise ValidationError('Dados inválidos')
    return data
