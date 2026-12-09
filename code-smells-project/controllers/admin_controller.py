"""Controller administrativo (protegido por X-Admin-Token nas rotas)."""
from flask import jsonify, request

from exceptions import ValidationError
from services import admin_service

MENSAGEM_QUERY_AUSENTE = "Query não informada"


def reset_database():
    admin_service.resetar_banco()
    return jsonify({"mensagem": "Banco de dados resetado", "sucesso": True}), 200


def executar_query():
    dados = request.get_json(silent=True)
    sql = dados.get("sql", "") if isinstance(dados, dict) else ""
    if not sql or not isinstance(sql, str):
        raise ValidationError(MENSAGEM_QUERY_AUSENTE)
    return jsonify({"dados": admin_service.executar_consulta(sql), "sucesso": True}), 200
