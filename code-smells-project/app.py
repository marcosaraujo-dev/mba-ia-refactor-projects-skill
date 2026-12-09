"""Composition root: cria a aplicação Flask. Execução: `python app.py`."""
import logging

from flask import Flask
from flask_cors import CORS

import database
from config import Settings
from middlewares.error_handler import register_error_handlers
from routes import register_routes

logger = logging.getLogger(__name__)


def create_app(settings=None):
    settings = settings or Settings()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    app = Flask(__name__)
    app.config["SETTINGS"] = settings
    app.config["SECRET_KEY"] = settings.secret_key
    app.config["DEBUG"] = settings.debug
    CORS(app, origins=settings.cors_origins)

    database.init_app(app)
    register_routes(app)
    register_error_handlers(app)
    return app


app = create_app()

if __name__ == "__main__":
    configuracao = app.config["SETTINGS"]
    logger.info("Servidor iniciado em http://%s:%s", configuracao.host, configuracao.port)
    app.run(host=configuracao.host, port=configuracao.port, debug=configuracao.debug)
