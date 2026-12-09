const { loadConfig } = require('./config');
const Database = require('./database/connection');
const { initDb } = require('./database/schema');
const createApp = require('./createApp');
const logger = require('./utils/logger');

// Schema e seed terminam antes do listen (banco em memória).
async function main() {
    const config = loadConfig();
    const db = new Database();
    await initDb(db, config);

    const app = createApp({ config, db, logger });
    app.listen(config.port, () => {
        logger.info(`Frankenstein LMS rodando na porta ${config.port}...`);
    });
}

main().catch((error) => {
    logger.error('Falha ao iniciar a aplicação', { message: error.message });
    process.exit(1);
});
