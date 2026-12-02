"""Formato das respostas e leitura do corpo da requisição."""
from flask import jsonify, request


def corpo_json():
    """None quando o corpo está ausente ou malformado; o validador decide a mensagem."""
    return request.get_json(silent=True)


def sucesso(status=200, **campos):
    return jsonify({**campos, "sucesso": True}), status
