"""Consultas agregadas (relatório e health) e operações administrativas em massa."""

TABELAS_CONTADAS = ("produtos", "usuarios", "pedidos")
TABELAS_RESET = ("itens_pedido", "pedidos", "produtos", "usuarios")  # filhos antes dos pais


def totais_de_pedidos(db):
    """(quantidade de pedidos, faturamento bruto) em uma consulta."""
    linha = db.execute("SELECT COUNT(*), COALESCE(SUM(total), 0) FROM pedidos").fetchone()
    return linha[0], linha[1]


def pedidos_por_status(db):
    linhas = db.execute("SELECT status, COUNT(*) FROM pedidos GROUP BY status").fetchall()
    return {linha[0]: linha[1] for linha in linhas}


def contar_tabelas(db):
    return {tabela: db.execute("SELECT COUNT(*) FROM %s" % tabela).fetchone()[0] for tabela in TABELAS_CONTADAS}


def limpar_tabelas(db):
    for tabela in TABELAS_RESET:
        db.execute("DELETE FROM %s" % tabela)
