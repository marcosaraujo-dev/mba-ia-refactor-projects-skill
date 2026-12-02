from flask import request

from src.controllers.responses import corpo_json, sucesso
from src.validators.produto_validator import validar_faixa_de_preco, validar_produto


class ProdutoController:
    def __init__(self, produtos):
        self.produtos = produtos

    def listar(self):
        return sucesso(dados=self.produtos.listar())

    def pesquisar(self):
        resultados = self.produtos.pesquisar(
            request.args.get("q", ""),
            request.args.get("categoria"),
            validar_faixa_de_preco(request.args.get("preco_min"), "preco_min"),
            validar_faixa_de_preco(request.args.get("preco_max"), "preco_max"),
        )
        return sucesso(dados=resultados, total=len(resultados))

    def obter(self, produto_id):
        return sucesso(dados=self.produtos.obter(produto_id))

    def criar(self):
        produto_id = self.produtos.criar(validar_produto(corpo_json()))
        return sucesso(201, dados={"id": produto_id}, mensagem="Produto criado")

    def atualizar(self, produto_id):
        # a existência é checada antes do corpo
        self.produtos.exigir_existente(produto_id)
        self.produtos.atualizar(produto_id, validar_produto(corpo_json()))
        return sucesso(mensagem="Produto atualizado")

    def excluir(self, produto_id):
        self.produtos.excluir(produto_id)
        return sucesso(mensagem="Produto deletado")
