const crypto = require('crypto');
const { PASSWORD_HASH } = require('../utils/constants');

const { SALT_BYTES, KEY_BYTES, SCHEME } = PASSWORD_HASH;

function derive(password, salt) {
    return new Promise((resolve, reject) => {
        crypto.scrypt(password, salt, KEY_BYTES, (err, key) => (err ? reject(err) : resolve(key)));
    });
}

async function hashPassword(password) {
    const salt = crypto.randomBytes(SALT_BYTES);
    const key = await derive(password, salt);
    return `${SCHEME}$${salt.toString('hex')}$${key.toString('hex')}`;
}

async function verifyPassword(password, stored) {
    if (typeof password !== 'string' || typeof stored !== 'string') return false;
    const [scheme, saltHex, keyHex] = stored.split('$');
    if (scheme !== SCHEME || !saltHex || !keyHex) return false;

    const expected = Buffer.from(keyHex, 'hex');
    const actual = await derive(password, Buffer.from(saltHex, 'hex'));
    return expected.length === actual.length && crypto.timingSafeEqual(expected, actual);
}

// Hash de uma senha aleatória descartada: conta sem senha utilizável.
function unusablePasswordHash() {
    return hashPassword(crypto.randomBytes(SALT_BYTES).toString('hex'));
}

module.exports = { hashPassword, verifyPassword, unusablePasswordHash };
