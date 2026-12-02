const DEFAULT_PORT = 3000;

function loadConfig(env = process.env) {
    const requiredInProduction = (name) => {
        if (!env[name] && env.NODE_ENV === 'production') {
            throw new Error(`Variável de ambiente ${name} é obrigatória em produção`);
        }
        return env[name] || '';
    };

    return {
        port: Number(env.PORT) || DEFAULT_PORT,
        databaseFile: ':memory:',
        // Vazio mantém as rotas administrativas desabilitadas (403).
        adminToken: env.ADMIN_TOKEN || '',
        // O gateway ainda é simulado; a integração real deve ler a chave daqui.
        paymentGatewayKey: requiredInProduction('PAYMENT_GATEWAY_KEY'),
    };
}

module.exports = { loadConfig };
