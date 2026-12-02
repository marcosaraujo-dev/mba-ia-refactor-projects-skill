// Logger mínimo com nível e data. Nunca registre senha, token, chave ou número de cartão.
const write = (stream, level, message) => stream.write(`${new Date().toISOString()} ${level} ${message}\n`);

module.exports = {
    info: (message) => write(process.stdout, 'INFO', message),
    error: (message, error) => {
        const detail = error ? `\n${error.stack || error}` : '';
        const cause = error && error.cause ? `\nCausa: ${error.cause.stack || error.cause}` : '';
        write(process.stderr, 'ERROR', `${message}${detail}${cause}`);
    },
};
