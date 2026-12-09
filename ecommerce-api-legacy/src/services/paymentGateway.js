const { PAYMENT_STATUS, APPROVED_CARD_PREFIX } = require('../utils/constants');

// Gateway simulado: aprova cartões com o prefixo configurado.
// A chave nunca é logada e o número do cartão não é retido.
class PaymentGateway {
    constructor({ apiKey } = {}) {
        this.apiKey = apiKey;
    }

    async authorize(card) {
        return card.startsWith(APPROVED_CARD_PREFIX) ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
    }
}

module.exports = PaymentGateway;
