// Logger mínimo com níveis. Nunca passe senha, token ou dados de cartão.
function write(level, message, meta) {
    const line = `${new Date().toISOString()} [${level}] ${message}`;
    const out = level === 'ERROR' ? console.error : console.log;
    if (meta === undefined) out(line);
    else out(line, meta);
}

const logger = {
    info: (message, meta) => write('INFO', message, meta),
    warn: (message, meta) => write('WARN', message, meta),
    error: (message, meta) => write('ERROR', message, meta)
};

module.exports = logger;
