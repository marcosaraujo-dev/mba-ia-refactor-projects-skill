const express = require('express');

const UserModel = require('./models/userModel');
const CourseModel = require('./models/courseModel');
const EnrollmentModel = require('./models/enrollmentModel');
const PaymentModel = require('./models/paymentModel');
const AuditLogModel = require('./models/auditLogModel');
const ReportModel = require('./models/reportModel');

const PaymentGateway = require('./services/paymentGateway');
const CheckoutService = require('./services/checkoutService');
const ReportService = require('./services/reportService');
const UserService = require('./services/userService');

const createCheckoutController = require('./controllers/checkoutController');
const createReportController = require('./controllers/reportController');
const createUserController = require('./controllers/userController');

const createRoutes = require('./routes');
const createAdminAuth = require('./middlewares/adminAuth');
const createErrorHandler = require('./middlewares/errorHandler');

// Composition root: monta dependências e registra rotas e middlewares.
function createApp({ config, db, logger }) {
    const userModel = new UserModel(db);
    const courseModel = new CourseModel(db);
    const enrollmentModel = new EnrollmentModel(db);
    const paymentModel = new PaymentModel(db);
    const auditLogModel = new AuditLogModel(db);
    const reportModel = new ReportModel(db);
    const paymentGateway = new PaymentGateway({ apiKey: config.paymentGatewayKey });

    const checkoutService = new CheckoutService({
        db, userModel, courseModel, enrollmentModel, paymentModel, auditLogModel, paymentGateway, logger
    });
    const reportService = new ReportService({ reportModel });
    const userService = new UserService({ db, userModel, enrollmentModel, paymentModel, logger });

    const controllers = {
        checkout: createCheckoutController({ checkoutService }),
        report: createReportController({ reportService }),
        user: createUserController({ userService })
    };

    const app = express();
    app.use(express.json());
    app.use('/api', createRoutes({ controllers, adminAuth: createAdminAuth(config) }));
    app.use(createErrorHandler(logger));
    return app;
}

module.exports = createApp;
