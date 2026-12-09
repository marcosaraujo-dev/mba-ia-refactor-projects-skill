"""Relatório de vendas e regra de desconto progressivo."""
from constants import FAIXAS_DESCONTO, STATUS_APROVADO, STATUS_CANCELADO, STATUS_PENDENTE
from database import get_db
from models import relatorio_model


def desconto_para(faturamento):
    return next((faturamento * taxa for limite, taxa in FAIXAS_DESCONTO if faturamento > limite), 0)


def relatorio_vendas():
    db = get_db()
    total_pedidos, faturamento = relatorio_model.totais_de_pedidos(db)
    por_status = relatorio_model.pedidos_por_status(db)
    desconto = desconto_para(faturamento)
    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": por_status.get(STATUS_PENDENTE, 0),
        "pedidos_aprovados": por_status.get(STATUS_APROVADO, 0),
        "pedidos_cancelados": por_status.get(STATUS_CANCELADO, 0),
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }
