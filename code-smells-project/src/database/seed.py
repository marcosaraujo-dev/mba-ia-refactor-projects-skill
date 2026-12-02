"""Dados de exemplo inseridos quando o banco está vazio."""
import logging
import secrets
from contextlib import closing

from werkzeug.security import generate_password_hash

from src.constants import TIPO_ADMIN, TIPO_CLIENTE

logger = logging.getLogger(__name__)

PRODUTOS = (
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
)

# (chave, nome, e-mail, senha de demonstração, tipo)
USUARIOS = (
    ("admin", "Admin", "admin@loja.com", "admin123", TIPO_ADMIN),
    ("joao", "João Silva", "joao@email.com", "123456", TIPO_CLIENTE),
    ("maria", "Maria Santos", "maria@email.com", "senha123", TIPO_CLIENTE),
)


def popular(database, settings):
    with closing(database.open()) as connection:
        connection.execute("BEGIN IMMEDIATE")
        if connection.execute("SELECT COUNT(*) FROM produtos").fetchone()[0] == 0:
            connection.executemany(
                "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
                PRODUTOS,
            )
            if connection.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
                connection.executemany(
                    "INSERT INTO usuarios (nome, email, senha, tipo) VALUES (?, ?, ?, ?)",
                    [
                        (nome, email, generate_password_hash(_senha(settings, chave, demonstracao)), tipo)
                        for chave, nome, email, demonstracao, tipo in USUARIOS
                    ],
                )
        connection.commit()


def _senha(settings, chave, demonstracao):
    """Variável de ambiente; sem ela, a de demonstração fora de produção e uma aleatória em produção."""
    configurada = settings.seed_passwords.get(chave)
    if configurada:
        return configurada
    if settings.production:
        logger.warning("usuário de exemplo '%s' criado com senha aleatória", chave)
        return secrets.token_urlsafe(24)
    return demonstracao
