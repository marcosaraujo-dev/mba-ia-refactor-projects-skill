const crypto = require('crypto');
const { forbidden } = require('../utils/errors');

const ADMIN_TOKEN_HEADER = 'x-admin-token';

const digest = (value) => crypto.createHash('sha256').update(String(value)).digest();

// Exige X-Admin-Token == ADMIN_TOKEN (tempo constante). Sem configuração: sempre 403.
function createAdminAuth(config) {
    return (req, res, next) => {
        const provided = req.get(ADMIN_TOKEN_HEADER);
        const allowed = Boolean(config.adminToken) && Boolean(provided)
            && crypto.timingSafeEqual(digest(provided), digest(config.adminToken));

        return allowed ? next() : next(forbidden());
    };
}

module.exports = createAdminAuth;
