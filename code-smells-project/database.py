"""Conexão SQLite por requisição, schema e seed."""
import logging
import sqlite3

from flask import current_app, g
from werkzeug.security import generate_password_hash

from constants import TIPO_ADMIN, TIPO_CLIENTE

logger = logging.getLogger(__name__)

PREFIXOS_HASH = ("scrypt:", "pbkdf2:")

SCHEMA = (
    """
    CREATE TABLE IF NOT EXISTS produtos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        descricao TEXT,
        preco REAL,
        estoque INTEGER,
        categoria TEXT,
        ativo INTEGER DEFAULT 1,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        email TEXT,
        senha TEXT,
        tipo TEXT DEFAULT 'cliente',
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS pedidos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        usuario_id INTEGER REFERENCES usuarios(id),
        status TEXT DEFAULT 'pendente',
        total REAL,
        criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER REFERENCES pedidos(id),
        produto_id INTEGER REFERENCES produtos(id),
        quantidade INTEGER,
        preco_unitario REAL
    )
    """,
)

PRODUTOS_SEED = [
    ("Notebook Gamer", "Notebook potente para jogos", 5999.99, 10, "informatica"),
    ("Mouse Wireless", "Mouse sem fio ergonômico", 89.90, 50, "informatica"),
    ("Teclado Mecânico", "Teclado mecânico RGB", 299.90, 30, "informatica"),
    ("Monitor 27''", "Monitor 27 polegadas 144hz", 1899.90, 15, "informatica"),
    ("Headset Gamer", "Headset com microfone", 199.90, 25, "informatica"),
    ("Cadeira Gamer", "Cadeira ergonômica", 1299.90, 8, "moveis"),
    ("Webcam HD", "Webcam 1080p", 249.90, 20, "informatica"),
    ("Hub USB", "Hub USB 3.0 7 portas", 79.90, 40, "informatica"),
    ("SSD 1TB", "SSD NVMe 1TB", 449.90, 35, "informatica"),
    ("Camiseta Dev", "Camiseta estampa código", 59.90, 100, "vestuario"),
]

USUARIOS_SEED = [
    ("Admin", "admin@loja.com", "admin123", TIPO_ADMIN),
    ("João Silva", "joao@email.com", "123456", TIPO_CLIENTE),
    ("Maria Santos", "maria@email.com", "senha123", TIPO_CLIENTE),
]


def _conectar(caminho):
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao


def get_db():
    """Conexão da requisição atual (criada sob demanda, fechada no teardown)."""
    if "db" not in g:
        g.db = _conectar(current_app.config["SETTINGS"].database_path)
    return g.db


def close_db(_erro=None):
    conexao = g.pop("db", None)
    if conexao is not None:
        conexao.close()


def _popular_seed(conexao):
    if conexao.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] != 0:
        return
    conexao.executemany(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        PRODUTOS_SEED,
    )
    conexao.executemany(
        "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
        [(nome, email, generate_password_hash(senha), tipo) for nome, email, senha, tipo in USUARIOS_SEED],
    )


def _migrar_senhas_em_texto_puro(conexao):
    linhas = conexao.execute("SELECT id, senha FROM usuarios").fetchall()
    pendentes = [(linha["id"], linha["senha"]) for linha in linhas
                 if not (linha["senha"] or "").startswith(PREFIXOS_HASH)]
    for usuario_id, senha in pendentes:
        conexao.execute("UPDATE usuarios SET senha = ? WHERE id = ?",
                        (generate_password_hash(senha or ""), usuario_id))
    if pendentes:
        logger.info("%d senhas migradas para hash", len(pendentes))


def init_database(caminho):
    """Cria schema, popula o seed na primeira execução e migra senhas antigas."""
    conexao = _conectar(caminho)
    try:
        with conexao:
            for ddl in SCHEMA:
                conexao.execute(ddl)
            _popular_seed(conexao)
            _migrar_senhas_em_texto_puro(conexao)
    finally:
        conexao.close()


def init_app(app):
    app.teardown_appcontext(close_db)
    init_database(app.config["SETTINGS"].database_path)
