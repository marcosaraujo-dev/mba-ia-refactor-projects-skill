"""Transação única por operação: commit no sucesso, rollback em qualquer falha."""
import logging
from contextlib import contextmanager

from sqlalchemy.exc import SQLAlchemyError

from database import db
from utils.errors import AppError, ServerError

logger = logging.getLogger(__name__)


@contextmanager
def transaction(error_message):
    try:
        yield
        db.session.commit()
    except AppError:
        db.session.rollback()
        raise
    except SQLAlchemyError:
        db.session.rollback()
        logger.exception(error_message)
        raise ServerError(error_message)
