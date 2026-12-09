"""Controller de produtos: traduz HTTP para chamadas de service e monta as respostas."""
from flask import jsonify, request

from services import produto_service
from validators.produto_validator import validar_filtros_busca, validar_produto


def listar_produtos():
    return jsonify({"dados": produto_service.listar(), "sucesso": True}), 200


def buscar_produto(produto_id):
    produto = produto_service.obter(produto_id, sucesso=False)
    return jsonify({"dados": produto, "sucesso": True}), 200


def criar_produto():
    dados = validar_produto(request.get_json(silent=True))
    produto_id = produto_service.criar(dados)
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201


def atualizar_produto(produto_id):
    produto_service.obter(produto_id)  # 404 antes de validar o corpo, como no original
    dados = validar_produto(request.get_json(silent=True))
    produto_service.atualizar(produto_id, dados)
    return jsonify({"sucesso": True, "mensagem": "Produto atualizado"}), 200


def deletar_produto(produto_id):
    produto_service.obter(produto_id)
    produto_service.deletar(produto_id)
    return jsonify({"sucesso": True, "mensagem": "Produto deletado"}), 200


def buscar_produtos():
    resultados = produto_service.buscar(validar_filtros_busca(request.args))
    return jsonify({"dados": resultados, "total": len(resultados), "sucesso": True}), 200
