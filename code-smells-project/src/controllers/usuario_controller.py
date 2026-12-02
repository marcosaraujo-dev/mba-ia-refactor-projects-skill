from src.controllers.responses import corpo_json, sucesso
from src.validators.usuario_validator import validar_cadastro, validar_login


class UsuarioController:
    def __init__(self, usuarios):
        self.usuarios = usuarios

    def listar(self):
        return sucesso(dados=self.usuarios.listar())

    def obter(self, usuario_id):
        return sucesso(dados=self.usuarios.obter(usuario_id))

    def criar(self):
        usuario_id = self.usuarios.cadastrar(*validar_cadastro(corpo_json()))
        return sucesso(201, dados={"id": usuario_id})

    def login(self):
        usuario = self.usuarios.autenticar(*validar_login(corpo_json()))
        return sucesso(dados=usuario, mensagem="Login OK")
