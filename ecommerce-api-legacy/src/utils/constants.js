const PAYMENT_STATUS = Object.freeze({
    PAID: 'PAID',
    DENIED: 'DENIED'
});

// Cartões iniciados por este prefixo são aprovados pelo gateway simulado.
const APPROVED_CARD_PREFIX = '4';

const PASSWORD_HASH = Object.freeze({
    SALT_BYTES: 16,
    KEY_BYTES: 64,
    SCHEME: 'scrypt'
});

const MESSAGES = Object.freeze({
    BAD_REQUEST: 'Bad Request',
    COURSE_NOT_FOUND: 'Curso não encontrado',
    PAYMENT_DENIED: 'Pagamento recusado',
    ACCESS_DENIED: 'Acesso negado',
    USER_DELETED: 'Usuário deletado.',
    INTERNAL_ERROR: 'Erro interno',
    INVALID_JSON: 'JSON inválido'
});

module.exports = { PAYMENT_STATUS, APPROVED_CARD_PREFIX, PASSWORD_HASH, MESSAGES };
