const { loadConfig } = require('./config');
const { createDatabase } = require('./database/connection');
const { initializeDatabase } = require('./database/schema');
const { createApp } = require('./createApp');
const logger = require('./utils/logger');

async function start() {
    const config = loadConfig();
    const db = createDatabase(config.databaseFile);
    await initializeDatabase(db);

    createApp({ config, db, logger }).listen(config.port, () => {
        logger.info(`LMS API rodando na porta ${config.port}`);
    });
}

start().catch((error) => {
    logger.error('Falha ao iniciar a aplicação', error);
    process.exit(1);
});
