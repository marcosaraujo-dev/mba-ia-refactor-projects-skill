"""Acesso a dados de pedidos e itens."""
from src.models.common import inteiro_sql

NOME_DESCONHECIDO = "Desconhecido"

CONSULTA_COM_ITENS = """
    SELECT p.id, p.usuario_id, p.status, p.total, p.criado_em,
           i.id AS item_id, i.produto_id, i.quantidade, i.preco_unitario,
           pr.id AS produto_existente, pr.nome AS produto_nome
    FROM pedidos p
    LEFT JOIN itens_pedido i ON i.pedido_id = p.id
    LEFT JOIN produtos pr ON pr.id = i.produto_id
"""
ORDEM = " ORDER BY p.id, i.id"


def _agrupar(linhas):
    pedidos = {}
    for linha in linhas:
        pedido = pedidos.get(linha["id"])
        if pedido is None:
            pedido = {campo: linha[campo] for campo in ("id", "usuario_id", "status", "total", "criado_em")}
            pedido["itens"] = []
            pedidos[linha["id"]] = pedido
        if linha["item_id"] is not None:
            existe = linha["produto_existente"] is not None
            pedido["itens"].append({
                "produto_id": linha["produto_id"],
                "produto_nome": linha["produto_nome"] if existe else NOME_DESCONHECIDO,
                "quantidade": linha["quantidade"],
                "preco_unitario": linha["preco_unitario"],
            })
    return list(pedidos.values())


class PedidoModel:
    def __init__(self, database):
        self.database = database

    def listar(self):
        return _agrupar(self.database.connection().execute(CONSULTA_COM_ITENS + ORDEM))

    def listar_por_usuario(self, usuario_id):
        consulta = CONSULTA_COM_ITENS + " WHERE p.usuario_id = ?" + ORDEM
        return _agrupar(self.database.connection().execute(consulta, (inteiro_sql(usuario_id),)))

    def inserir(self, usuario_id, status, total):
        cursor = self.database.connection().execute(
            "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
            (usuario_id, status, total),
        )
        return cursor.lastrowid

    def inserir_item(self, pedido_id, produto_id, quantidade, preco_unitario):
        self.database.connection().execute(
            "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
            (pedido_id, produto_id, quantidade, preco_unitario),
        )

    def atualizar_status(self, pedido_id, status):
        self.database.connection().execute(
            "UPDATE pedidos SET status = ? WHERE id = ?", (status, inteiro_sql(pedido_id))
        )

    def contar(self):
        return self.database.connection().execute("SELECT COUNT(*) FROM pedidos").fetchone()[0]

    def resumo(self, status):
        """Quantidade, soma dos totais e contagem por status em uma única consulta."""
        contagens = ", ".join("COALESCE(SUM(status = ?), 0)" for _ in status)
        linha = self.database.connection().execute(
            f"SELECT COUNT(*), COALESCE(SUM(total), 0), {contagens} FROM pedidos", tuple(status)
        ).fetchone()
        return linha[0], linha[1], dict(zip(status, tuple(linha)[2:]))
