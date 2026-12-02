from src.constants import MAIOR_INTEIRO


def inteiro_sql(valor):
    """Limita ao intervalo do SQLite: um id fora dele simplesmente não é encontrado."""
    return max(-MAIOR_INTEIRO, min(valor, MAIOR_INTEIRO))
