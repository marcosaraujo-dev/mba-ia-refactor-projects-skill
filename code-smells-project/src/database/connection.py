"""Conexão SQLite por requisição e controle de transação."""
import sqlite3
from contextlib import contextmanager
from pathlib import Path

from flask import g


class Database:
    def __init__(self, path):
        self.path = path

    def open(self):
        """Abre uma conexão nova em modo autocommit; transações são explícitas."""
        connection = sqlite3.connect(self.path, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def open_read_only(self):
        uri = Path(self.path).resolve().as_uri() + "?mode=ro"
        connection = sqlite3.connect(uri, uri=True)
        connection.row_factory = sqlite3.Row
        return connection

    def connection(self):
        if "db_connection" not in g:
            g.db_connection = self.open()
        return g.db_connection

    def close(self, _error=None):
        connection = g.pop("db_connection", None)
        if connection is not None:
            connection.close()

    @contextmanager
    def transaction(self):
        """Commit no sucesso, rollback em qualquer exceção. IMMEDIATE serializa os escritores."""
        connection = self.connection()
        connection.execute("BEGIN IMMEDIATE")
        try:
            yield connection
        except BaseException:
            connection.rollback()
            raise
        connection.commit()
