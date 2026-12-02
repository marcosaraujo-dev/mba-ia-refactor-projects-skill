# Skill `refactor-arch` — Refatoração Arquitetural Automatizada

Entrega do desafio [mba-ia-refactor-projects-skill](https://github.com/devfullcycle/mba-ia-refactor-projects-skill):
uma skill do Claude Code que analisa, audita e refatora projetos para o padrão MVC, em Python/Flask e Node.js/Express.

## Análise Manual

Linhas referentes ao código original (commit `6d1ce62`).

### Projeto 1 — `code-smells-project` (Python/Flask, API de e-commerce)

| Severidade | Problema | Local | Por que importa |
|---|---|---|---|
| CRITICAL | SQL Injection por concatenação de strings | `models.py:28, 47-50, 57-61, 105-111, 289-297` | `admin@loja.com' --` no login entra como administrador sem senha (reproduzido) |
| CRITICAL | Execução de SQL arbitrário e reset do banco sem autenticação | `app.py:47-78` | Qualquer cliente lê, altera ou apaga todos os dados |
| CRITICAL | `SECRET_KEY` hardcoded e devolvida no `/health` | `app.py:7`, `controllers.py:289` | Segredo no repositório e na resposta pública da API |
| CRITICAL | Senhas em texto puro e retornadas pela API | `database.py:75-82`, `models.py:72-103` | Vazamento direto das credenciais de todos os usuários |
| HIGH | Conexão SQLite global e mutável, compartilhada entre threads | `database.py:4-11` | Estado compartilhado entre requisições; impede testes isolados |
| HIGH | Regra de negócio dentro do acesso a dados; pedido gravado sem controle de transação | `models.py:133-169, 235-273` | Não há como testar a regra sem banco; falha no meio deixa pedido parcial |
| MEDIUM | Queries N+1 na listagem de pedidos, em duas funções quase idênticas | `models.py:171-233` | O número de consultas cresce com pedidos e itens; correções precisam ser feitas duas vezes |
| MEDIUM | Validação duplicada e incompleta entre criar e atualizar produto | `controllers.py:24-96` | A atualização aceita dados que a criação rejeita; tipo errado vira erro 500 |
| MEDIUM | `try/except` repetido em todos os handlers, devolvendo `str(e)` | `controllers.py:5-292` | Expõe detalhes internos e não há tratamento central |
| LOW | Magic numbers no cálculo de desconto | `models.py:256-262` | Faixas e percentuais sem nome nem justificativa |
| LOW | `print` como log e como "envio" de e-mail, SMS e push | `controllers.py:208-210` | Sem nível nem contexto; simula um efeito que não existe |

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express, LMS com checkout)

| Severidade | Problema | Local | Por que importa |
|---|---|---|---|
| CRITICAL | Credenciais de banco e chave de pagamento hardcoded | `src/utils.js:1-7` | Chave `pk_live` versionada no repositório |
| CRITICAL | Número do cartão e chave do gateway gravados em log | `src/AppManager.js:45` | Dado de cartão em texto puro nos logs (PCI) |
| CRITICAL | `AppManager` concentra banco, schema, rotas e regra de negócio | `src/AppManager.js:1-141` | God Class: nada pode ser testado ou trocado isoladamente |
| CRITICAL | `badCrypto` não é hash; senha padrão `"123456"` | `src/utils.js:17-23`, `src/AppManager.js:68` | Senhas recuperáveis e contas criadas com senha conhecida |
| CRITICAL | Relatório financeiro e exclusão de usuário sem autenticação | `src/AppManager.js:80, 131` | Dados financeiros públicos e exclusão por qualquer pessoa |
| HIGH | Checkout com várias escritas sem transação; exclusão deixa registros órfãos | `src/AppManager.js:28-78, 131-137` | Matrícula sem pagamento em caso de falha; relatório passa a mostrar `Unknown` |
| HIGH | Estado global mutável | `src/utils.js:9-15` | Cache sem expiração e compartilhado por toda a aplicação |
| MEDIUM | N+1 com callbacks aninhados e contadores manuais no relatório | `src/AppManager.js:80-129` | Lento, ordem não determinística e fácil de travar a resposta |
| MEDIUM | Validação mínima e erros de banco ignorados | `src/AppManager.js:35, 57, 131-136` | Responde sucesso mesmo quando a operação falha |
| MEDIUM | Dependências transitivas deprecated no lockfile (`tar@6`, `glob`, `rimraf@3`, entre outras) | `package-lock.json` | Pacotes sem manutenção, alguns com vulnerabilidades conhecidas |
| LOW | Nomes de variáveis `u`, `e`, `p`, `cid`, `cc` | `src/AppManager.js:29-33` | Leitura difícil; `e` ainda sugere erro |
| LOW | `totalRevenue` importado e não usado; status `"PAID"`/`"DENIED"` soltos | `src/AppManager.js:2, 46-48` | Código morto e strings mágicas |

### Projeto 3 — `task-manager-api` (Python/Flask + SQLAlchemy)

| Severidade | Problema | Local | Por que importa |
|---|---|---|---|
| CRITICAL | `SECRET_KEY` e senha de SMTP hardcoded | `app.py:13`, `services/notification_service.py:7-10` | Segredos versionados |
| CRITICAL | Senha com MD5 sem salt, e o hash é devolvido pela API | `models/user.py:16-32` | Hash quebrável exposto em qualquer consulta de usuário |
| HIGH | Token falso, nenhuma rota protegida e qualquer um cria usuário `admin` | `routes/user_routes.py:52, 71-78, 210` | Autenticação apenas aparente e elevação de privilégio |
| HIGH | Regra de negócio e serialização dentro das rotas; não há controllers | `routes/task_routes.py:85-154`, `routes/report_routes.py:13-101` | Rotas longas, sem reuso e sem teste isolado |
| MEDIUM | N+1 em listagem de tasks, resumo e categorias | `routes/task_routes.py:42-51`, `routes/report_routes.py:53-68, 158-165` | Consultas crescem com o volume de dados |
| MEDIUM | Cálculo de "atrasada" repetido, apesar de existir `Task.is_overdue()` | `models/task.py:50-60`, `routes/task_routes.py:30-39, 71-80` | A regra pode divergir entre endpoints |
| MEDIUM | `except:` sem tipo e sem tratamento central de erros | `routes/task_routes.py:62, 236`, `routes/report_routes.py:186, 207, 221` | Falhas engolidas, sem diagnóstico |
| MEDIUM | APIs deprecated: `Query.get()` e `datetime.utcnow()` | `routes/task_routes.py:67`, `models/task.py:52` | `LegacyAPIWarning` em execução; `utcnow` é deprecated desde o Python 3.12 |
| LOW | Imports não usados e código morto (`NotificationService`, helpers) | `app.py:7`, `utils/helpers.py:1-7`, `services/` | Ruído que sugere funcionalidades inexistentes |
| LOW | Magic numbers e listas de valores válidos repetidas; `print` como log | `routes/task_routes.py:96-114`, `utils/helpers.py:110-116` | Constantes existem e não são usadas |

## Construção da Skill

### Decisões de design

A skill usa **progressive disclosure**: o `SKILL.md` (cerca de 120 linhas) só orquestra as três fases e diz o que
ler em cada uma. O conhecimento fica em referências Markdown carregadas sob demanda, e as tarefas determinísticas
ficam em scripts Python (só biblioteca padrão), que são **executados, não carregados** no contexto.

```
.claude/skills/refactor-arch/
├── SKILL.md                     # orquestração das 3 fases e tabela "quando ler o quê"
├── references/
│   ├── project-analysis.md      # análise de projeto: linguagem, framework, banco, arquitetura
│   ├── anti-patterns-catalog.md # catálogo: sinais de detecção e severidade
│   ├── deprecated-apis.md       # APIs obsoletas e equivalentes modernos
│   ├── audit-report-template.md # template do relatório
│   ├── contract-policy.md       # o que a refatoração pode mudar no comportamento
│   ├── mvc-guidelines.md        # arquitetura alvo
│   ├── validation.md            # como provar que nada quebrou
│   ├── playbook/                # 14 transformações antes/depois, em 4 arquivos + índice
│   └── stacks/                  # notas de Python/Flask e Node/Express
└── scripts/
    ├── inventory.py             # Fase 1: arquivos, linhas, manifestos, tabelas, rotas
    ├── scan_signals.py          # Fase 2: candidatos com arquivo:linha
    ├── validate_report.py       # Fase 2: estrutura, ordem e linhas citadas
    ├── smoke_test.py            # Fase 3: linha de base e comparação das respostas
    └── common.py
```

| Fase | Carrega | Executa |
|---|---|---|
| 1 — Análise | `project-analysis.md` | `inventory.py` |
| 2 — Auditoria | catálogo, deprecated, template, política de contrato e a nota da stack detectada | `scan_signals.py`, `validate_report.py` |
| 3 — Refatoração | guidelines, índice do playbook (e só os arquivos dos findings), validação | `smoke_test.py` |

Outras decisões:

- `disable-model-invocation: true`: a skill altera código, então só roda quando chamada por `/refactor-arch`.
- Scripts referenciados por `${CLAUDE_SKILL_DIR}`, para funcionar em qualquer cópia da pasta.
- `allowed-tools` libera apenas os scripts de leitura; o `smoke_test.py`, que executa comandos, continua pedindo permissão.
- O que a varredura textual acha são **candidatos**: o agente confirma cada um por leitura.
- A pausa da Fase 2 encerra o turno. Nenhum arquivo do projeto é tocado antes da resposta.

### Catálogo de anti-patterns

| ID | Anti-pattern | Severidade | Por que está no catálogo |
|---|---|---|---|
| AP-01 | Injection | CRITICAL | Presente no projeto 1, com bypass de login reproduzido |
| AP-02 | Segredo hardcoded | CRITICAL | Presente nos três |
| AP-03 | God Class / God File | CRITICAL | Violação máxima de separação de responsabilidades |
| AP-04 | Endpoint administrativo ou destrutivo sem autenticação | CRITICAL | SQL arbitrário e reset de banco expostos |
| AP-05 | Credencial ou dado sensível mal protegido | CRITICAL | Texto puro, MD5, hash caseiro, cartão em log |
| AP-06 | Regra de negócio fora do lugar | HIGH | Principal obstáculo ao MVC |
| AP-07 | Estado global e acoplamento sem injeção de dependência | HIGH | Impede testes e causa interferência entre requisições |
| AP-08 | Escritas sem transação ou integridade | HIGH | Pedido e checkout podiam ficar pela metade |
| AP-09 | Autenticação falsa ou ausente | HIGH | Token falso e papel escolhido pelo cliente |
| AP-10 | Query N+1 | MEDIUM | Presente nos três |
| AP-11 | Validação ausente ou duplicada | MEDIUM | Gerava 500 e dados inválidos |
| AP-12 | Tratamento de erro disperso ou que vaza detalhes | MEDIUM | Inclui uso inadequado de middlewares (CORS) |
| AP-13 | APIs e dependências deprecated | MEDIUM | Exigência do desafio: `Query.get`, `utcnow`, pacotes no lockfile |
| AP-14 | Magic numbers e strings | LOW | Legibilidade |
| AP-15 | Nomenclatura e código morto | LOW | Legibilidade |
| AP-16 | `print`/`console.log` como log | LOW | Observabilidade |

### Como a skill se manteve agnóstica

- Nenhum arquivo, tabela ou rota específica dos três projetos aparece nas instruções da skill.
- A stack sai de sinais (manifesto, lockfile, imports); o conteúdo específico fica isolado em `references/stacks/`.
- Playbook com exemplos em Python e em JavaScript, descritos como transformações, não como receitas por projeto.
- O `smoke_test.py` testa por HTTP, a partir de um manifesto montado pelo agente com o inventário de rotas.
- **A mesma cópia da pasta roda nos três projetos.**

### Desafios encontrados e como foram resolvidos

| Problema observado | Correção |
|---|---|
| Na 1ª rodada, o relatório propôs **remover** `/admin/query`. As regras de compatibilidade eram lidas só na Fase 3, mas o contrato é decidido na Fase 2 | Criado `contract-policy.md`, lido na Fase 2: rota original nunca é removida |
| A Fase 3 declarou 62/62 e deixou passar uma mensagem alterada em `POST /login {}`. O `smoke_test.py` comparava só o formato do corpo | Passou a comparar valores (ignorando datas e campos voláteis declarados) e a exigir que campos removidos sumam. O projeto 1 foi restaurado e refatorado de novo |
| A skill usou `git rm`, alterando o índice do git | Regra explícita no `SKILL.md` |
| A varredura reproduzia um segredo na saída e não detectava `globalCache` | Mascaramento por linha e regra sem distinção de maiúsculas |
| Instruções globais do usuário (`~/.claude`) entravam na sessão e poderiam mascarar falhas da skill | Execuções com `--setting-sources project,local` e `claudeMdExcludes` |

## Resultados

Execuções com Claude Code 2.1.333 em 02/12/2026, em modo não interativo (`claude -p`, respondendo `y` na mesma
sessão após a Fase 2) e sem as configurações globais do usuário. Relatórios em [`reports/`](reports/).

### Resumo das auditorias

| Projeto | Stack detectada | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| 1 — [`audit-project-1.md`](reports/audit-project-1.md) | Python + Flask 3.1.1 | 6 | 4 | 5 | 3 | **18** |
| 2 — [`audit-project-2.md`](reports/audit-project-2.md) | JavaScript + Express 4.22.1 | 4 | 6 | 3 | 3 | **16** |
| 3 — [`audit-project-3.md`](reports/audit-project-3.md) | Python + Flask 3.0.0 | 3 | 4 | 6 | 3 | **16** |

### Antes e depois

| Projeto | Antes | Depois |
|---|---|---|
| 1 | 4 arquivos (`app`, `controllers`, `models`, `database`), ~780 linhas | `app.py` + `src/` com `routes`, `controllers`, `validators`, `services`, `models`, `database`, `middlewares`, configuração e erros |
| 2 | 3 arquivos (`app`, `AppManager`, `utils`), ~180 linhas | `src/` com `config`, `database`, `models`, `services`, `controllers`, `routes`, `middlewares`, `validators`, `utils` e `createApp` |
| 3 | `models`, `routes`, `services`, `utils`, com regra e consultas dentro das rotas | Estrutura mantida e completada com `config`, `controllers` e `middlewares`; rotas só mapeiam; categorias separadas dos relatórios |

Árvores finais:

```
code-smells-project/        ecommerce-api-legacy/       task-manager-api/
├── app.py                  └── src/                    ├── app.py
└── src/                        ├── app.js              ├── database.py
    ├── factory.py              ├── createApp.js        ├── seed.py
    ├── config.py               ├── config/             ├── config/
    ├── constants.py            ├── database/           ├── models/
    ├── errors.py               ├── models/             ├── routes/
    ├── routes/                 ├── services/           ├── controllers/
    ├── controllers/            ├── controllers/        ├── services/
    ├── validators/             ├── routes/             ├── middlewares/
    ├── services/               ├── middlewares/        └── utils/
    ├── models/                 ├── validators/
    ├── database/               └── utils/
    └── middlewares/
```

### Checklist de validação

| Item | P1 | P2 | P3 |
|---|:-:|:-:|:-:|
| **Fase 1** — linguagem detectada corretamente | ✅ | ✅ | ✅ |
| Framework detectado corretamente | ✅ | ✅ | ✅ |
| Domínio descrito corretamente | ✅ e-commerce | ✅ LMS com checkout | ✅ Task Manager |
| Número de arquivos condiz com a realidade | ✅ 4 | ✅ 3 | ✅ 15 |
| **Fase 2** — relatório segue o template | ✅ | ✅ | ✅ |
| Cada finding tem arquivo e linhas | ✅ | ✅ | ✅ |
| Findings ordenados CRITICAL → LOW | ✅ | ✅ | ✅ |
| Mínimo de 5 findings | ✅ 18 | ✅ 16 | ✅ 16 |
| APIs deprecated verificadas | ✅ nenhuma no projeto | ✅ 9 pacotes no lockfile | ✅ `utcnow`, `Query.get` |
| Skill pausa antes da Fase 3 | ✅ | ✅ | ✅ |
| **Fase 3** — estrutura segue o padrão MVC | ✅ | ✅ | ✅ |
| Configuração em módulo próprio, sem segredo hardcoded | ✅¹ | ✅ | ✅ |
| Models abstraem os dados | ✅ | ✅ | ✅ |
| Views/Routes separadas | ✅ | ✅ | ✅ |
| Controllers concentram o fluxo | ✅ | ✅ | ✅ |
| Error handling centralizado | ✅ | ✅ | ✅ |
| Entry point claro | ✅ `app.py` | ✅ `src/app.js` | ✅ `app.py` |
| Aplicação inicia sem erros | ✅ | ✅ | ✅ |
| Endpoints originais respondem | ✅ 19/19 | ✅ 3/3 | ✅ 22/22 |

¹ O seed do projeto 1 mantém senhas de demonstração fora de produção, substituíveis por variáveis de ambiente.

`validate_report.py` confirmou a estrutura, a ordem e a existência das linhas citadas nos três relatórios, contra
o código original.

### Verificação independente

Além da validação feita pela própria skill, as respostas dos projetos originais foram gravadas antes e comparadas
depois, a partir de um clone limpo com ambientes novos e com `ADMIN_TOKEN` definido:

| Projeto | Requisições idênticas | Diferenças, todas declaradas em *Contract Changes* |
|---|---|---|
| 1 | 32/36 | `senha`, `secret_key`, `db_path` e `debug` removidos; login com SQL Injection agora devolve 401 |
| 2 | 7/8 | ordem dos alunos no relatório passou a ser estável (antes dependia dos callbacks) |
| 3 | 39/43 | `password` removido; o token do login agora é assinado |

Sem token, as rotas administrativas respondem 403.

### Logs das aplicações após a refatoração

Gerados em 02/12/2026 por um roteiro de testes que copia cada projeto para um diretório temporário, sobe a
aplicação, chama as rotas (sucesso e erro) e grava as respostas e a saída do servidor. As requisições usam
`ADMIN_TOKEN` de teste; os casos sem token estão indicados. Nos logs, horários e avisos do servidor de
desenvolvimento foram omitidos.

#### `code-smells-project` — 36 requisições, 19 rotas, nenhuma resposta 5xx

<details>
<summary>Requisições e status</summary>

```
200  GET /
200  GET /health
200  GET /produtos
200  GET /produtos/1
404  GET /produtos/999
200  GET /produtos/busca?q=Mouse
200  GET /produtos/busca?categoria=moveis&preco_min=100&preco_max=5000
201  POST /produtos
400  POST /produtos
400  POST /produtos
400  POST /produtos
200  PUT /produtos/11
404  PUT /produtos/999
200  DELETE /produtos/11
404  DELETE /produtos/999
200  GET /usuarios
200  GET /usuarios/1
404  GET /usuarios/999
201  POST /usuarios
400  POST /usuarios
200  POST /login
200  POST /login
401  POST /login
401  POST /login
400  POST /login
201  POST /pedidos
400  POST /pedidos
400  POST /pedidos
400  POST /pedidos
200  GET /pedidos
200  GET /pedidos/usuario/2
200  PUT /pedidos/1/status
400  PUT /pedidos/1/status
200  GET /relatorios/vendas
200  POST /admin/query
200  POST /admin/reset-db
403  POST /admin/query   (sem token)
403  POST /admin/reset-db   (sem token)
```

</details>

<details>
<summary>Log do servidor</summary>

```
INFO __main__: servidor iniciado em http://127.0.0.1:5000
 * Serving Flask app 'src.factory'
 * Debug mode: off
 * Running on http://127.0.0.1:5000
"GET / HTTP/1.1" 200
"GET /health HTTP/1.1" 200
"GET /produtos HTTP/1.1" 200
"GET /produtos/1 HTTP/1.1" 200
"GET /produtos/999 HTTP/1.1" 404
"GET /produtos/busca?q=Mouse HTTP/1.1" 200
"GET /produtos/busca?categoria=moveis&preco_min=100&preco_max=5000 HTTP/1.1" 200
INFO src.services.produto_service: produto 11 criado
"POST /produtos HTTP/1.1" 201
"POST /produtos HTTP/1.1" 400
"POST /produtos HTTP/1.1" 400
"POST /produtos HTTP/1.1" 400
"PUT /produtos/11 HTTP/1.1" 200
"PUT /produtos/999 HTTP/1.1" 404
INFO src.services.produto_service: produto 11 excluído
"DELETE /produtos/11 HTTP/1.1" 200
"DELETE /produtos/999 HTTP/1.1" 404
"GET /usuarios HTTP/1.1" 200
"GET /usuarios/1 HTTP/1.1" 200
"GET /usuarios/999 HTTP/1.1" 404
INFO src.services.usuario_service: usuário 4 criado
"POST /usuarios HTTP/1.1" 201
"POST /usuarios HTTP/1.1" 400
INFO src.services.usuario_service: login do usuário 4
"POST /login HTTP/1.1" 200
INFO src.services.usuario_service: login do usuário 2
"POST /login HTTP/1.1" 200
WARNING src.services.usuario_service: tentativa de login recusada
"POST /login HTTP/1.1" 401
WARNING src.services.usuario_service: tentativa de login recusada
"POST /login HTTP/1.1" 401
"POST /login HTTP/1.1" 400
INFO src.services.notificacao_service: envio simulado por e-mail: pedido 1 do usuário 2
INFO src.services.notificacao_service: envio simulado por SMS: pedido 1 do usuário 2
INFO src.services.notificacao_service: envio simulado por push: pedido 1 do usuário 2
"POST /pedidos HTTP/1.1" 201
"POST /pedidos HTTP/1.1" 400
"POST /pedidos HTTP/1.1" 400
"POST /pedidos HTTP/1.1" 400
"GET /pedidos HTTP/1.1" 200
"GET /pedidos/usuario/2 HTTP/1.1" 200
INFO src.services.notificacao_service: pedido 1 aprovado: preparar envio
"PUT /pedidos/1/status HTTP/1.1" 200
"PUT /pedidos/1/status HTTP/1.1" 400
"GET /relatorios/vendas HTTP/1.1" 200
"POST /admin/query HTTP/1.1" 200
WARNING src.services.admin_service: banco de dados resetado
"POST /admin/reset-db HTTP/1.1" 200
```

</details>

#### `ecommerce-api-legacy` — 8 requisições, 3 rotas, nenhuma resposta 5xx

<details>
<summary>Requisições e status</summary>

```
200  POST /api/checkout
400  POST /api/checkout
200  POST /api/checkout
404  POST /api/checkout
400  POST /api/checkout
200  GET /api/admin/financial-report
200  DELETE /api/users/1
200  GET /api/admin/financial-report
403  GET /api/admin/financial-report   (sem token)
403  DELETE /api/users/1   (sem token)
403  GET /api/admin/financial-report   (sem token)
```

</details>

<details>
<summary>Log do servidor</summary>

```
> desafio-arquitetura-ia-boilerplate@1.0.0 start
> node src/app.js
INFO LMS API rodando na porta 3000
INFO Checkout concluído: curso 2, usuário 2, matrícula 2
INFO Checkout concluído: curso 2, usuário 1, matrícula 3
```

</details>

#### `task-manager-api` — 43 requisições, 22 rotas, nenhuma resposta 5xx

<details>
<summary>Requisições e status</summary>

```
200  GET /
200  GET /health
200  GET /tasks
200  GET /tasks/1
404  GET /tasks/999
201  POST /tasks
400  POST /tasks
400  POST /tasks
400  POST /tasks
404  POST /tasks
400  POST /tasks
200  PUT /tasks/11
404  PUT /tasks/999
200  GET /tasks/search?q=bug
200  GET /tasks/search?status=pending&priority=1&user_id=1
200  GET /tasks/stats
200  DELETE /tasks/11
404  DELETE /tasks/999
200  GET /users
200  GET /users/1
404  GET /users/999
201  POST /users
409  POST /users
400  POST /users
200  PUT /users/4
404  PUT /users/999
200  GET /users/1/tasks
404  GET /users/999/tasks
200  POST /login
401  POST /login
400  POST /login
200  DELETE /users/4
404  DELETE /users/999
200  GET /reports/summary
200  GET /reports/user/1
404  GET /reports/user/999
200  GET /categories
201  POST /categories
400  POST /categories
200  PUT /categories/5
404  PUT /categories/999
200  DELETE /categories/5
404  DELETE /categories/999
403  POST /users   (role admin, sem token)
201  POST /users   (role admin, com token)
```

</details>

<details>
<summary>Log do servidor</summary>

```
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:5000
"GET / HTTP/1.1" 200
"GET /health HTTP/1.1" 200
"GET /tasks HTTP/1.1" 200
"GET /tasks/1 HTTP/1.1" 200
"GET /tasks/999 HTTP/1.1" 404
INFO services.task_service: task criada: id=11
"POST /tasks HTTP/1.1" 201
"POST /tasks HTTP/1.1" 400
"POST /tasks HTTP/1.1" 400
"POST /tasks HTTP/1.1" 400
"POST /tasks HTTP/1.1" 404
"POST /tasks HTTP/1.1" 400
INFO services.task_service: task atualizada: id=11
"PUT /tasks/11 HTTP/1.1" 200
"PUT /tasks/999 HTTP/1.1" 404
"GET /tasks/search?q=bug HTTP/1.1" 200
"GET /tasks/search?status=pending&priority=1&user_id=1 HTTP/1.1" 200
"GET /tasks/stats HTTP/1.1" 200
INFO services.task_service: task deletada: id=11
"DELETE /tasks/11 HTTP/1.1" 200
"DELETE /tasks/999 HTTP/1.1" 404
"GET /users HTTP/1.1" 200
"GET /users/1 HTTP/1.1" 200
"GET /users/999 HTTP/1.1" 404
INFO services.user_service: usuário criado: id=4
"POST /users HTTP/1.1" 201
"POST /users HTTP/1.1" 409
"POST /users HTTP/1.1" 400
"PUT /users/4 HTTP/1.1" 200
"PUT /users/999 HTTP/1.1" 404
"GET /users/1/tasks HTTP/1.1" 200
"GET /users/999/tasks HTTP/1.1" 404
"POST /login HTTP/1.1" 200
"POST /login HTTP/1.1" 401
"POST /login HTTP/1.1" 400
INFO services.user_service: usuário deletado: id=4
"DELETE /users/4 HTTP/1.1" 200
"DELETE /users/999 HTTP/1.1" 404
"GET /reports/summary HTTP/1.1" 200
"GET /reports/user/1 HTTP/1.1" 200
"GET /reports/user/999 HTTP/1.1" 404
"GET /categories HTTP/1.1" 200
"POST /categories HTTP/1.1" 201
"POST /categories HTTP/1.1" 400
"PUT /categories/5 HTTP/1.1" 200
"PUT /categories/999 HTTP/1.1" 404
"DELETE /categories/5 HTTP/1.1" 200
"DELETE /categories/999 HTTP/1.1" 404
```

</details>

### Mudanças de comportamento

- Rotas administrativas (`/admin/*` no projeto 1; `/api/admin/financial-report` e `DELETE /api/users/:id` no projeto 2) exigem o header `X-Admin-Token` igual à variável `ADMIN_TOKEN`; sem ela, respondem 403.
- No projeto 3, criar ou promover usuário a `admin` ou `manager` exige o mesmo token.
- Senhas, hashes e segredos saíram das respostas.
- Entradas inválidas que causavam 500 ou corrompiam dados passam a receber 4xx.
- Nos projetos Python, o padrão é debug desligado e bind em `127.0.0.1` (`HOST=0.0.0.0` para expor).
- O projeto 2 passou a exigir Node 20.17 ou superior, por causa da atualização do `sqlite3`.

A lista completa está em cada relatório.

### Pendências conhecidas

| Projeto | Pendência |
|---|---|
| Todos | Segredos antigos continuam no histórico do git e devem ser considerados comprometidos |
| Todos | Rotas comuns seguem sem autenticação: exigir login quebraria os clientes atuais |
| 1 e 3 | CORS configurável, mas aberto por padrão |
| 1 | Chaves estrangeiras só em bancos novos; excluir produto não trata itens de pedido; cancelamento não devolve estoque; alterar status de pedido inexistente responde 200 |
| 2 | Falta decidir a política de exclusão de usuário (cascata, anonimização ou bloqueio); `prebuild-install`, dependência do `sqlite3`, segue deprecated |
| 3 | `NotificationService` sem chamador e verificação de token ainda não usada por rotas; formato de cor e tamanho de nomes sem validação; seed com senhas curtas |

### Comportamento em stacks diferentes

- No monólito (projeto 1), a Fase 3 criou a estrutura inteira. No projeto já em camadas (3), preservou as pastas e completou o que faltava.
- No Node/Express, a skill identificou problemas próprios da stack: queda do processo com `card` numérico, pirâmide de callbacks no relatório e pacotes deprecated no lockfile.
- Em Python, a detecção de deprecated apontou `utcnow` e `Query.get` no projeto 3 e informou que não havia ocorrência no projeto 1.
- As fases 1 e 2 levaram cerca de 2 minutos; a Fase 3, de 4 a 7 minutos.
- A busca textual não encontra God Class, transação ausente nem falta de autorização: esses findings vêm da leitura orientada pelo catálogo.

## Como Executar

### Pré-requisitos

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) instalado e autenticado
- Python 3.11 ou superior no `PATH` (projetos 1 e 3 e scripts da skill)
- Node.js 20.17 ou superior (projeto 2)
- Git

### Rodar a skill

A skill está em `.claude/skills/refactor-arch/` dentro dos três projetos.

```bash
cd code-smells-project
claude "/refactor-arch ../reports/audit-project-1.md"

cd ../ecommerce-api-legacy
claude "/refactor-arch ../reports/audit-project-2.md"

cd ../task-manager-api
claude "/refactor-arch ../reports/audit-project-3.md"
```

Sem o argumento, o relatório é salvo como `reports/audit-<pasta-do-projeto>.md`. Ao fim da Fase 2, responda `y`
para refatorar ou `n` para encerrar.

O código deste repositório **já está refatorado**. Para repetir a execução sobre o código original:

```bash
git worktree add ../original 6d1ce62
cp -r code-smells-project/.claude ../original/code-smells-project/
cd ../original/code-smells-project
claude "/refactor-arch"
```

### Validar a refatoração

Os exemplos usam sintaxe bash no Windows (Git Bash). No Linux ou macOS, ative o ambiente com
`. .venv/bin/activate`; no PowerShell, defina variáveis com `$env:ADMIN_TOKEN = "teste"`.
Os projetos 1 e 3 usam a porta 5000, então rode um de cada vez.

```bash
# Projeto 1
cd code-smells-project
python -m venv .venv && . .venv/Scripts/activate
pip install -r requirements.txt
ADMIN_TOKEN=teste python app.py
# em outro terminal
curl http://127.0.0.1:5000/health
curl http://127.0.0.1:5000/produtos
curl -X POST -H "X-Admin-Token: teste" -H "Content-Type: application/json" \
     -d '{"sql":"SELECT COUNT(*) AS n FROM produtos"}' http://127.0.0.1:5000/admin/query

# Projeto 2 (outras requisições de exemplo em api.http)
cd ../ecommerce-api-legacy
npm install
ADMIN_TOKEN=teste npm start
# em outro terminal
curl -H "X-Admin-Token: teste" http://localhost:3000/api/admin/financial-report

# Projeto 3
cd ../task-manager-api
python -m venv .venv && . .venv/Scripts/activate
pip install -r requirements.txt
python seed.py && python app.py
# em outro terminal
curl http://127.0.0.1:5000/tasks
curl http://127.0.0.1:5000/reports/summary
```

### Ordem de execução

1. Análise manual dos três projetos
2. Criação da skill no projeto 1
3. Execução no projeto 1, iterando até as três fases passarem
4. Cópia da skill e execução no projeto 2
5. Cópia da skill e execução no projeto 3
6. Verificação final a partir de um clone limpo
