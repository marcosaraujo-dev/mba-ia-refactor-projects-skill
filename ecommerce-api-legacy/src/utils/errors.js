const { MESSAGES } = require('./constants');

class AppError extends Error {
    constructor(status, message) {
        super(message);
        this.status = status;
    }
}

const badRequest = () => new AppError(400, MESSAGES.BAD_REQUEST);
const unauthorized = () => new AppError(401, MESSAGES.ACCESS_DENIED);
const forbidden = () => new AppError(403, MESSAGES.ACCESS_DENIED);
const notFound = (message) => new AppError(404, message);

module.exports = { AppError, badRequest, unauthorized, forbidden, notFound };
