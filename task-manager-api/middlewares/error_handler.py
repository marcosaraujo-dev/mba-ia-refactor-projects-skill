from flask import jsonify
from werkzeug.exceptions import HTTPException

from database import db
from utils.errors import AppError


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error):
        return jsonify({'error': str(error)}), error.status

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return error
        db.session.rollback()
        app.logger.exception('erro não tratado')
        return jsonify({'error': 'Erro interno'}), 500
