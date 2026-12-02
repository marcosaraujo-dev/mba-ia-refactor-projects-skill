"""Validação de pedidos."""
from src.constants import STATUS_PEDIDO
from src.errors import BusinessError, ValidationError
from src.validators.common import MENSAGEM_DADOS_INVALIDOS, como_identificador, como_inteiro

MENSAGEM_ITEM_INVALIDO = "Item de pedido inválido"


def validar_pedido(dados):
    if not dados or not isinstance(dados, dict):
        raise ValidationError(MENSAGEM_DADOS_INVALIDOS)
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    if not isinstance(itens, list):
        raise BusinessError(MENSAGEM_ITEM_INVALIDO)
    return usuario_id, itens


def validar_produto_do_item(item):
    """Devolve (id como enviado, id numérico ou None se o número não pode ser um id)."""
    if not isinstance(item, dict):
        raise BusinessError(MENSAGEM_ITEM_INVALIDO)
    informado = item.get("produto_id")
    produto_id = como_identificador(informado)
    if produto_id is None and not isinstance(informado, float):
        raise BusinessError(MENSAGEM_ITEM_INVALIDO)
    return informado, produto_id


def validar_quantidade(quantidade):
    """Exige número inteiro. A quantidade mínima é checada pelo service."""
    inteira = como_inteiro(quantidade)
    if inteira is None:
        raise BusinessError(MENSAGEM_ITEM_INVALIDO)
    return inteira


def validar_status(dados):
    status = dados.get("status", "") if isinstance(dados, dict) else ""
    if status not in STATUS_PEDIDO:
        raise ValidationError("Status inválido")
    return status
