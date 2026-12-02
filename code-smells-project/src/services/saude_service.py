"""Verificação de saúde da aplicação."""


class SaudeService:
    def __init__(self, produtos, usuarios, pedidos, settings):
        self.produtos = produtos
        self.usuarios = usuarios
        self.pedidos = pedidos
        self.settings = settings

    def verificar(self):
        return {
            "status": "ok",
            "database": "connected",
            "counts": {
                "produtos": self.produtos.contar(),
                "usuarios": self.usuarios.contar(),
                "pedidos": self.pedidos.contar(),
            },
            "versao": self.settings.version,
            "ambiente": self.settings.environment,
        }
