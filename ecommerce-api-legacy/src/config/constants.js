const PAYMENT_STATUS = Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' });

// Regra do gateway simulado: apenas cartões com este prefixo são aprovados.
const APPROVED_CARD_PREFIX = '4';

const UNKNOWN_STUDENT = 'Unknown';

const MESSAGES = Object.freeze({
    BAD_REQUEST: 'Bad Request',
    FORBIDDEN: 'Acesso negado',
    COURSE_NOT_FOUND: 'Curso não encontrado',
    PAYMENT_DENIED: 'Pagamento recusado',
    CHECKOUT_SUCCESS: 'Sucesso',
    USER_DELETED: 'Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco.',
    DATABASE_ERROR: 'Erro DB',
    USER_CREATION_ERROR: 'Erro ao criar usuário',
    ENROLLMENT_ERROR: 'Erro Matrícula',
    PAYMENT_ERROR: 'Erro Pagamento',
    INTERNAL_ERROR: 'Erro interno',
});

module.exports = { PAYMENT_STATUS, APPROVED_CARD_PREFIX, UNKNOWN_STUDENT, MESSAGES };
