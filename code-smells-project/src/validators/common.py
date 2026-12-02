"""Conversões de tipos usadas pelos validadores."""
import math
import re

from src.constants import MAIOR_INTEIRO

INTEIRO_EM_TEXTO = re.compile(r"^\s*-?\d{1,30}\s*$")
MENSAGEM_DADOS_INVALIDOS = "Dados inválidos"


def eh_numero(valor):
    """Número finito que cabe no banco. bool não conta como número."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        return False
    if isinstance(valor, int):
        return abs(valor) <= MAIOR_INTEIRO
    return math.isfinite(valor)


def como_inteiro(valor):
    """Aceita inteiro ou número sem parte fracionária; devolve None caso contrário."""
    if not eh_numero(valor) or valor != int(valor):
        return None
    return int(valor)


def como_identificador(valor):
    """Como `como_inteiro`, aceitando também o id enviado como texto."""
    if isinstance(valor, str):
        return int(valor) if INTEIRO_EM_TEXTO.match(valor) else None
    return como_inteiro(valor)
