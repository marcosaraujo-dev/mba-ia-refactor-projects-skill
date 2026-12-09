"""Regras de usuários e autenticação por senha."""
import logging

from werkzeug.security import check_password_hash, generate_password_hash

from constants import TIPO_CLIENTE
from database import get_db
from exceptions import NotFoundError, UnauthorizedError
from models import usuario_model

logger = logging.getLogger(__name__)


def listar():
    return usuario_model.listar(get_db())


def obter(usuario_id):
    usuario = usuario_model.buscar_por_id(get_db(), usuario_id)
    if not usuario:
        raise NotFoundError("Usuário não encontrado")
    return usuario


def criar(novo_usuario):
    db = get_db()
    with db:
        usuario_id = usuario_model.criar(
            db, novo_usuario.nome, novo_usuario.email,
            generate_password_hash(novo_usuario.senha), TIPO_CLIENTE,
        )
    logger.info("Usuário criado: id %s", usuario_id)
    return usuario_id


def autenticar(credenciais):
    """Retorna o usuário (sem senha) cujo hash confere com a senha; senão, 401."""
    for conta in usuario_model.buscar_credenciais_por_email(get_db(), credenciais.email):
        if check_password_hash(conta["senha"], credenciais.senha):
            logger.info("Login bem-sucedido: usuário %s", conta["id"])
            return {"id": conta["id"], "nome": conta["nome"], "email": conta["email"], "tipo": conta["tipo"]}
    logger.warning("Login falhou")
    raise UnauthorizedError("Email ou senha inválidos", sucesso=False)
