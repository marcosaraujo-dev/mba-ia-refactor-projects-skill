# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

Requer Node.js 20.17 ou superior.

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

## Configuração

Variáveis de ambiente (modelo em `.env.example`):

| Variável | Uso |
|---|---|
| `PORT` | Porta HTTP (padrão 3000) |
| `ADMIN_TOKEN` | Libera as rotas administrativas, enviado no header `X-Admin-Token`. Sem ela, respondem 403 |
| `PAYMENT_GATEWAY_KEY` | Chave do gateway (ainda simulado). Obrigatória com `NODE_ENV=production` |

Para carregar um arquivo `.env`:

```bash
cp .env.example .env
node --env-file=.env src/app.js
```

## Rotas

| Método | Caminho | Acesso |
|---|---|---|
| POST | `/api/checkout` | público |
| GET | `/api/admin/financial-report` | administrativo |
| DELETE | `/api/users/:id` | administrativo |

Exemplos de requisições estão em `api.http`.

## Estrutura

```
src/
  app.js          entry point
  createApp.js    composition root
  config/         ambiente e constantes
  database/       conexão, transações, schema e seed
  models/         acesso a dados
  services/       regras de negócio
  controllers/    tradução HTTP
  routes/         mapeamento de rotas
  middlewares/    autenticação administrativa e erros
  validators/     validação de entrada
  utils/          erros, logger e hash de senha
```
