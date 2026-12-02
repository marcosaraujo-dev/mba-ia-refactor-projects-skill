"""Operações administrativas sobre o banco."""
import sqlite3
from contextlib import closing

# filhos antes dos pais, por causa das chaves estrangeiras
COMANDOS_DE_LIMPEZA = (
    "DELETE FROM itens_pedido",
    "DELETE FROM pedidos",
    "DELETE FROM produtos",
    "DELETE FROM usuarios",
)
ACOES_DE_LEITURA = (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION, sqlite3.SQLITE_RECURSIVE)
COLUNAS_OCULTAS = (("usuarios", "senha"),)


class EscritaNegada(Exception):
    """A instrução enviada tentou algo além de ler dados."""


class AdminModel:
    def __init__(self, database):
        self.database = database

    def apagar_tudo(self):
        with self.database.transaction() as connection:
            for comando in COMANDOS_DE_LIMPEZA:
                connection.execute(comando)

    def consultar(self, sql):
        """Executa uma única instrução em conexão somente leitura; senhas voltam nulas."""
        negadas = []

        def autorizar(acao, tabela, coluna, *_):
            if acao not in ACOES_DE_LEITURA:
                negadas.append(acao)
                return sqlite3.SQLITE_DENY
            if acao == sqlite3.SQLITE_READ and (str(tabela).lower(), str(coluna).lower()) in COLUNAS_OCULTAS:
                return sqlite3.SQLITE_IGNORE
            return sqlite3.SQLITE_OK

        with closing(self.database.open_read_only()) as connection:
            connection.set_authorizer(autorizar)
            try:
                return [dict(linha) for linha in connection.execute(sql).fetchall()]
            except (sqlite3.Warning, sqlite3.ProgrammingError) as error:
                # mais de uma instrução na mesma chamada
                raise EscritaNegada() from error
            except sqlite3.DatabaseError as error:
                if negadas:
                    raise EscritaNegada() from error
                raise
