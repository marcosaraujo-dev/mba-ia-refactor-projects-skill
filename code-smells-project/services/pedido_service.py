"""Regras de pedidos: validação de estoque, total, baixa de estoque e transação única."""
import logging

from constants import STATUS_PENDENTE
from database import get_db
from exceptions import ValidationError
from models import pedido_model, produto_model, usuario_model
from services import notificacao_service

logger = logging.getLogger(__name__)


def _validar_e_totalizar(itens, produtos):
    """Confere existência e estoque (acumulando itens repetidos) e devolve o total."""
    total, reservado = 0, {}
    for item in itens:
        produto = produtos.get(item["produto_id"])
        if produto is None:
            raise ValidationError("Produto " + str(item["produto_id"]) + " não encontrado", sucesso=False)
        reservado[produto["id"]] = reservado.get(produto["id"], 0) + item["quantidade"]
        if produto["estoque"] < reservado[produto["id"]]:
            raise ValidationError("Estoque insuficiente para " + produto["nome"], sucesso=False)
        total = total + (produto["preco"] * item["quantidade"])
    return total


def _gravar_itens(db, pedido_id, itens, produtos):
    for item in itens:
        produto = produtos[item["produto_id"]]
        pedido_model.criar_item(db, pedido_id, produto["id"], item["quantidade"], produto["preco"])
        if not produto_model.baixar_estoque(db, produto["id"], item["quantidade"]):
            raise ValidationError("Estoque insuficiente para " + produto["nome"], sucesso=False)


def criar(usuario_id, itens):
    db = get_db()
    db.execute("BEGIN IMMEDIATE")  # trava escrita: verificação e baixa de estoque são atômicas
    with db:  # commit no sucesso, rollback em qualquer exceção
        if not usuario_model.existe(db, usuario_id):
            raise ValidationError("Usuário não encontrado", sucesso=False)
        produtos = produto_model.buscar_por_ids(db, [item["produto_id"] for item in itens])
        total = _validar_e_totalizar(itens, produtos)
        pedido_id = pedido_model.criar(db, usuario_id, STATUS_PENDENTE, total)
        _gravar_itens(db, pedido_id, itens, produtos)
    notificacao_service.pedido_criado(pedido_id, usuario_id)
    return {"pedido_id": pedido_id, "total": total}


def listar_do_usuario(usuario_id):
    return pedido_model.listar(get_db(), usuario_id)


def listar_todos():
    return pedido_model.listar(get_db())


def atualizar_status(pedido_id, novo_status):
    db = get_db()
    with db:
        pedido_model.atualizar_status(db, pedido_id, novo_status)
    notificacao_service.status_alterado(pedido_id, novo_status)
