"""Acesso a dados de pedidos e itens (sem commit: a transação é do service)."""

PRODUTO_DESCONHECIDO = "Desconhecido"


def criar(db, usuario_id, status, total):
    cursor = db.execute(
        "INSERT INTO pedidos (usuario_id, status, total) VALUES (?, ?, ?)",
        (usuario_id, status, total),
    )
    return cursor.lastrowid


def criar_item(db, pedido_id, produto_id, quantidade, preco_unitario):
    db.execute(
        "INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario) VALUES (?, ?, ?, ?)",
        (pedido_id, produto_id, quantidade, preco_unitario),
    )


def listar(db, usuario_id=None):
    """Pedidos com seus itens, em duas consultas (sem N+1)."""
    filtro, parametros = ("WHERE usuario_id = ?", (usuario_id,)) if usuario_id is not None else ("", ())
    pedidos = [
        {"id": l["id"], "usuario_id": l["usuario_id"], "status": l["status"], "total": l["total"],
         "criado_em": l["criado_em"], "itens": []}
        for l in db.execute("SELECT * FROM pedidos " + filtro, parametros).fetchall()
    ]
    por_id = {pedido["id"]: pedido for pedido in pedidos}
    itens = db.execute(
        "SELECT i.*, p.nome AS produto_nome FROM itens_pedido i "
        "LEFT JOIN produtos p ON p.id = i.produto_id "
        "WHERE i.pedido_id IN (SELECT id FROM pedidos " + filtro + ") ORDER BY i.id",
        parametros,
    ).fetchall()
    for item in itens:
        por_id[item["pedido_id"]]["itens"].append({
            "produto_id": item["produto_id"],
            "produto_nome": item["produto_nome"] if item["produto_nome"] is not None else PRODUTO_DESCONHECIDO,
            "quantidade": item["quantidade"],
            "preco_unitario": item["preco_unitario"],
        })
    return pedidos


def atualizar_status(db, pedido_id, novo_status):
    db.execute("UPDATE pedidos SET status = ? WHERE id = ?", (novo_status, pedido_id))


def deletar_itens_do_produto(db, produto_id):
    db.execute("DELETE FROM itens_pedido WHERE produto_id = ?", (produto_id,))
