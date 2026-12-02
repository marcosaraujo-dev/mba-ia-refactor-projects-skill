const express = require('express');
const { asyncHandler } = require('../middlewares/asyncHandler');

function createRoutes({ controllers, adminOnly }) {
    const router = express.Router();

    router.post('/api/checkout', asyncHandler(controllers.checkout.create));
    router.get('/api/admin/financial-report', adminOnly, asyncHandler(controllers.report.financial));
    router.delete('/api/users/:id', adminOnly, asyncHandler(controllers.user.remove));

    return router;
}

module.exports = { createRoutes };
