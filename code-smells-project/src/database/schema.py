"""Criação das tabelas e conversão de senhas antigas em hash."""
import logging
import re
from contextlib import closing

from werkzeug.security import generate_password_hash

logger = logging.getLogger(__name__)

TABELAS = (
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
    # produto_id não tem chave estrangeira: excluir produto com histórico continua permitido
    """
    CREATE TABLE IF NOT EXISTS itens_pedido (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pedido_id INTEGER REFERENCES pedidos(id) ON DELETE CASCADE,
        produto_id INTEGER,
        quantidade INTEGER,
        preco_unitario REAL
    )
    """,
)

FORMATO_DE_HASH = re.compile(r"^(scrypt|pbkdf2):[^$]+\$[^$]+\$[0-9a-f]+$")


def criar_tabelas(database):
    with closing(database.open()) as connection:
        for comando in TABELAS:
            connection.execute(comando)


def converter_senhas_em_hash(database):
    """Bancos criados pela versão anterior guardavam a senha em texto puro."""
    with closing(database.open()) as connection:
        connection.execute("BEGIN IMMEDIATE")
        linhas = connection.execute("SELECT id, senha FROM usuarios WHERE senha IS NOT NULL").fetchall()
        antigas = [linha for linha in linhas if not FORMATO_DE_HASH.match(str(linha["senha"]))]
        connection.executemany(
            "UPDATE usuarios SET senha = ? WHERE id = ?",
            [(generate_password_hash(str(linha["senha"])), linha["id"]) for linha in antigas],
        )
        connection.commit()
    if antigas:
        logger.info("%d senha(s) convertida(s) em hash", len(antigas))
