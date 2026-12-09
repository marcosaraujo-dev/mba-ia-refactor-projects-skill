# ARCHITECTURE AUDIT REPORT

Project: ecommerce-api-legacy
Stack:   JavaScript (Node, CommonJS) + Express 4.22.1
Files:   3 analyzed | ~180 lines of code
Date:    2026-12-09

## Project Analysis

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (CommonJS), Node v22.14.0 instalado (sem engines declarado)
Framework:     Express 4.22.1 (lockfile; manifesto ^4.18.2)
Dependencies:  express 4.22.1, sqlite3 5.1.7
Domain:        LMS / e-commerce de cursos: checkout de curso, matrículas, pagamentos, relatório financeiro (users, courses, enrollments, payments, audit_logs)
Architecture:  God Class: AppManager registra rotas, cria schema/seed, executa SQL, decide regras e "integra" com gateway
Source files:  3 files analyzed (~180 lines)
DB tables:     users, courses, enrollments, payments, audit_logs (SQLite em memória, recriado a cada boot)
Routes:        3 endpoints
================================
```

## Summary

CRITICAL: 5 | HIGH: 4 | MEDIUM: 4 | LOW: 3

## Findings

### [CRITICAL] Segredos hardcoded no código (AP-02)
File: src/utils.js:2-7
Description: o objeto `config` guarda literais para `dbUser`, `dbPass`, `paymentGatewayKey` (prefixo `pk_live_`) e `smtpUser`, versionados no repositório; `paymentGatewayKey` ainda é lido em src/AppManager.js:45.
Impact: qualquer pessoa com acesso ao código obtém credenciais de produção e a chave do gateway de pagamento.
Recommendation: mover para `src/config` lendo `process.env` (`.env.example` sem segredos reais), sem valores padrão sensíveis. Rotacionar as credenciais já expostas é ação externa ao código.

### [CRITICAL] God Class AppManager (AP-03)
File: src/AppManager.js:4-139
Description: a classe cria o banco (linha 7), define schema e seed (10-23), registra as 3 rotas (25-137), executa SQL, aplica regras de checkout/pagamento e monta o relatório.
Impact: impossível testar ou evoluir uma responsabilidade isoladamente; toda mudança toca o mesmo arquivo.
Recommendation: separar em config, database, models, services, controllers, routes e middlewares.

### [CRITICAL] Endpoints administrativos/destrutivos sem autenticação (AP-04)
File: src/AppManager.js:80; src/AppManager.js:131-137
Description: `GET /api/admin/financial-report` expõe nomes e valores pagos de todos os alunos e `DELETE /api/users/:id` apaga qualquer usuário, ambos sem nenhuma verificação de identidade.
Impact: vazamento de dados financeiros e exclusão de contas por qualquer cliente anônimo.
Recommendation: exigir `X-Admin-Token` validado contra `ADMIN_TOKEN` (comparação em tempo constante; 403 se ausente/errado) via middleware.

### [CRITICAL] Senha com "hash" caseiro, senha padrão e seed em texto puro (AP-05)
File: src/utils.js:17-23; src/AppManager.js:68; src/AppManager.js:18
Description: `badCrypto` concatena prefixos de base64 em 10000 iterações e corta em 10 caracteres (sem salt, determinístico, colisões triviais); o cadastro usa `p || "123456"` como senha padrão; o seed grava a senha do usuário inicial em texto puro.
Impact: senhas recuperáveis/forjáveis; contas criadas com senha previsível.
Recommendation: `crypto.scrypt` com salt aleatório e comparação com `timingSafeEqual`; sem senha padrão; seed com senha vinda de variável de ambiente e armazenada com hash.

### [CRITICAL] Cartão de crédito e chave do gateway escritos em log (AP-05)
File: src/AppManager.js:45
Description: `console.log` imprime o número completo do cartão (`cc`) e `config.paymentGatewayKey` a cada checkout.
Impact: dado de cartão e segredo de produção em logs (violação de PCI/LGPD).
Recommendation: remover o log desses dados; logar apenas evento e identificadores não sensíveis (últimos 4 dígitos no máximo).

### [HIGH] Regra de negócio dentro dos handlers de rota (AP-06)
File: src/AppManager.js:28-78; src/AppManager.js:80-129
Description: o handler de checkout (50 linhas) valida, consulta curso/usuário, cria usuário, decide pagamento (`cc.startsWith("4")`, linha 46), grava matrícula, pagamento e auditoria e responde; o relatório calcula receita dentro da rota.
Impact: regra não reutilizável nem testável sem HTTP.
Recommendation: extrair `CheckoutService`, `PaymentGateway`, `ReportService`, models de acesso a dados e controllers finos.

### [HIGH] Estado global mutável e dependências criadas internamente (AP-07)
File: src/utils.js:9-10; src/utils.js:12-15; src/AppManager.js:7; src/app.js:8
Description: `globalCache` é objeto de módulo mutado em requisição (`logAndCache`, usado na linha 59 de AppManager.js) e nunca lido; `totalRevenue` é primitivo exportado que não propaga mudanças; o banco é instanciado dentro do construtor e o `AppManager` dentro de `app.js`.
Impact: crescimento ilimitado de memória, acoplamento e impossibilidade de injetar dublês em teste.
Recommendation: remover o cache global morto; injetar a conexão/serviços via factory (`createApp`), sem estado de módulo mutável.

### [HIGH] Escritas dependentes sem transação e sem integridade referencial (AP-08)
File: src/AppManager.js:12-16; src/AppManager.js:50-57; src/AppManager.js:66-72; src/AppManager.js:131-137
Description: matrícula, pagamento e auditoria são três inserts independentes; o usuário novo é inserido (69-71) antes de o pagamento ser avaliado (46-48), então cartão recusado ou falha no meio deixa dados parciais; o schema não tem chaves estrangeiras e o DELETE de usuário deixa matrículas e pagamentos órfãos (mensagem da linha 135 admite isso).
Impact: dados inconsistentes e órfãos; usuário criado mesmo com pagamento recusado.
Recommendation: transação única (BEGIN/COMMIT/ROLLBACK, serializada) para checkout; chaves estrangeiras (`PRAGMA foreign_keys=ON`); exclusão de usuário remove matrículas, pagamentos na mesma transação.

### [HIGH] Conta existente identificada só por e-mail e ações sem autorização (AP-09)
File: src/AppManager.js:40; src/AppManager.js:73-75; src/AppManager.js:131-133
Description: o checkout reaproveita o usuário que tiver o e-mail informado sem verificar a senha (`pwd` só é usado ao criar); `DELETE /api/users/:id` aceita qualquer id sem checar dono ou privilégio.
Impact: qualquer pessoa matricula/cobra em nome de outra conta apenas sabendo o e-mail; qualquer id pode ser apagado.
Recommendation: conta existente exige e verifica a senha (401 se ausente/errada); conta nova exige senha; exclusão protegida por `X-Admin-Token`. O projeto não possui login, portanto não se cria sistema de sessão novo.

### [MEDIUM] Query N+1 no relatório financeiro (AP-10)
File: src/AppManager.js:89-127
Description: para cada curso, uma query de matrículas; para cada matrícula, uma de usuário e outra de pagamento; a conclusão depende de contadores manuais (`coursesPending`, `enrPending`), a ordem do resultado é não determinística e `err` é ignorado nas linhas 92, 104 e 106 (falha trava a resposta ou lança TypeError).
Impact: 1 + C + 2E queries; resposta que pode nunca sair.
Recommendation: uma consulta com JOIN (courses, enrollments, users, payments) agregada em memória, ordenada por id.

### [MEDIUM] Validação ausente ou incompleta (AP-11)
File: src/AppManager.js:29-35; src/AppManager.js:132
Description: só há checagem de presença; `usr`, `eml`, `card`, `c_id` não têm checagem de tipo (`cc.startsWith` lança com não-string → 500), e-mail sem formato, `req.params.id` sem validação.
Impact: entradas inválidas causam 500 ou dados corrompidos.
Recommendation: módulo de validação central que rejeita tipos inválidos com 400 mantendo a mensagem "Bad Request".

### [MEDIUM] Tratamento de erro disperso, ignorado e genérico (AP-12)
File: src/AppManager.js:41; src/AppManager.js:57-61; src/AppManager.js:84; src/AppManager.js:133-135; src/app.js:6
Description: `if (err)` repetido por handler; o erro do insert de auditoria (57) é ignorado e responde sucesso; o DELETE responde sucesso mesmo com `err`; não há handler central nem tratamento de JSON inválido de `express.json()`.
Impact: falhas mascaradas como sucesso e respostas inconsistentes.
Recommendation: classes de erro + middleware central de erro e de 404; handlers assíncronos com wrapper.

### [MEDIUM] Dependências transitivas deprecated via sqlite3 (AP-13)
File: package-lock.json:37; package-lock.json:164; package-lock.json:767; package-lock.json:831; package-lock.json:1078; package-lock.json:1482; package-lock.json:1573; package-lock.json:1722; package-lock.json:2117
Description: o lockfile marca como deprecated `@npmcli/move-file`, `are-we-there-yet`, `gauge`, `glob`, `inflight`, `npmlog`, `prebuild-install`, `rimraf` e `tar`; todas entram pela dependência direta `sqlite3` 5.1.7 (cadeia de build nativo, node-gyp/prebuild-install).
Impact: avisos na instalação e pacotes com vulnerabilidades públicas, embora só no tempo de build.
Recommendation: acompanhar nova versão do `sqlite3`; sem alternativa compatível garantida nesta fase, fica como recomendação (parcial).

### [LOW] Magic numbers e strings (AP-14)
File: src/utils.js:19-22; src/AppManager.js:46; src/AppManager.js:68; src/utils.js:6
Description: `10000`, `10`, `2` no hash; `"4"` como prefixo de aprovação; `'PAID'`/`'DENIED'` repetidos; senha `"123456"`; porta `3000`.
Impact: regras implícitas e difíceis de alterar.
Recommendation: constantes nomeadas (`PAYMENT_STATUS`, parâmetros de scrypt, `PORT` via env).

### [LOW] Nomes ruins e código morto (AP-15)
File: src/AppManager.js:29-33; src/AppManager.js:2; src/AppManager.js:26; src/utils.js:2; src/utils.js:5; src/utils.js:10; src/utils.js:25
Description: variáveis `u`, `e`, `p`, `cid`, `cc`; `totalRevenue` importado e nunca usado; `self`; `dbUser`, `dbPass`, `smtpUser` não usados; `globalCache`/`totalRevenue` exportados sem consumo.
Impact: leitura difícil e ruído.
Recommendation: nomes descritivos internos (chaves do corpo `usr`, `eml`, `pwd`, `c_id`, `card` não mudam) e remoção do código morto.

### [LOW] console.log no lugar de logging (AP-16)
File: src/AppManager.js:45; src/utils.js:13; src/app.js:13
Description: `console.log` usado como log de aplicação.
Impact: sem níveis, sem controle e (linha 45) vazando dados sensíveis.
Recommendation: logger mínimo central (níveis, saída configurável).

## Deprecated APIs

Nenhuma API deprecated no código da aplicação (verificado: `new Buffer`, `url.parse`, `req.param`, `app.del`, `res.send(status)`, `body-parser` ausentes; `Buffer.from` e `express.json()` são os atuais). Dependências transitivas deprecated: ver AP-13 acima (são pacotes marcados no lockfile, deprecated oficialmente, trazidos por `sqlite3`).

## Phase 3 Plan

```
.
├── package.json            (start inalterado: node src/app.js)
├── .env.example
├── .gitignore
├── README.md               (instruções atualizadas)
└── src
    ├── app.js              (entry: boot assíncrono, schema/seed antes do listen)
    ├── createApp.js        (factory Express)
    ├── config/index.js     (process.env)
    ├── database/
    │   ├── connection.js   (wrapper Promise do sqlite3 + fila de transações)
    │   └── schema.js       (schema + seed)
    ├── models/             (userModel, courseModel, enrollmentModel, paymentModel, auditLogModel)
    ├── services/           (checkoutService, reportService, userService, paymentGateway, passwordService)
    ├── controllers/        (checkoutController, reportController, userController)
    ├── routes/index.js
    ├── middlewares/        (adminAuth, errorHandler, asyncHandler)
    └── utils/              (logger, validators, errors, constants)
```

Principais movimentos: `AppManager` dividido por responsabilidade; `utils.js` removido (cache global e `badCrypto` eliminados); relatório em uma consulta com JOIN; checkout transacional; segredos em variáveis de ambiente.

## Contract Changes

- `GET /api/admin/financial-report`: antes aberto; depois exige header `X-Admin-Token` igual a `ADMIN_TOKEN`; variável/header ausente ou token errado → 403 `Acesso negado` (AP-04). Sucesso inalterado (mesmo JSON).
- `DELETE /api/users/:id`: antes aberto; depois exige `X-Admin-Token` (403 `Acesso negado` se ausente/errado) (AP-04, AP-09).
- `DELETE /api/users/:id`: antes deixava matrículas e pagamentos órfãos; depois remove-os na mesma transação, mantendo status 200; a mensagem passa a ser `Usuário deletado.` porque o texto antigo descrevia o defeito (AP-08).
- `DELETE /api/users/:id`: id inválido (não numérico) passa a retornar 400 `Bad Request` (AP-11).
- `POST /api/checkout`: conta existente (mesmo e-mail) sem `pwd` ou com senha errada → 401 `Acesso negado`; antes aceitava sem senha (AP-09).
- `POST /api/checkout`: conta nova sem `pwd` → 400 `Bad Request` (antes usava a senha padrão "123456"); senha armazenada com scrypt + salt, nunca em resposta ou log (AP-05, AP-09).
- `POST /api/checkout`: pagamento recusado agora desfaz tudo (transação); o usuário novo não é mais criado quando o cartão é recusado (AP-08).
- `POST /api/checkout`: campos com tipo inválido (ex.: `card` não string, `c_id` não inteiro positivo) → 400 `Bad Request` em vez de 500 (AP-11).
- Corpo JSON malformado em qualquer rota → 400 em JSON `{"error":"JSON inválido"}` em vez de página HTML com stack (AP-12).
- Respostas 500 passam a retornar texto genérico sem detalhes internos (AP-12). Mensagens 500 existentes (`Erro DB`, `Erro Matrícula` etc.) viram `Erro interno`.
- Seed: o usuário inicial deixa de ter senha em texto puro/`123`; a senha vem de `SEED_USER_PASSWORD` (se ausente, conta sem senha utilizável) (AP-05).
- Rotas públicas sem token: apenas `POST /api/checkout` (que cria a conta ou autentica pela senha); o projeto não tem login, então não se cria um sistema de sessão (itens 7 a 9 da política).
- Pendência externa (não é mudança de código): rotacionar `dbPass` e `paymentGatewayKey` já versionados (AP-02).

---
Total: 16 findings
