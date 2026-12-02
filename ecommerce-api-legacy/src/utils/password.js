const crypto = require('node:crypto');
const { promisify } = require('node:util');

const scrypt = promisify(crypto.scrypt);
const SALT_BYTES = 16;
const KEY_BYTES = 64;
const RANDOM_PASSWORD_BYTES = 32;

async function hashPassword(password) {
    const salt = crypto.randomBytes(SALT_BYTES).toString('hex');
    const key = await scrypt(password, salt, KEY_BYTES);
    return `${salt}:${key.toString('hex')}`;
}

// Para contas criadas sem senha: ninguém conhece o valor, portanto não há senha padrão.
const randomPassword = () => crypto.randomBytes(RANDOM_PASSWORD_BYTES).toString('hex');

module.exports = { hashPassword, randomPassword };
