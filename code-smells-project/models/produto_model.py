"""Acesso a dados de produtos (sem commit: a transação é do service)."""

CAMPOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def _para_dict(linha):
    return {campo: linha[campo] for campo in CAMPOS}


def listar(db):
    return [_para_dict(l) for l in db.execute("SELECT * FROM produtos").fetchall()]


def buscar_por_id(db, produto_id):
    linha = db.execute("SELECT * FROM produtos WHERE id = ?", (produto_id,)).fetchone()
    return _para_dict(linha) if linha else None


def buscar_por_ids(db, ids):
    """Carrega vários produtos de uma vez: {id: produto}."""
    ids = list(set(ids))
    if not ids:
        return {}
    marcadores = ", ".join("?" for _ in ids)
    linhas = db.execute("SELECT * FROM produtos WHERE id IN (%s)" % marcadores, ids).fetchall()
    return {l["id"]: _para_dict(l) for l in linhas}


def buscar(db, termo, categoria=None, preco_min=None, preco_max=None):
    sql, parametros = ["SELECT * FROM produtos WHERE 1=1"], []
    if termo:
        sql.append("AND (nome LIKE ? OR descricao LIKE ?)")
        parametros += ["%" + termo + "%", "%" + termo + "%"]
    if categoria:
        sql.append("AND categoria = ?")
        parametros.append(categoria)
    if preco_min:
        sql.append("AND preco >= ?")
        parametros.append(preco_min)
    if preco_max:
        sql.append("AND preco <= ?")
        parametros.append(preco_max)
    return [_para_dict(l) for l in db.execute(" ".join(sql), parametros).fetchall()]


def criar(db, nome, descricao, preco, estoque, categoria):
    cursor = db.execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (nome, descricao, preco, estoque, categoria),
    )
    return cursor.lastrowid


def atualizar(db, produto_id, nome, descricao, preco, estoque, categoria):
    db.execute(
        "UPDATE produtos SET nome = ?, descricao = ?, preco = ?, estoque = ?, categoria = ? WHERE id = ?",
        (nome, descricao, preco, estoque, categoria, produto_id),
    )


def deletar(db, produto_id):
    db.execute("DELETE FROM produtos WHERE id = ?", (produto_id,))


def baixar_estoque(db, produto_id, quantidade):
    """Baixa atômica: só ocorre se houver estoque. Retorna True quando baixou."""
    cursor = db.execute(
        "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
        (quantidade, produto_id, quantidade),
    )
    return cursor.rowcount > 0
