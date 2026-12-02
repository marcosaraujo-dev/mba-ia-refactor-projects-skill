const { MESSAGES } = require('../config/constants');
const { withDatabaseMessage } = require('../utils/errors');

function createUserService({ models }) {
    return {
        // Matrículas e pagamentos são mantidos: a política de exclusão está pendente (AP-08).
        remove: (id) => withDatabaseMessage(MESSAGES.DATABASE_ERROR, () => models.users.deleteById(id)),
    };
}

module.exports = { createUserService };
