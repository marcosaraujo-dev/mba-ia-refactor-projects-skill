# Notas — Node.js / Express

## Auditoria
- Pirâmide de callbacks e contadores manuais de pendências: N+1, ordem não determinística e respostas que nunca saem.
- Callback que ignora `err` responde sucesso em falha: AP-12.
- `module.exports` de primitivos mutáveis (`let total = 0`) não propaga mudanças: sinal de código morto ou bug.
- `express.json()` sem tratamento de JSON inválido devolve HTML com stack em desenvolvimento.
- Express 4 não captura rejeição de handler `async`: use um wrapper ou o handler fica sem resposta.
- Confira `"deprecated"` no `package-lock.json`.

## Refatoração
- `src/config`, `src/models`, `src/services`, `src/controllers`, `src/routes`, `src/middlewares`, `src/app.js` (factory) e o start existente em `package.json`.
- `sqlite3`: crie um wrapper com Promises (`run`, `get`, `all`, `exec`); `run` precisa de `function` para ler `this.lastID`.
- Conexão única: serialize transações com uma fila de promises.
- Banco em memória: schema e seed concluídos **antes** do `listen`.
- Manter CommonJS ou ESM conforme o projeto; não migrar para TypeScript sem pedido.
- Preservar respostas em texto (`res.send`) onde o original usa texto.
- Variáveis de ambiente: `process.env`; Node 20.6+ aceita `--env-file`, sem dependência.

## Execução
- `npm install` e `npm start`; `node_modules/` no `.gitignore`.
- Chaves do contrato de entrada (mesmo abreviadas) não mudam; renomeie só variáveis internas.
