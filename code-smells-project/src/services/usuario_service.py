"""Cadastro e autenticação de usuários."""
import logging

from werkzeug.security import check_password_hash, generate_password_hash

from src.constants import TIPO_CLIENTE
from src.errors import NotFoundError, UnauthorizedError, ValidationError

logger = logging.getLogger(__name__)


class UsuarioService:
    def __init__(self, database, usuarios):
        self.database = database
        self.usuarios = usuarios

    def listar(self):
        return self.usuarios.listar()

    def obter(self, usuario_id):
        usuario = self.usuarios.buscar_por_id(usuario_id)
        if not usuario:
            raise NotFoundError("Usuário não encontrado")
        return usuario

    def cadastrar(self, nome, email, senha):
        senha_hash = generate_password_hash(senha)
        with self.database.transaction():
            if self.usuarios.existe_email(email):
                raise ValidationError("Email já cadastrado")
            usuario_id = self.usuarios.inserir(nome, email, senha_hash, TIPO_CLIENTE)
        logger.info("usuário %s criado", usuario_id)
        return usuario_id

    def autenticar(self, email, senha):
        for usuario, senha_hash in self.usuarios.credenciais_por_email(email):
            if senha_hash and check_password_hash(senha_hash, senha):
                logger.info("login do usuário %s", usuario["id"])
                return usuario
        logger.warning("tentativa de login recusada")
        raise UnauthorizedError("Email ou senha inválidos", informar_sucesso=True)
