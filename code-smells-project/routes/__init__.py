"""Tabela de rotas: método, caminho, endpoint, handler e guarda de acesso (uma linha por rota)."""
from flask import Blueprint

from controllers import (admin_controller, geral_controller, pedido_controller, produto_controller,
                         relatorio_controller, usuario_controller)
from middlewares.auth import admin_token_obrigatorio, autenticado, privilegiado

PUBLICA = None

# (caminho, endpoint, handler, métodos, guarda)
ROTAS = (
    ("/", "index", geral_controller.index, ["GET"], PUBLICA),
    ("/health", "health_check", geral_controller.health_check, ["GET"], PUBLICA),

    ("/produtos", "listar_produtos", produto_controller.listar_produtos, ["GET"], autenticado),
    ("/produtos/busca", "buscar_produtos", produto_controller.buscar_produtos, ["GET"], autenticado),
    ("/produtos/<int:produto_id>", "buscar_produto", produto_controller.buscar_produto, ["GET"], autenticado),
    ("/produtos", "criar_produto", produto_controller.criar_produto, ["POST"], privilegiado),
    ("/produtos/<int:produto_id>", "atualizar_produto", produto_controller.atualizar_produto, ["PUT"], privilegiado),
    ("/produtos/<int:produto_id>", "deletar_produto", produto_controller.deletar_produto, ["DELETE"], privilegiado),

    ("/usuarios", "listar_usuarios", usuario_controller.listar_usuarios, ["GET"], privilegiado),
    ("/usuarios/<int:usuario_id>", "buscar_usuario", usuario_controller.buscar_usuario, ["GET"], autenticado),
    ("/usuarios", "criar_usuario", usuario_controller.criar_usuario, ["POST"], PUBLICA),
    ("/login", "login", usuario_controller.login, ["POST"], PUBLICA),

    ("/pedidos", "criar_pedido", pedido_controller.criar_pedido, ["POST"], autenticado),
    ("/pedidos", "listar_todos_pedidos", pedido_controller.listar_todos_pedidos, ["GET"], privilegiado),
    ("/pedidos/usuario/<int:usuario_id>", "listar_pedidos_usuario",
     pedido_controller.listar_pedidos_usuario, ["GET"], autenticado),
    ("/pedidos/<int:pedido_id>/status", "atualizar_status_pedido",
     pedido_controller.atualizar_status_pedido, ["PUT"], privilegiado),

    ("/relatorios/vendas", "relatorio_vendas", relatorio_controller.relatorio_vendas, ["GET"], privilegiado),

    ("/admin/reset-db", "reset_database", admin_controller.reset_database, ["POST"], admin_token_obrigatorio),
    ("/admin/query", "executar_query", admin_controller.executar_query, ["POST"], admin_token_obrigatorio),
)


def register_routes(app):
    rotas = Blueprint("api", __name__)
    for caminho, endpoint, handler, metodos, guarda in ROTAS:
        view = guarda(handler) if guarda else handler
        rotas.add_url_rule(caminho, endpoint, view, methods=metodos)
    app.register_blueprint(rotas)
