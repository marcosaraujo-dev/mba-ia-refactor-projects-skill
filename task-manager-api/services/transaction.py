import logging
from contextlib import contextmanager

from database import db
from utils.errors import PersistenceError

logger = logging.getLogger(__name__)


@contextmanager
def unit_of_work(error_message):
    """Um único commit; em falha faz rollback, registra o detalhe e devolve a mensagem pública."""
    try:
        yield db.session
        db.session.commit()
    except Exception as error:
        db.session.rollback()
        logger.exception(error_message)
        raise PersistenceError(error_message) from error
