const crypto = require('node:crypto');
const { ForbiddenError } = require('../utils/errors');

const digest = (value) => crypto.createHash('sha256').update(value).digest();

// Sem ADMIN_TOKEN configurado, as rotas administrativas ficam desabilitadas.
function requireAdmin({ adminToken }) {
    return (req, res, next) => {
        const sent = req.get('X-Admin-Token') || '';
        const allowed = adminToken !== '' && crypto.timingSafeEqual(digest(sent), digest(adminToken));
        next(allowed ? undefined : new ForbiddenError());
    };
}

module.exports = { requireAdmin };
