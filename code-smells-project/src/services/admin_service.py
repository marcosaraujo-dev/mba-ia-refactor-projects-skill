"""Operações administrativas."""
import logging

from src.errors import ValidationError
from src.models.admin_model import EscritaNegada

logger = logging.getLogger(__name__)

PREFIXOS_DE_LEITURA = ("SELECT", "WITH")
SOMENTE_LEITURA = "Apenas consultas de leitura são permitidas"


class AdminService:
    def __init__(self, admin):
        self.admin = admin

    def resetar_banco(self):
        self.admin.apagar_tudo()
        logger.warning("banco de dados resetado")

    def consultar(self, sql):
        if not sql.strip().upper().startswith(PREFIXOS_DE_LEITURA):
            raise ValidationError(SOMENTE_LEITURA)
        try:
            return self.admin.consultar(sql)
        except EscritaNegada as error:
            raise ValidationError(SOMENTE_LEITURA) from error
