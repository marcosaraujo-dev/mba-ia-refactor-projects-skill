"""Casos de uso de produtos."""
import logging

from src.errors import NotFoundError

logger = logging.getLogger(__name__)

NAO_ENCONTRADO = "Produto não encontrado"


class ProdutoService:
    def __init__(self, produtos):
        self.produtos = produtos

    def listar(self):
        return self.produtos.listar()

    def pesquisar(self, termo, categoria, preco_min, preco_max):
        return self.produtos.pesquisar(termo, categoria, preco_min, preco_max)

    def obter(self, produto_id):
        produto = self.produtos.buscar_por_id(produto_id)
        if not produto:
            raise NotFoundError(NAO_ENCONTRADO, informar_sucesso=True)
        return produto

    def exigir_existente(self, produto_id):
        if not self.produtos.buscar_por_id(produto_id):
            raise NotFoundError(NAO_ENCONTRADO)

    def criar(self, dados):
        produto_id = self.produtos.inserir(dados)
        logger.info("produto %s criado", produto_id)
        return produto_id

    def atualizar(self, produto_id, dados):
        self.produtos.atualizar(produto_id, dados)

    def excluir(self, produto_id):
        self.exigir_existente(produto_id)
        self.produtos.excluir(produto_id)
        logger.info("produto %s excluído", produto_id)
