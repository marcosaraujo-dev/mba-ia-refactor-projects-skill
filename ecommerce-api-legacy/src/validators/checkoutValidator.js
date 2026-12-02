const { ValidationError } = require('../utils/errors');

const isText = (value) => typeof value === 'string';
const isTextOrNumber = (value) => isText(value) || typeof value === 'number';

// Traduz as chaves do contrato (abreviadas) para nomes internos e exige os campos obrigatórios.
function parseCheckoutRequest(body = {}) {
    const { usr: name, eml: email, pwd: password, c_id: courseId, card: cardNumber } = body;
    if (!name || !email || !courseId || !cardNumber) throw new ValidationError();
    return { name, email, password, courseId, cardNumber };
}

// Aplicada depois da busca do curso, para que um curso inexistente continue respondendo 404.
function assertCheckoutTypes({ name, email, cardNumber }) {
    if (!isTextOrNumber(name) || !isTextOrNumber(email) || !isText(cardNumber)) throw new ValidationError();
}

// A senha só é usada ao criar usuário e é opcional.
function assertNewPassword(password) {
    if (password && !isText(password)) throw new ValidationError();
}

// Objetos e listas não identificam curso algum.
const isCourseIdCandidate = (courseId) => typeof courseId !== 'object';

module.exports = { parseCheckoutRequest, assertCheckoutTypes, assertNewPassword, isCourseIdCandidate };
