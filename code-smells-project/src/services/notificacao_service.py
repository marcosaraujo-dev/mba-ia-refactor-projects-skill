"""Notificações. Não há integração real: os envios são apenas registrados em log."""
import logging

from src.constants import STATUS_APROVADO, STATUS_CANCELADO

logger = logging.getLogger(__name__)

CANAIS = ("e-mail", "SMS", "push")
MENSAGENS_DE_STATUS = {
    STATUS_APROVADO: "pedido %s aprovado: preparar envio",
    STATUS_CANCELADO: "pedido %s cancelado: devolver estoque",
}


class NotificacaoService:
    def pedido_criado(self, pedido_id, usuario_id):
        for canal in CANAIS:
            logger.info("envio simulado por %s: pedido %s do usuário %s", canal, pedido_id, usuario_id)

    def status_alterado(self, pedido_id, status):
        if status in MENSAGENS_DE_STATUS:
            logger.info(MENSAGENS_DE_STATUS[status], pedido_id)
