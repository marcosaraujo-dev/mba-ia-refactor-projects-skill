const { MESSAGES } = require('../config/constants');

class AppError extends Error {
    constructor(status, message, options) {
        super(message, options);
        this.name = this.constructor.name;
        this.status = status;
    }
}

class ValidationError extends AppError {
    constructor(message = MESSAGES.BAD_REQUEST) {
        super(400, message);
    }
}

class ForbiddenError extends AppError {
    constructor(message = MESSAGES.FORBIDDEN) {
        super(403, message);
    }
}

class NotFoundError extends AppError {
    constructor(message) {
        super(404, message);
    }
}

class DatabaseError extends AppError {
    constructor(message, cause) {
        super(500, message, { cause });
    }
}

// Executa uma operação de banco associando a ela a mensagem pública em caso de falha.
async function withDatabaseMessage(message, operation) {
    try {
        return await operation();
    } catch (error) {
        throw new DatabaseError(message, error);
    }
}

module.exports = { AppError, ValidationError, ForbiddenError, NotFoundError, DatabaseError, withDatabaseMessage };
