# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express, refatorada para MVC em camadas.

## Como rodar

```bash
npm install
cp .env.example .env   # ajuste os valores (o .env não é versionado)
npm start
```

A aplicação sobe em `http://localhost:3000` (ou `PORT`). O banco SQLite é em memória e o schema e o seed são
criados no boot, antes de aceitar requisições.

## Variáveis de ambiente

| Variável | Descrição |
|---|---|
| `PORT` | Porta HTTP (padrão 3000) |
| `NODE_ENV` | `production` exige `PAYMENT_GATEWAY_KEY` |
| `ADMIN_TOKEN` | Token do header `X-Admin-Token` para rotas administrativas. Sem ele, essas rotas respondem 403 |
| `PAYMENT_GATEWAY_KEY` | Chave do gateway de pagamento |
| `SEED_USER_PASSWORD` | Senha do usuário seed `leonan@fullcycle.com.br` (sem ela, a conta não tem senha utilizável) |

## Rotas

| Método | Caminho | Acesso |
|---|---|---|
| POST | `/api/checkout` | Público. Corpo: `usr`, `eml`, `pwd`, `c_id`, `card`. Conta existente exige a senha correta; conta nova exige `pwd` |
| GET | `/api/admin/financial-report` | Header `X-Admin-Token` |
| DELETE | `/api/users/:id` | Header `X-Admin-Token`; remove matrículas e pagamentos do usuário |

## Estrutura

```
src/
├── app.js            entry point (boot assíncrono)
├── createApp.js      composition root (injeção de dependências)
├── config/           leitura de variáveis de ambiente
├── database/         conexão SQLite (Promises + transações) e schema/seed
├── models/           acesso a dados
├── services/         regras de negócio (checkout, relatório, usuários, senha, gateway)
├── controllers/      validação de entrada e resposta
├── routes/           mapeamento de rotas
├── middlewares/      autenticação admin, erro central, async handler
└── utils/            constantes, erros, validadores, logger
```

Exemplos de requisições estão em `api.http`.
