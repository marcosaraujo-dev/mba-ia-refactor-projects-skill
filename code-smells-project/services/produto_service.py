"""Regras de produtos."""
import logging

from database import get_db
from exceptions import NotFoundError
from models import pedido_model, produto_model

logger = logging.getLogger(__name__)

PRODUTO_NAO_ENCONTRADO = "Produto não encontrado"


def listar():
    produtos = produto_model.listar(get_db())
    logger.info("Listando %d produtos", len(produtos))
    return produtos


def buscar(filtros):
    return produto_model.buscar(get_db(), **filtros)


def obter(produto_id, sucesso=None):
    produto = produto_model.buscar_por_id(get_db(), produto_id)
    if not produto:
        raise NotFoundError(PRODUTO_NAO_ENCONTRADO, sucesso=sucesso)
    return produto


def criar(dados):
    db = get_db()
    with db:
        produto_id = produto_model.criar(db, *dados)
    logger.info("Produto criado com ID: %s", produto_id)
    return produto_id


def atualizar(produto_id, dados):
    db = get_db()
    with db:
        produto_model.atualizar(db, produto_id, *dados)


def deletar(produto_id):
    """Remove o produto e, na mesma transação, os itens de pedido que o referenciam."""
    db = get_db()
    with db:
        pedido_model.deletar_itens_do_produto(db, produto_id)
        produto_model.deletar(db, produto_id)
    logger.info("Produto %s deletado", produto_id)
