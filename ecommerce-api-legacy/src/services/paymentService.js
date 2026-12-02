const { PAYMENT_STATUS, APPROVED_CARD_PREFIX } = require('../config/constants');

// Gateway simulado.
function createPaymentService() {
    return {
        authorize: (cardNumber) => (cardNumber.startsWith(APPROVED_CARD_PREFIX)
            ? PAYMENT_STATUS.PAID
            : PAYMENT_STATUS.DENIED),
    };
}

module.exports = { createPaymentService };
