const { PAYMENT_STATUS, MESSAGES } = require('../config/constants');
const { ValidationError, NotFoundError, withDatabaseMessage } = require('../utils/errors');
const { hashPassword, randomPassword } = require('../utils/password');
const { assertCheckoutTypes, assertNewPassword, isCourseIdCandidate } = require('../validators/checkoutValidator');

function createCheckoutService({ db, models, paymentService, logger }) {
    const { users, courses, enrollments, payments, auditLogs } = models;

    async function findCourse(courseId) {
        const course = isCourseIdCandidate(courseId)
            ? await withDatabaseMessage(MESSAGES.DATABASE_ERROR, () => courses.findActiveById(courseId))
            : undefined;
        if (!course) throw new NotFoundError(MESSAGES.COURSE_NOT_FOUND);
        return course;
    }

    // Conta existente é reutilizada sem verificar a senha (pendência AP-09).
    async function findOrCreateUser({ name, email, password }, connection) {
        const existing = await withDatabaseMessage(MESSAGES.DATABASE_ERROR,
            () => users.findByEmail(email, connection));
        if (existing) return existing.id;

        assertNewPassword(password);
        const passwordHash = await hashPassword(password || randomPassword());
        return withDatabaseMessage(MESSAGES.USER_CREATION_ERROR,
            () => users.create({ name, email, passwordHash }, connection));
    }

    async function enroll(command, course, status, connection) {
        const userId = await findOrCreateUser(command, connection);
        const enrollmentId = await withDatabaseMessage(MESSAGES.ENROLLMENT_ERROR,
            () => enrollments.create({ userId, courseId: course.id }, connection));
        await withDatabaseMessage(MESSAGES.PAYMENT_ERROR,
            () => payments.create({ enrollmentId, amount: course.price, status }, connection));
        await withDatabaseMessage(MESSAGES.DATABASE_ERROR,
            () => auditLogs.create(`Checkout curso ${course.id} por ${userId}`, connection));
        return { userId, enrollmentId };
    }

    return {
        async checkout(command) {
            const course = await findCourse(command.courseId);
            assertCheckoutTypes(command);

            // O pagamento é decidido antes de qualquer escrita.
            const status = paymentService.authorize(command.cardNumber);
            if (status === PAYMENT_STATUS.DENIED) throw new ValidationError(MESSAGES.PAYMENT_DENIED);

            const { userId, enrollmentId } = await db.transaction(
                (connection) => enroll(command, course, status, connection));
            logger.info(`Checkout concluído: curso ${course.id}, usuário ${userId}, matrícula ${enrollmentId}`);
            return { enrollmentId };
        },
    };
}

module.exports = { createCheckoutService };
