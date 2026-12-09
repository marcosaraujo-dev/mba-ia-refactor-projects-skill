"""Operações administrativas (acesso protegido por X-Admin-Token na camada de rotas)."""
import logging
import sqlite3

from database import get_db
from exceptions import ValidationError
from models import relatorio_model

logger = logging.getLogger(__name__)


def resetar_banco():
    db = get_db()
    with db:
        relatorio_model.limpar_tabelas(db)
    logger.warning("Banco de dados resetado")


def executar_consulta(sql):
    """Executa uma única consulta SELECT em modo somente leitura."""
    if not sql.strip().upper().startswith("SELECT"):
        raise ValidationError("Apenas consultas de leitura são permitidas")
    db = get_db()
    db.execute("PRAGMA query_only = ON")
    try:
        return [dict(linha) for linha in db.execute(sql).fetchall()]
    except sqlite3.Error as erro:
        logger.warning("Consulta administrativa inválida: %s", erro)
        raise ValidationError("Consulta inválida")
