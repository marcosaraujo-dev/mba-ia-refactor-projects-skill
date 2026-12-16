"""Commit com tradução de falhas do banco para erros de aplicação."""
import logging

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from exceptions import ConflictError, PersistenceError

logger = logging.getLogger(__name__)


def commit_or_fail(session, message, conflict_message=None):
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        if conflict_message:
            raise ConflictError(conflict_message) from error
        logger.exception(message)
        raise PersistenceError(message) from error
    except SQLAlchemyError as error:
        session.rollback()
        logger.exception(message)
        raise PersistenceError(message) from error
