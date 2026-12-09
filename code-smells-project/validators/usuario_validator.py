"""Validação de cadastro e login."""
from collections import namedtuple

from exceptions import ValidationError

NovoUsuario = namedtuple("NovoUsuario", "nome email senha")
Credenciais = namedtuple("Credenciais", "email senha")


def _texto_preenchido(valor):
    return isinstance(valor, str) and bool(valor)


def validar_novo_usuario(dados):
    if not isinstance(dados, dict) or not dados:
        raise ValidationError("Dados inválidos")
    nome, email, senha = dados.get("nome", ""), dados.get("email", ""), dados.get("senha", "")
    if not (_texto_preenchido(nome) and _texto_preenchido(email) and _texto_preenchido(senha)):
        raise ValidationError("Nome, email e senha são obrigatórios")
    return NovoUsuario(nome, email, senha)


def validar_credenciais(dados):
    if not isinstance(dados, dict):
        raise ValidationError("Dados inválidos")
    email, senha = dados.get("email", ""), dados.get("senha", "")
    if not (_texto_preenchido(email) and _texto_preenchido(senha)):
        raise ValidationError("Email e senha são obrigatórios")
    return Credenciais(email, senha)
