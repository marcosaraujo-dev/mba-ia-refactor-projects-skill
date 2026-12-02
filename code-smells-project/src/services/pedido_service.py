"""Regras de pedido: estoque, total, transação e notificações."""
from src.constants import STATUS_PENDENTE
from src.errors import BusinessError
from src.validators.common import como_identificador
from src.validators.pedido_validator import MENSAGEM_ITEM_INVALIDO, validar_produto_do_item, validar_quantidade


class PedidoService:
    def __init__(self, database, pedidos, produtos, usuarios, notificacoes):
        self.database = database
        self.pedidos = pedidos
        self.produtos = produtos
        self.usuarios = usuarios
        self.notificacoes = notificacoes

    def listar(self):
        return self.pedidos.listar()

    def listar_por_usuario(self, usuario_id):
        return self.pedidos.listar_por_usuario(usuario_id)

    def criar(self, usuario_informado, itens):
        with self.database.transaction():
            linhas, total = self._reservar(itens)
            usuario_id = self._usuario_existente(usuario_informado)
            pedido_id = self.pedidos.inserir(usuario_id, STATUS_PENDENTE, total)
            for produto, quantidade in linhas:
                self.pedidos.inserir_item(pedido_id, produto["id"], quantidade, produto["preco"])
                if not self.produtos.baixar_estoque(produto["id"], quantidade):
                    raise _estoque_insuficiente(produto)
        self.notificacoes.pedido_criado(pedido_id, usuario_id)
        return {"pedido_id": pedido_id, "total": total}

    def atualizar_status(self, pedido_id, status):
        self.pedidos.atualizar_status(pedido_id, status)
        self.notificacoes.status_alterado(pedido_id, status)

    def _reservar(self, itens):
        """Confere cada item contra o estoque, somando produtos repetidos."""
        linhas, reservado, total = [], {}, 0
        quantidade_invalida = False
        for item in itens:
            informado, produto_id = validar_produto_do_item(item)
            produto = None if produto_id is None else self.produtos.buscar_por_id(produto_id)
            if not produto:
                raise BusinessError(f"Produto {informado} não encontrado")
            enviada = item.get("quantidade")
            if isinstance(enviada, (int, float)) and produto["estoque"] < enviada:
                raise _estoque_insuficiente(produto)
            quantidade = validar_quantidade(enviada)
            acumulado = reservado.get(produto["id"], 0) + max(quantidade, 0)
            if produto["estoque"] < acumulado:
                raise _estoque_insuficiente(produto)
            reservado[produto["id"]] = acumulado
            quantidade_invalida = quantidade_invalida or quantidade < 1
            linhas.append((produto, quantidade))
            total += produto["preco"] * quantidade
        # checada depois do laço para não mudar a mensagem de rejeições que já existiam
        if quantidade_invalida:
            raise BusinessError(MENSAGEM_ITEM_INVALIDO)
        return linhas, total

    def _usuario_existente(self, informado):
        usuario_id = como_identificador(informado)
        usuario = None if usuario_id is None else self.usuarios.buscar_por_id(usuario_id)
        if not usuario:
            raise BusinessError("Usuário não encontrado")
        return usuario["id"]


def _estoque_insuficiente(produto):
    return BusinessError(f"Estoque insuficiente para {produto['nome']}")
