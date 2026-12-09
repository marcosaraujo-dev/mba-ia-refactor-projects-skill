const express = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

function createRoutes({ controllers, adminAuth }) {
    const router = express.Router();

    router.post('/checkout', asyncHandler(controllers.checkout.checkout));
    router.get('/admin/financial-report', adminAuth, asyncHandler(controllers.report.financialReport));
    router.delete('/users/:id', adminAuth, asyncHandler(controllers.user.remove));

    return router;
}

module.exports = createRoutes;
