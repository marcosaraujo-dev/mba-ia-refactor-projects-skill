"""Notificações. Sem integração real: apenas registra em log (antes eram prints simulando envio)."""
import logging

logger = logging.getLogger(__name__)


def pedido_criado(pedido_id, usuario_id):
    logger.info("Notificação (e-mail) pedido %s criado para usuario %s", pedido_id, usuario_id)
    logger.info("Notificação (SMS) pedido %s recebido", pedido_id)
    logger.info("Notificação (push) novo pedido %s recebido pelo sistema", pedido_id)


def status_alterado(pedido_id, novo_status):
    if novo_status == "aprovado":
        logger.info("Pedido %s aprovado; preparar envio", pedido_id)
    if novo_status == "cancelado":
        logger.info("Pedido %s cancelado; estoque deve ser devolvido", pedido_id)
