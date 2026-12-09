"""Validação de criação de pedido e de troca de status."""
from collections import namedtuple

from constants import STATUS_PEDIDO_VALIDOS
from exceptions import ValidationError

NovoPedido = namedtuple("NovoPedido", "usuario_id itens")


def _inteiro(valor):
    return isinstance(valor, int) and not isinstance(valor, bool)


def _numero_positivo(valor):
    return isinstance(valor, (int, float)) and not isinstance(valor, bool)


def _validar_item(item):
    if not isinstance(item, dict) or "produto_id" not in item or "quantidade" not in item:
        raise ValidationError("Cada item deve ter produto_id e quantidade")
    if not _inteiro(item["produto_id"]) or not _numero_positivo(item["quantidade"]):
        raise ValidationError("Item do pedido inválido")
    if item["quantidade"] <= 0:
        raise ValidationError("Quantidade deve ser maior que zero")


def validar_novo_pedido(dados):
    """Checa a presença (mesma ordem do original); autorização vem depois, tipos dos itens por último."""
    if not isinstance(dados, dict) or not dados:
        raise ValidationError("Dados inválidos")
    usuario_id, itens = dados.get("usuario_id"), dados.get("itens", [])
    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    if not _inteiro(usuario_id):
        raise ValidationError("Usuario ID inválido")
    return NovoPedido(usuario_id, itens)


def validar_itens(itens):
    if not isinstance(itens, list):
        raise ValidationError("Itens inválidos")
    for item in itens:
        _validar_item(item)


def validar_status(dados):
    if not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")
    novo_status = dados.get("status", "")
    if not isinstance(novo_status, str) or novo_status not in STATUS_PEDIDO_VALIDOS:
        raise ValidationError("Status inválido")
    return novo_status
