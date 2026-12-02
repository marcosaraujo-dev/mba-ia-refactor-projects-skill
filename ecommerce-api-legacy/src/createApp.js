const express = require('express');
const { createUserModel } = require('./models/userModel');
const { createCourseModel } = require('./models/courseModel');
const { createEnrollmentModel } = require('./models/enrollmentModel');
const { createPaymentModel } = require('./models/paymentModel');
const { createAuditLogModel } = require('./models/auditLogModel');
const { createReportModel } = require('./models/reportModel');
const { createPaymentService } = require('./services/paymentService');
const { createCheckoutService } = require('./services/checkoutService');
const { createReportService } = require('./services/reportService');
const { createUserService } = require('./services/userService');
const { createCheckoutController } = require('./controllers/checkoutController');
const { createReportController } = require('./controllers/reportController');
const { createUserController } = require('./controllers/userController');
const { requireAdmin } = require('./middlewares/adminAuth');
const { createErrorHandler } = require('./middlewares/errorHandler');
const { createRoutes } = require('./routes');

function createApp({ config, db, logger }) {
    const models = {
        users: createUserModel(db),
        courses: createCourseModel(db),
        enrollments: createEnrollmentModel(db),
        payments: createPaymentModel(db),
        auditLogs: createAuditLogModel(db),
        reports: createReportModel(db),
    };

    const checkoutService = createCheckoutService({ db, models, paymentService: createPaymentService(), logger });
    const controllers = {
        checkout: createCheckoutController({ checkoutService }),
        report: createReportController({ reportService: createReportService({ models }) }),
        user: createUserController({ userService: createUserService({ models }) }),
    };

    const app = express();
    app.use(express.json());
    app.use(createRoutes({ controllers, adminOnly: requireAdmin(config) }));
    app.use(createErrorHandler({ logger }));
    return app;
}

module.exports = { createApp };
