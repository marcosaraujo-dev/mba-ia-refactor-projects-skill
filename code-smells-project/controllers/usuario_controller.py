"""Controller de usuários e login."""
from flask import jsonify, request

from middlewares.auth import emitir_token, exigir_dono_ou_privilegiado
from services import usuario_service
from validators.usuario_validator import validar_credenciais, validar_novo_usuario


def listar_usuarios():
    return jsonify({"dados": usuario_service.listar(), "sucesso": True}), 200


def buscar_usuario(usuario_id):
    exigir_dono_ou_privilegiado(usuario_id)
    return jsonify({"dados": usuario_service.obter(usuario_id), "sucesso": True}), 200


def criar_usuario():
    novo_usuario = validar_novo_usuario(request.get_json(silent=True))
    usuario_id = usuario_service.criar(novo_usuario)
    return jsonify({"dados": {"id": usuario_id}, "sucesso": True}), 201


def login():
    credenciais = validar_credenciais(request.get_json(silent=True))
    usuario = usuario_service.autenticar(credenciais)
    return jsonify({"dados": usuario, "sucesso": True, "mensagem": "Login OK",
                    "token": emitir_token(usuario)}), 200
