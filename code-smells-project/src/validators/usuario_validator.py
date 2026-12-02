"""Validação de cadastro e login."""
from src.errors import ValidationError
from src.validators.common import MENSAGEM_DADOS_INVALIDOS


def _exigir_textos(*valores):
    if not all(isinstance(valor, str) for valor in valores):
        raise ValidationError(MENSAGEM_DADOS_INVALIDOS)


def validar_cadastro(dados):
    if not dados or not isinstance(dados, dict):
        raise ValidationError(MENSAGEM_DADOS_INVALIDOS)
    nome, email, senha = (dados.get(campo, "") for campo in ("nome", "email", "senha"))
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    _exigir_textos(nome, email, senha)
    return nome, email, senha


def validar_login(dados):
    dados = dados if isinstance(dados, dict) else {}
    email, senha = dados.get("email", ""), dados.get("senha", "")
    if not email or not senha:
        raise ValidationError("Email e senha são obrigatórios")
    _exigir_textos(email, senha)
    return email, senha
