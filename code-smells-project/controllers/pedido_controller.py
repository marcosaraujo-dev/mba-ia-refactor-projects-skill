"""Controller de pedidos."""
from flask import jsonify, request

from middlewares.auth import exigir_dono_ou_privilegiado
from services import pedido_service
from validators.pedido_validator import validar_itens, validar_novo_pedido, validar_status


def criar_pedido():
    pedido = validar_novo_pedido(request.get_json(silent=True))
    exigir_dono_ou_privilegiado(pedido.usuario_id)
    validar_itens(pedido.itens)
    resultado = pedido_service.criar(pedido.usuario_id, pedido.itens)
    return jsonify({"dados": resultado, "sucesso": True, "mensagem": "Pedido criado com sucesso"}), 201


def listar_pedidos_usuario(usuario_id):
    exigir_dono_ou_privilegiado(usuario_id)
    return jsonify({"dados": pedido_service.listar_do_usuario(usuario_id), "sucesso": True}), 200


def listar_todos_pedidos():
    return jsonify({"dados": pedido_service.listar_todos(), "sucesso": True}), 200


def atualizar_status_pedido(pedido_id):
    novo_status = validar_status(request.get_json(silent=True))
    pedido_service.atualizar_status(pedido_id, novo_status)
    return jsonify({"sucesso": True, "mensagem": "Status atualizado"}), 200
