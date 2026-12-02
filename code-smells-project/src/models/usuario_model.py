"""Acesso a dados de usuários. A senha (hash) nunca é serializada."""
from src.models.common import inteiro_sql

CAMPOS_PUBLICOS = ("id", "nome", "email", "tipo", "criado_em")
CAMPOS_DA_SESSAO = ("id", "nome", "email", "tipo")


def serializar(linha, campos=CAMPOS_PUBLICOS):
    return {campo: linha[campo] for campo in campos}


class UsuarioModel:
    def __init__(self, database):
        self.database = database

    def listar(self):
        linhas = self.database.connection().execute("SELECT * FROM usuarios ORDER BY id")
        return [serializar(linha) for linha in linhas]

    def buscar_por_id(self, usuario_id):
        linha = self.database.connection().execute(
            "SELECT * FROM usuarios WHERE id = ?", (inteiro_sql(usuario_id),)
        ).fetchone()
        return serializar(linha) if linha else None

    def credenciais_por_email(self, email):
        """Pares (usuário, hash). Bancos antigos podem ter e-mail repetido."""
        linhas = self.database.connection().execute(
            "SELECT * FROM usuarios WHERE email = ? ORDER BY id", (email,)
        )
        return [(serializar(linha, CAMPOS_DA_SESSAO), linha["senha"]) for linha in linhas]

    def existe_email(self, email):
        consulta = "SELECT 1 FROM usuarios WHERE email = ?"
        return self.database.connection().execute(consulta, (email,)).fetchone() is not None

    def inserir(self, nome, email, senha_hash, tipo):
        cursor = self.database.connection().execute(
            "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
            (nome, email, senha_hash, tipo),
        )
        return cursor.lastrowid

    def contar(self):
        return self.database.connection().execute("SELECT COUNT(*) FROM usuarios").fetchone()[0]
