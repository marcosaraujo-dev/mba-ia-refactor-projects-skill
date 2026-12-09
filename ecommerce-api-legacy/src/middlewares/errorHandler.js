const { AppError } = require('../utils/errors');
const { MESSAGES } = require('../utils/constants');

const BAD_REQUEST = 400;
const INTERNAL_ERROR = 500;

// Handler central: erros da aplicação mantêm status/mensagem; o resto vira 500 genérico.
function createErrorHandler(logger) {
    // eslint-disable-next-line no-unused-vars
    return (err, req, res, next) => {
        if (err instanceof AppError) return res.status(err.status).send(err.message);

        if (err.type === 'entity.parse.failed') {
            return res.status(BAD_REQUEST).json({ error: MESSAGES.INVALID_JSON });
        }
        if (err.status >= BAD_REQUEST && err.status < INTERNAL_ERROR) {
            return res.status(err.status).send(MESSAGES.BAD_REQUEST);
        }

        logger.error('Erro não tratado', { message: err.message, stack: err.stack });
        return res.status(INTERNAL_ERROR).send(MESSAGES.INTERNAL_ERROR);
    };
}

module.exports = createErrorHandler;
