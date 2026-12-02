from src.controllers.responses import corpo_json, sucesso
from src.validators.pedido_validator import validar_pedido, validar_status


class PedidoController:
    def __init__(self, pedidos, relatorios):
        self.pedidos = pedidos
        self.relatorios = relatorios

    def listar(self):
        return sucesso(dados=self.pedidos.listar())

    def listar_por_usuario(self, usuario_id):
        return sucesso(dados=self.pedidos.listar_por_usuario(usuario_id))

    def criar(self):
        resultado = self.pedidos.criar(*validar_pedido(corpo_json()))
        return sucesso(201, dados=resultado, mensagem="Pedido criado com sucesso")

    def atualizar_status(self, pedido_id):
        self.pedidos.atualizar_status(pedido_id, validar_status(corpo_json()))
        return sucesso(mensagem="Status atualizado")

    def relatorio_vendas(self):
        return sucesso(dados=self.relatorios.vendas())
