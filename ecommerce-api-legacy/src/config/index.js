const fs = require('fs');
const path = require('path');

const DEFAULT_PORT = 3000;

function loadEnvFile() {
    const envPath = path.resolve(process.cwd(), '.env');
    if (fs.existsSync(envPath) && typeof process.loadEnvFile === 'function') {
        process.loadEnvFile(envPath);
    }
}

function requireInProduction(name, nodeEnv) {
    const value = process.env[name];
    if (!value && nodeEnv === 'production') {
        throw new Error(`Variável de ambiente obrigatória ausente: ${name}`);
    }
    return value || null;
}

function loadConfig() {
    loadEnvFile();
    const nodeEnv = process.env.NODE_ENV || 'development';

    return {
        nodeEnv,
        port: Number(process.env.PORT) || DEFAULT_PORT,
        // Sem ADMIN_TOKEN os endpoints administrativos ficam desabilitados (403).
        adminToken: process.env.ADMIN_TOKEN || null,
        paymentGatewayKey: requireInProduction('PAYMENT_GATEWAY_KEY', nodeEnv),
        // Sem senha de seed, a conta inicial é criada sem senha utilizável.
        seedUserPassword: process.env.SEED_USER_PASSWORD || null
    };
}

module.exports = { loadConfig };
