from flask import request

from src.controllers.responses import sucesso
from src.errors import ValidationError


class AdminController:
    def __init__(self, admin):
        self.admin = admin

    def resetar_banco(self):
        self.admin.resetar_banco()
        return sucesso(mensagem="Banco de dados resetado")

    def executar_query(self):
        # sem silent: tipo de conteúdo errado (415) e JSON malformado (400) já eram rejeitados assim
        dados = request.get_json()
        sql = dados.get("sql", "") if isinstance(dados, dict) else ""
        if not sql or not isinstance(sql, str):
            raise ValidationError("Query não informada")
        return sucesso(dados=self.admin.consultar(sql))
