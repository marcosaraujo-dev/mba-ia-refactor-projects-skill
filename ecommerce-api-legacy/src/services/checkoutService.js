const { PAYMENT_STATUS, MESSAGES } = require('../utils/constants');
const { AppError, badRequest, unauthorized, notFound } = require('../utils/errors');
const { hashPassword, verifyPassword } = require('./passwordService');

class CheckoutService {
    constructor({ db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel, paymentGateway, logger }) {
        this.db = db;
        this.userModel = userModel;
        this.courseModel = courseModel;
        this.enrollmentModel = enrollmentModel;
        this.paymentModel = paymentModel;
        this.auditLogModel = auditLogModel;
        this.paymentGateway = paymentGateway;
        this.logger = logger;
    }

    // Toda a operação roda em uma única transação: recusa ou falha desfaz tudo.
    checkout(input) {
        return this.db.transaction(async (tx) => {
            const course = await this.courseModel.findActiveById(input.courseId, tx);
            if (!course) throw notFound(MESSAGES.COURSE_NOT_FOUND);

            const userId = await this.resolveUser(input, tx);

            const status = await this.paymentGateway.authorize(input.card);
            if (status !== PAYMENT_STATUS.PAID) throw new AppError(400, MESSAGES.PAYMENT_DENIED);

            const enrollmentId = await this.enrollmentModel.create({ userId, courseId: input.courseId }, tx);
            await this.paymentModel.create({ enrollmentId, amount: course.price, status }, tx);
            await this.auditLogModel.record(`Checkout curso ${input.courseId} por ${userId}`, tx);

            this.logger.info('Checkout concluído', { userId, courseId: input.courseId, enrollmentId });
            return { enrollmentId };
        });
    }

    // Conta existente exige senha válida; conta nova exige senha informada.
    async resolveUser({ name, email, password }, tx) {
        const user = await this.userModel.findByEmail(email, tx);

        if (user) {
            const valid = password !== null && await verifyPassword(password, user.pass);
            if (!valid) throw unauthorized();
            return user.id;
        }

        if (password === null) throw badRequest();
        const passwordHash = await hashPassword(password);
        return this.userModel.create({ name, email, passwordHash }, tx);
    }
}

module.exports = CheckoutService;
