const { STATUS_CODES } = require('node:http');
const { MESSAGES } = require('../config/constants');
const { AppError } = require('../utils/errors');

function publicResponse(error) {
    if (error instanceof AppError) return { status: error.status, message: error.message };
    // Erros de leitura do corpo (express.json) trazem um status 4xx.
    if (error.status >= 400 && error.status < 500) {
        return { status: error.status, message: STATUS_CODES[error.status] };
    }
    const fromDatabase = String(error.code).startsWith('SQLITE');
    return { status: 500, message: fromDatabase ? MESSAGES.DATABASE_ERROR : MESSAGES.INTERNAL_ERROR };
}

function createErrorHandler({ logger }) {
    // O Express identifica um handler de erro pelos quatro parâmetros.
    return (error, req, res, next) => {
        if (res.headersSent) return next(error);
        const { status, message } = publicResponse(error);
        if (status >= 500) logger.error(`Falha em ${req.method} ${req.path}`, error);
        res.status(status).send(message);
    };
}

module.exports = { createErrorHandler };
