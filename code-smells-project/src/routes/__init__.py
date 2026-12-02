"""Mapeamento de método e caminho para os controllers."""
from flask import Blueprint


def _blueprint(nome, rotas):
    blueprint = Blueprint(nome, __name__)
    for metodo, caminho, view in rotas:
        blueprint.add_url_rule(caminho, view.__name__, view, methods=[metodo])
    return blueprint


def registrar_rotas(app, controllers, exigir_admin):
    produtos = controllers["produtos"]
    usuarios = controllers["usuarios"]
    pedidos = controllers["pedidos"]
    sistema = controllers["sistema"]
    admin = controllers["admin"]

    app.register_blueprint(_blueprint("produtos", (
        ("GET", "/produtos", produtos.listar),
        ("GET", "/produtos/busca", produtos.pesquisar),
        ("GET", "/produtos/<int:produto_id>", produtos.obter),
        ("POST", "/produtos", produtos.criar),
        ("PUT", "/produtos/<int:produto_id>", produtos.atualizar),
        ("DELETE", "/produtos/<int:produto_id>", produtos.excluir),
    )))
    app.register_blueprint(_blueprint("usuarios", (
        ("GET", "/usuarios", usuarios.listar),
        ("GET", "/usuarios/<int:usuario_id>", usuarios.obter),
        ("POST", "/usuarios", usuarios.criar),
        ("POST", "/login", usuarios.login),
    )))
    app.register_blueprint(_blueprint("pedidos", (
        ("POST", "/pedidos", pedidos.criar),
        ("GET", "/pedidos", pedidos.listar),
        ("GET", "/pedidos/usuario/<int:usuario_id>", pedidos.listar_por_usuario),
        ("PUT", "/pedidos/<int:pedido_id>/status", pedidos.atualizar_status),
        ("GET", "/relatorios/vendas", pedidos.relatorio_vendas),
    )))
    app.register_blueprint(_blueprint("sistema", (
        ("GET", "/", sistema.index),
        ("GET", "/health", sistema.health),
    )))
    app.register_blueprint(_blueprint("admin", (
        ("POST", "/admin/reset-db", exigir_admin(admin.resetar_banco)),
        ("POST", "/admin/query", exigir_admin(admin.executar_query)),
    )))
