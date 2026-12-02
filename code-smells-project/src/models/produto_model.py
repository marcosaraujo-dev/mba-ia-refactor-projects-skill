"""Acesso a dados de produtos."""
from src.models.common import inteiro_sql

CAMPOS = ("id", "nome", "descricao", "preco", "estoque", "categoria", "ativo", "criado_em")


def serializar(linha):
    return {campo: linha[campo] for campo in CAMPOS}


class ProdutoModel:
    def __init__(self, database):
        self.database = database

    def listar(self):
        linhas = self.database.connection().execute("SELECT * FROM produtos ORDER BY id")
        return [serializar(linha) for linha in linhas]

    def buscar_por_id(self, produto_id):
        linha = self.database.connection().execute(
            "SELECT * FROM produtos WHERE id = ?", (inteiro_sql(produto_id),)
        ).fetchone()
        return serializar(linha) if linha else None

    def pesquisar(self, termo, categoria=None, preco_min=None, preco_max=None):
        sql, parametros = ["SELECT * FROM produtos WHERE 1=1"], []
        if termo:
            sql.append("AND (nome LIKE ? OR descricao LIKE ?)")
            parametros += [f"%{termo}%", f"%{termo}%"]
        if categoria:
            sql.append("AND categoria = ?")
            parametros.append(categoria)
        if preco_min:
            sql.append("AND preco >= ?")
            parametros.append(preco_min)
        if preco_max:
            sql.append("AND preco <= ?")
            parametros.append(preco_max)
        linhas = self.database.connection().execute(" ".join(sql), parametros)
        return [serializar(linha) for linha in linhas]

    def inserir(self, dados):
        cursor = self.database.connection().execute(
            "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) "
            "VALUES (:nome, :descricao, :preco, :estoque, :categoria)",
            dados,
        )
        return cursor.lastrowid

    def atualizar(self, produto_id, dados):
        self.database.connection().execute(
            "UPDATE produtos SET nome = :nome, descricao = :descricao, preco = :preco, "
            "estoque = :estoque, categoria = :categoria WHERE id = :id",
            {**dados, "id": inteiro_sql(produto_id)},
        )

    def excluir(self, produto_id):
        self.database.connection().execute("DELETE FROM produtos WHERE id = ?", (inteiro_sql(produto_id),))

    def baixar_estoque(self, produto_id, quantidade):
        """Baixa condicional: devolve False se o estoque não for suficiente."""
        cursor = self.database.connection().execute(
            "UPDATE produtos SET estoque = estoque - ? WHERE id = ? AND estoque >= ?",
            (quantidade, produto_id, quantidade),
        )
        return cursor.rowcount == 1

    def contar(self):
        return self.database.connection().execute("SELECT COUNT(*) FROM produtos").fetchone()[0]
