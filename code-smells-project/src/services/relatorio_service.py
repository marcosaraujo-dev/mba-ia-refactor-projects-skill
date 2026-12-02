"""Relatório de vendas e política de desconto."""
from src.constants import FAIXAS_DE_DESCONTO, STATUS_APROVADO, STATUS_CANCELADO, STATUS_PENDENTE


def calcular_desconto(faturamento):
    percentual = next((taxa for limite, taxa in FAIXAS_DE_DESCONTO if faturamento > limite), 0)
    return faturamento * percentual


class RelatorioService:
    def __init__(self, pedidos):
        self.pedidos = pedidos

    def vendas(self):
        total_pedidos, faturamento, por_status = self.pedidos.resumo(
            (STATUS_PENDENTE, STATUS_APROVADO, STATUS_CANCELADO)
        )
        desconto = calcular_desconto(faturamento)
        return {
            "total_pedidos": total_pedidos,
            "faturamento_bruto": round(faturamento, 2),
            "desconto_aplicavel": round(desconto, 2),
            "faturamento_liquido": round(faturamento - desconto, 2),
            "pedidos_pendentes": por_status[STATUS_PENDENTE],
            "pedidos_aprovados": por_status[STATUS_APROVADO],
            "pedidos_cancelados": por_status[STATUS_CANCELADO],
            "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
        }
