"""Composition root: cria configuração, banco, dependências e registra as rotas."""
from flask import Flask
from flask_cors import CORS

from src.config import Settings
from src.controllers.admin_controller import AdminController
from src.controllers.pedido_controller import PedidoController
from src.controllers.produto_controller import ProdutoController
from src.controllers.sistema_controller import SistemaController
from src.controllers.usuario_controller import UsuarioController
from src.database.connection import Database
from src.database.schema import converter_senhas_em_hash, criar_tabelas
from src.database.seed import popular
from src.errors import register_error_handlers
from src.middlewares.admin_auth import exigir_token_admin
from src.models.admin_model import AdminModel
from src.models.pedido_model import PedidoModel
from src.models.produto_model import ProdutoModel
from src.models.usuario_model import UsuarioModel
from src.routes import registrar_rotas
from src.services.admin_service import AdminService
from src.services.notificacao_service import NotificacaoService
from src.services.pedido_service import PedidoService
from src.services.produto_service import ProdutoService
from src.services.relatorio_service import RelatorioService
from src.services.saude_service import SaudeService
from src.services.usuario_service import UsuarioService


def create_app(settings=None):
    settings = settings or Settings()
    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.secret_key
    app.config["DEBUG"] = settings.debug
    CORS(app, origins=settings.cors_origins)

    database = Database(settings.database_path)
    criar_tabelas(database)
    popular(database, settings)
    converter_senhas_em_hash(database)
    app.teardown_appcontext(database.close)

    register_error_handlers(app)
    registrar_rotas(app, _montar_controllers(database, settings), exigir_token_admin(settings.admin_token))
    app.extensions["settings"] = settings
    return app


def _montar_controllers(database, settings):
    produtos = ProdutoModel(database)
    usuarios = UsuarioModel(database)
    pedidos = PedidoModel(database)

    pedido_service = PedidoService(database, pedidos, produtos, usuarios, NotificacaoService())
    return {
        "produtos": ProdutoController(ProdutoService(produtos)),
        "usuarios": UsuarioController(UsuarioService(database, usuarios)),
        "pedidos": PedidoController(pedido_service, RelatorioService(pedidos)),
        "sistema": SistemaController(SaudeService(produtos, usuarios, pedidos, settings), settings),
        "admin": AdminController(AdminService(AdminModel(database))),
    }
