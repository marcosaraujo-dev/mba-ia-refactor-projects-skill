const { badRequest } = require('./errors');

const isNonEmptyString = (value) => typeof value === 'string' && value.length > 0;

function parsePositiveInt(value) {
    if (typeof value === 'number' && Number.isInteger(value) && value > 0) return value;
    if (typeof value === 'string' && /^[1-9]\d*$/.test(value)) return Number(value);
    return null;
}

// Mesma ordem do original: ausência de campos primeiro, depois tipos.
function validateCheckoutBody(body) {
    const { usr, eml, pwd, c_id: courseId, card } = body || {};

    if (!usr || !eml || !courseId || !card) throw badRequest();

    const validTypes = isNonEmptyString(usr) && isNonEmptyString(eml) && isNonEmptyString(card)
        && (pwd === undefined || pwd === null || typeof pwd === 'string');
    const parsedCourseId = parsePositiveInt(courseId);
    if (!validTypes || parsedCourseId === null) throw badRequest();

    return { name: usr, email: eml, password: pwd || null, courseId: parsedCourseId, card };
}

function validateUserId(rawId) {
    const id = parsePositiveInt(rawId);
    if (id === null) throw badRequest();
    return id;
}

module.exports = { validateCheckoutBody, validateUserId };
