# ARCHITECTURE AUDIT REPORT

Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4.22.1
Files:   3 analyzed | ~180 lines of code
Date:    2026-12-02

## Project Analysis

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (CommonJS), Node.js sem versão fixada no projeto (instalado: v22.14.0)
Framework:     Express 4.22.1 (lockfile)
Dependencies:  express 4.22.1, sqlite3 5.1.7
Domain:        API de LMS com checkout de cursos (usuários, cursos, matrículas, pagamentos, logs de auditoria)
Architecture:  Monólito sem camadas, com God Class: AppManager cria o banco, faz seed, registra rotas, executa SQL e decide pagamento
Source files:  3 files analyzed (~180 lines)
DB tables:     users, courses, enrollments, payments, audit_logs (SQLite em memória)
Routes:        3 endpoints
================================
```

Rotas: `POST /api/checkout` (src/AppManager.js:28), `GET /api/admin/financial-report` (src/AppManager.js:80), `DELETE /api/users/:id` (src/AppManager.js:131).

## Summary

CRITICAL: 4 | HIGH: 6 | MEDIUM: 3 | LOW: 3

## Findings

### [CRITICAL] Segredos hardcoded no código (AP-02)
File: src/utils.js:1-7
Description: O objeto `config` traz literais em `dbUser`, `dbPass`, `paymentGatewayKey` (prefixo de chave de produção) e `smtpUser`.
Impact: Quem lê o repositório ou o histórico do git obtém credenciais; trocar a chave exige alterar código.
Recommendation: Ler de variáveis de ambiente em `src/config`, criar `.env.example` sem valores reais e remover as chaves sem uso. Rotacionar as credenciais expostas (continuam no histórico do git).

### [CRITICAL] God Class concentra todas as responsabilidades (AP-03)
File: src/AppManager.js:4-139
Description: `AppManager` abre a conexão, cria schema e seed, registra as três rotas, executa SQL, decide o status do pagamento e monta o relatório.
Impact: Nada pode ser testado ou alterado isoladamente; toda mudança passa pela mesma classe.
Recommendation: Separar em config, database, models, services, controllers, routes e middlewares.

### [CRITICAL] Relatório financeiro e exclusão de usuário sem autenticação (AP-04)
File: src/AppManager.js:80, 131-137
Description: `GET /api/admin/financial-report` e `DELETE /api/users/:id` não verificam identidade.
Impact: Qualquer cliente lê receita e nomes de alunos e apaga qualquer usuário.
Recommendation: Middleware de token administrativo (`ADMIN_TOKEN` no header `X-Admin-Token`), desabilitado por padrão.

### [CRITICAL] Senhas mal protegidas e cartão e chave de pagamento em log (AP-05)
File: src/utils.js:17-23; src/AppManager.js:18, 45, 68
Description: `badCrypto` repete 2 caracteres do base64 da senha e trunca em 10, sem salt; o seed grava senha em texto puro; usuário novo sem `pwd` recebe senha padrão; a linha 45 registra o número completo do cartão e a chave do gateway.
Impact: Senhas diferentes colidem e são recuperáveis em parte; contas ficam com senha conhecida; logs passam a conter dados de cartão e segredo.
Recommendation: `crypto.scrypt` com salt aleatório (também no seed), senha aleatória inutilizável quando `pwd` não vier, e remover cartão e chave dos logs.

### [HIGH] Regra de checkout e de relatório dentro dos handlers (AP-06)
File: src/AppManager.js:28-78, 80-129
Description: Os handlers misturam leitura do corpo, validação, decisão de pagamento (`cc.startsWith("4")`), criação de usuário, matrícula, pagamento, auditoria, cálculo de receita e resposta, em callbacks aninhados.
Impact: A regra só é exercitável via HTTP e com banco; o fluxo é difícil de revisar e de estender.
Recommendation: Extrair `checkoutService`, `paymentService` e `reportService`; controllers só traduzem HTTP.

### [HIGH] Estado global mutável e conexão criada sem injeção (AP-07)
File: src/utils.js:9-15, 25; src/AppManager.js:7, 59
Description: `globalCache` é mutado a cada checkout e nunca lido; a conexão SQLite é criada dentro do construtor de `AppManager`.
Impact: Memória cresce sem limite por usuário; não há como substituir o banco em teste.
Recommendation: Remover o cache sem leitor, criar o banco na factory da aplicação e injetá-lo em models e services.

### [HIGH] Checkout grava em várias tabelas sem transação (AP-08)
File: src/AppManager.js:40-75
Description: Usuário, matrícula, pagamento e auditoria são inseridos em sequência independente; o usuário é criado antes de o pagamento ser avaliado; o erro do insert de auditoria é ignorado; a busca por e-mail seguida de insert não tem proteção de unicidade.
Impact: Falha no meio deixa matrícula sem pagamento; pagamento recusado deixa usuário criado; requisições simultâneas duplicam usuários.
Recommendation: Avaliar o pagamento antes de escrever, executar as escritas em uma transação com rollback, serializar transações na conexão única e criar índice único em `users.email`.

### [HIGH] Exclusão de usuário deixa órfãos e banco sem chaves estrangeiras (AP-08)
File: src/AppManager.js:12-16, 131-137
Description: O `DELETE` apaga só a linha de `users`; o próprio texto da resposta admite que matrículas e pagamentos ficam no banco. Nenhuma tabela declara chave estrangeira.
Impact: O relatório passa a listar alunos `Unknown` e a integridade depende só da aplicação.
Recommendation: Definir a política de exclusão (cascata, anonimização ou bloqueio). Como cada opção muda a receita do relatório ou a resposta, a Fase 3 não decide: o finding fica pendente.

### [HIGH] Checkout usa conta existente sem verificar a senha (AP-09)
File: src/AppManager.js:40, 66-75
Description: Se o e-mail já existe, a matrícula é feita nesse usuário e `pwd` é ignorado.
Impact: Quem conhece o e-mail de outra pessoa cria matrículas e pagamentos na conta dela.
Recommendation: Exigir autenticação do usuário existente. Isso quebra os clientes atuais: registrar como pendência.

### [HIGH] Entrada de tipo inesperado ou erro de consulta derruba o processo (AP-11)
File: src/AppManager.js:29-35, 46, 68, 92-93, 104-106; src/utils.js:20
Description: Só a presença dos campos é checada. `card` numérico faz `cc.startsWith` lançar dentro de callback do SQLite; `pwd` booleano ou numérico faz `Buffer.from` lançar. No relatório, `enrollments.length` é lido sem checar `err`. Severidade elevada de MEDIUM para HIGH porque uma única requisição anônima encerra o serviço.
Impact: Negação de serviço trivial e, como o banco é em memória, perda de todos os dados.
Recommendation: Validar tipos antes de usar, responder 400 e propagar erros ao handler central.

### [MEDIUM] Queries N+1 no relatório financeiro (AP-10)
File: src/AppManager.js:83-127
Description: Uma consulta de matrículas por curso e, para cada matrícula, uma de usuário e uma de pagamento, controladas por contadores manuais.
Impact: O número de consultas cresce com cursos e matrículas; a ordem dos cursos na resposta depende de qual callback termina primeiro.
Recommendation: Uma consulta com `LEFT JOIN`, agrupada em memória, ordenada por curso e matrícula.

### [MEDIUM] Tratamento de erro disperso, ignorado e sem handler central (AP-12)
File: src/AppManager.js:38, 41, 51, 55, 57, 70, 84, 92, 104, 106, 133-135; src/app.js:5-10
Description: Cada callback trata (ou ignora) o erro por conta própria: falha na busca do curso vira 404, o `DELETE` responde sucesso mesmo com erro, e JSON malformado cai no handler padrão do Express, que devolve HTML com stack fora de produção.
Impact: Falhas aparecem como sucesso ou como "não encontrado"; detalhes internos vazam.
Recommendation: Handlers assíncronos com wrapper, erros tipados e middleware de erro único.

### [MEDIUM] Dependências transitivas deprecated (AP-13)
File: package-lock.json:33, 160, 763, 827, 1074, 1478, 1569, 1718, 2113; package.json:11
Description: Nove pacotes têm o campo `deprecated` no lockfile, todos trazidos por `sqlite3` 5.1.7 (diretamente ou pelo `node-gyp` 8 opcional).
Impact: Avisos na instalação e pacotes sem correções, incluindo `tar` 6 e `glob` 7, cujos avisos citam vulnerabilidades conhecidas.
Recommendation: Atualizar para `sqlite3` 6.x (exige Node 20.17 ou superior), conferir o lockfile resultante e validar o boot.

### [LOW] Magic numbers e strings na regra (AP-14)
File: src/AppManager.js:46, 48, 68, 108; src/utils.js:19, 22
Description: Prefixo de cartão aprovado, status `PAID`/`DENIED`, senha padrão e os limites 10000 e 10 estão soltos no código.
Impact: A regra fica implícita e os valores repetidos podem divergir.
Recommendation: Constantes nomeadas para status e regra de pagamento.

### [LOW] Nomes obscuros e código morto (AP-15)
File: src/AppManager.js:2, 26, 29-33; src/utils.js:2-5, 10, 25; src/app.js:8
Description: Variáveis `u`, `e`, `p`, `cid`, `cc`; `totalRevenue` é importado e nunca usado; `dbUser`, `dbPass` e `smtpUser` não têm leitor; `AppManager` e `utils` não dizem o que fazem.
Impact: Leitura lenta e falsa impressão de integrações que não existem.
Recommendation: Nomes descritivos internamente (as chaves do corpo da requisição não mudam) e remoção do que não é usado.

### [LOW] console.log como logging (AP-16)
File: src/AppManager.js:45; src/utils.js:13; src/app.js:13
Description: Mensagens de operação saem por `console.log`, sem nível nem formato.
Impact: Não há como filtrar ou correlacionar logs, nem impedir dados sensíveis num ponto único.
Recommendation: Logger pequeno com níveis, sem nova dependência.

## Deprecated APIs

APIs de código: nenhuma API deprecated identificada em `src/` (verificado: `new Buffer`, `url.parse`, `util.*` obsoletos, `crypto.createCipher`, `req.param`, `res.send(status)`, `app.del`, `body-parser` separado). `express.json()` e `Buffer.from` são as formas atuais.

Pacotes marcados como deprecated no lockfile (todos transitivos de `sqlite3` 5.1.7):

| Pacote | Linha | Trazido por | Substituto indicado |
|---|---|---|---|
| prebuild-install 7.1.3 | 1569 | sqlite3 | sem substituto direto (o `sqlite3` 6.0.1 ainda o declara) |
| tar 6.2.1 | 2113 | sqlite3, node-gyp | tar 7 (via sqlite3 6.x) |
| @npmcli/move-file 1.1.2 | 33 | node-gyp (cacache) | @npmcli/fs |
| are-we-there-yet 3.0.1 | 160 | node-gyp (npmlog) | sem suporte |
| gauge 4.0.4 | 763 | node-gyp (npmlog) | sem suporte |
| npmlog 6.0.2 | 1478 | node-gyp | sem suporte |
| glob 7.2.3 | 827 | node-gyp, cacache, rimraf | versão atual de glob |
| inflight 1.0.6 | 1074 | glob | lru-cache |
| rimraf 3.0.2 | 1718 | node-gyp, cacache | rimraf 4+ |

`sqlite3` 6.0.1 (consultado no registro npm) não declara `node-gyp` 8 e usa `tar` 7; `prebuild-install` deve permanecer como pendência.

## Phase 3 Plan

```
src/
  app.js                     start: cria o banco, monta a app, listen
  createApp.js               factory: injeta dependências e registra rotas e middlewares
  config/index.js            variáveis de ambiente
  config/constants.js        status e regra de pagamento
  database/connection.js     wrapper com Promises e fila de transações
  database/schema.js         schema e seed
  models/                    user, course, enrollment, payment, auditLog, report
  services/                  checkout, payment, report, user
  controllers/               checkout, report, user
  routes/index.js
  middlewares/               adminAuth, errorHandler, asyncHandler
  validators/checkout.js
  utils/                     password (scrypt), logger, errors
.env.example
.gitignore
```

Movimentos: dividir `AppManager.js` nas camadas acima e removê-lo junto com `utils.js`; atualizar `package.json`, `package-lock.json`, `README.md` e `api.http`.

## Contract Changes

- `GET /api/admin/financial-report`: antes aberto; depois exige `ADMIN_TOKEN` configurado e header `X-Admin-Token` correto, senão 403 (AP-04).
- `DELETE /api/users/:id`: antes aberto; depois mesma exigência de token, senão 403. Com token, o texto de sucesso e o comportamento sobre matrículas e pagamentos não mudam (AP-04).
- `DELETE /api/users/:id`: antes respondia 200 mesmo se o banco falhasse; depois 500 "Erro DB" (AP-12).
- `POST /api/checkout`: `card` ou `pwd` (quando usado, em usuário novo) de tipo diferente de texto: antes encerrava o processo ou gravava dado inválido; depois 400 "Bad Request", mantida a ordem das checagens (AP-11).
- `POST /api/checkout`: `usr` ou `eml` que sejam objeto, lista ou booleano: antes eram aceitos ou falhavam no banco; depois 400 "Bad Request" (AP-11).
- `POST /api/checkout`: pagamento recusado antes deixava o usuário criado; depois nada é gravado. Status e mensagem iguais; uma compra posterior com o mesmo e-mail usa os dados enviados nela (AP-08).
- `POST /api/checkout`: falha ao gravar a auditoria antes respondia 200; depois desfaz tudo e responde 500 "Erro DB" (AP-08).
- `POST /api/checkout`: erro de banco ao buscar o curso antes respondia 404; depois 500 "Erro DB" (AP-12).
- JSON malformado: antes 400 com página HTML e stack; depois 400 com texto "Bad Request" (AP-12).
- `GET /api/admin/financial-report`: erro de banco em consultas internas antes encerrava o processo ou era ignorado; depois 500 "Erro DB". Mesmo formato, com cursos e alunos em ordem estável por id; antes a ordem dependia dos callbacks (AP-10, AP-12).
- Operação (fora do HTTP): `PORT`, `ADMIN_TOKEN` e `PAYMENT_GATEWAY_KEY` passam a vir do ambiente; a versão mínima do Node passa a 20.17 por causa do `sqlite3` 6.x (AP-02, AP-13).

Ficam como pendência, sem mudança: autenticação do usuário existente no checkout (AP-09) e política de exclusão com órfãos e chaves estrangeiras (AP-08).

---
Total: 16 findings
