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
| Instruções globais do usuário (`~/.claude`) entravam na sessão e poderiam mascarar falhas da skill | Execuções com `--setting-sources project,local` |
| Revisão reprovou a 1ª rodada: AP-09 (HIGH) ficava como pendência, com rotas comuns sem guarda e checkout sem verificar a senha | `contract-policy.md` passou a exigir que a Fase 3 **feche** CRITICAL/HIGH, declarando a mudança de contrato; playbook T05, catálogo, `validation.md` e `smoke_test.py` (login e reaproveitamento do token) alinhados; skill executada de novo nos três projetos |
| Na 2ª rodada, o projeto 3 ficou sem `controllers/` (as rotas fizeram esse papel) | `mvc-guidelines.md` exige `controllers/` como camada própria; projeto 3 executado de novo |
| Revisão reprovou a 3ª rodada: o relatório do projeto 3 mandava habilitar `PRAGMA foreign_keys=ON` (AP-08) e o código só zerava `category_id`; com SQLAlchemy não havia pragma nem listener de conexão | Playbook T09, catálogo, `contract-policy.md`, `validation.md` e `scan_signals.py` reforçados (ver [Revisão do AP-08](#revisão-do-ap-08)); projeto 3 executado de novo |
| No Git Bash do Windows, `/refactor-arch` virava um caminho de arquivo e a skill nem rodava | Executar com `MSYS_NO_PATHCONV=1` (ou no PowerShell) |

## Resultados

Execuções com Claude Code 2.1.333 em 09/12/2026, em modo não interativo (`claude -p`, respondendo `y` na mesma
sessão após a Fase 2), sobre o código original (commit `6d1ce62`) e usando apenas as configurações do projeto.
Esta é a **segunda rodada**: a primeira (02/12/2026) foi reprovada porque o AP-09 (HIGH) ficou como pendência
(ver [Revisão do AP-09](#revisão-do-ap-09)). Depois, o projeto 3 foi executado de novo em 16/12/2026 (**terceira rodada**, com
Claude Code 2.1.348) por causa do AP-08 (ver [Revisão do AP-08](#revisão-do-ap-08)); o relatório, o código e o log desse
projeto são dessa data. Relatórios em [`reports/`](reports/).

### Resumo das auditorias

| Projeto | Stack detectada | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|---|---|
| 1 — [`audit-project-1.md`](reports/audit-project-1.md) | Python + Flask 3.1.1 | 5 | 4 | 4 | 3 | **16** |
| 2 — [`audit-project-2.md`](reports/audit-project-2.md) | JavaScript + Express 4.22.1 | 5 | 4 | 4 | 3 | **16** |
| 3 — [`audit-project-3.md`](reports/audit-project-3.md) | Python 3.11 + Flask 3.0.0 | 5 | 6 | 6 | 3 | **20** |

### Antes e depois

| Projeto | Antes | Depois |
|---|---|---|
| 1 | 4 arquivos (`app`, `controllers`, `models`, `database`), ~780 linhas | `app.py` + `routes`, `controllers`, `validators`, `services`, `models`, `middlewares`, `config`, `constants`, `database` e `exceptions` |
| 2 | 3 arquivos (`app`, `AppManager`, `utils`), ~180 linhas | `src/` com `config`, `database`, `models`, `services`, `controllers`, `routes`, `middlewares`, `utils` e `createApp` |
| 3 | `models`, `routes`, `services`, `utils`, com regra e consultas dentro das rotas | Estrutura mantida e completada com `config.py`, `constants.py`, `factory.py`, `controllers`, `validators`, `middleware`; rotas só mapeiam método, caminho e guarda |

Árvores finais:

```
code-smells-project/        ecommerce-api-legacy/       task-manager-api/
├── app.py                  └── src/                    ├── app.py
├── config.py                   ├── app.js              ├── factory.py
├── constants.py                ├── createApp.js        ├── config.py
├── exceptions.py               ├── config/             ├── constants.py
├── database.py                 ├── database/           ├── database.py
├── routes/                     ├── models/             ├── seed.py
├── controllers/                ├── services/           ├── models/
├── validators/                 ├── controllers/        ├── routes/
├── services/                   ├── routes/             ├── controllers/
├── models/                     ├── middlewares/        ├── validators/
└── middlewares/                └── utils/              ├── services/
                                                        ├── middleware/
                                                        └── utils/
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
| Mínimo de 5 findings | ✅ 16 | ✅ 16 | ✅ 20 |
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
| Endpoints originais respondem² | ✅ 88/88 | ✅ 14/14 | ✅ 118/118 |
| **AP-09 (HIGH) resolvido, não só recomendado** | ✅ | ✅ | ✅ |

¹ O seed do projeto 1 mantém senhas de demonstração, gravadas com hash.
² Contagem do próprio `smoke_test.py` da skill (inclui os casos novos de 401/403). Toda diferença em relação à linha de base
é uma mudança declarada em *Contract Changes*.

`validate_report.py` confirmou a estrutura, a ordem e a existência das linhas citadas nos três relatórios, contra
o código original.

### Revisão do AP-09

O revisor reprovou a primeira rodada: o AP-09 era recomendado e registrado como pendência, e o problema continuava
(rotas de produtos, usuários e pedidos sem guarda no projeto 1; checkout do projeto 2 aceitando conta existente sem
verificar a senha). A correção foi na **skill**, não nos projetos:

- [`contract-policy.md`](code-smells-project/.claude/skills/refactor-arch/references/contract-policy.md) ganhou a
  **regra de fechamento**: a Fase 3 fecha todo finding CRITICAL e HIGH; "quebraria os clientes" deixa de ser motivo
  para adiar. Mudança de contrato necessária é declarada na Fase 2 (o usuário aprova com `y`) e aplicada na Fase 3.
  Só sobra pendência para ação fora do código (rotacionar segredo) ou decisão de negócio sem resposta no código.
  Os itens 7 a 9 definem o contrato do AP-09: Bearer obrigatório nas rotas comuns (401), dono ou papel (403) e senha
  verificada onde só havia e-mail.
- O catálogo (sinais do AP-09), o playbook (T05: token assinado, guarda na tabela de rotas, dono/papel, prova de senha),
  o `SKILL.md` e o `validation.md` foram alinhados com isso.
- O `smoke_test.py` aprendeu a fazer login e reaproveitar o token nas requisições seguintes (`capture` no manifesto),
  para comparar o comportamento autenticado com a linha de base e exigir 401/403 nos casos sem credencial.
- `mvc-guidelines.md` passou a exigir `controllers/` como camada própria (na primeira tentativa do projeto 3 a skill
  deixou as rotas fazerem esse papel). O projeto 3 foi executado de novo com essa linha; os projetos 1 e 2 já a
  cumpriam.

| Projeto | Como o AP-09 foi fechado |
|---|---|
| 1 | `POST /login` emite token assinado e com expiração (mesmo campo `token`). `Authorization: Bearer` obrigatório em produtos, usuários, pedidos e relatórios (401). Escrita de catálogo, `GET /usuarios`, `GET /pedidos`, status de pedido e relatórios exigem `tipo = admin` no token ou `X-Admin-Token` (403). `/usuarios/<id>`, `/pedidos/usuario/<id>` e `POST /pedidos` só para o dono ou admin (403). Públicas: `/`, `/health`, `POST /login`, `POST /usuarios` |
| 2 | Não há login no projeto, então a skill não inventou um. O checkout passou a **verificar a senha**: conta existente com senha ausente ou errada responde 401; conta nova sem senha responde 400 (acabou a senha padrão `123456`). Rotas administrativas seguem com `X-Admin-Token` |
| 3 | Token assinado e com expiração. Bearer obrigatório em todas as rotas, exceto `/`, `/health`, `POST /login` e `POST /users` (401). Dono ou privilegiado em `/users/<id>`, `/tasks/<id>` e relatórios por usuário; dados de todos e categorias (escrita) exigem papel `admin` ou `X-Admin-Token` (403). `role` `admin`/`manager` e `active` vindos do cliente exigem `X-Admin-Token` |

### Revisão do AP-08

O revisor reprovou a rodada seguinte: o relatório do `task-manager-api` recomendava, no AP-08, **zerar `category_id` das
tasks e habilitar `PRAGMA foreign_keys=ON`**, mas o código só aplicava a primeira parte. Os projetos 1 e 2 ligavam a
pragma porque abrem a conexão SQLite direto; com SQLAlchemy ela exige um listener de conexão, e a skill não sabia
disso. A causa estava na **skill**:

- o playbook T09 não dizia que o SQLite ignora FK sem a pragma, que ela vale por conexão, nem como ligá-la em ORM;
- a política de fechamento mandava fechar o finding, mas não dizia que isso inclui **todos** os itens da `Recommendation`.

Correção (replicada nas três cópias da skill):

- [`playbook/data-performance.md`](task-manager-api/.claude/skills/refactor-arch/references/playbook/data-performance.md):
  seção "SQLite: habilitar as chaves estrangeiras" com o snippet de `sqlite3`, de SQLAlchemy
  (`event.listens_for(Engine, "connect")`, restrito a conexões `sqlite3`) e de driver Node, e o aviso para conferir a
  ordem de seed e escritas antes de ligar;
- [`anti-patterns-catalog.md`](task-manager-api/.claude/skills/refactor-arch/references/anti-patterns-catalog.md): SQLite sem a
  pragma, em qualquer camada, é sinal do AP-08;
- [`contract-policy.md`](task-manager-api/.claude/skills/refactor-arch/references/contract-policy.md): a Fase 3 aplica a
  `Recommendation` inteira, com ou sem ORM; item não aplicado vira pendência explícita;
- [`validation.md`](task-manager-api/.claude/skills/refactor-arch/references/validation.md): com SQLite, provar que
  `PRAGMA foreign_keys` retorna 1 e que apagar um pai com filho é rejeitado pelo banco;
- `scan_signals.py`: novo sinal quando há SQLite e nenhuma ativação de `foreign_keys` no projeto.

O projeto 3 foi executado de novo a partir do código original (`6d1ce62`). O relatório agora lista 20 findings (um a
mais, em AP-13) e a Fase 3 criou o listener em [`database.py`](task-manager-api/database.py). Conferido fora da skill:
`PRAGMA foreign_keys` = 1, `INSERT` de task com `category_id` inexistente rejeitado (`IntegrityError`) e
`DELETE /categories/1` com 6 tasks vinculadas responde 200 e deixa as 6 com `category_id` nulo, sem órfãs. Os projetos
1 e 2 não foram alterados: já ativavam a pragma, e o novo sinal do `scan_signals.py` não aponta nada neles.

### Verificação independente

Feita fora da skill, a partir de uma cópia limpa de cada projeto (dependências em ambiente virtual novo, `ADMIN_TOKEN`
definido), com um roteiro próprio que chama as rotas com e sem credencial. Resultado dos casos que fecham o AP-09:

| Caso | P1 | P2 | P3 |
|---|:-:|:-:|:-:|
| Rota de dados sem token | 401 | — | 401 |
| Token falso (`fake-...`) | 401 | — | 401 |
| Usuário comum acessando dado de outro | 403 | — | 403 |
| Usuário comum em rota de gestão (relatórios, listagem geral) | 403 | — | 403 |
| Administrador | 200 | — | 200 |
| Checkout, conta existente sem senha / senha errada | — | 401 / 401 | — |
| Checkout, conta existente com a senha correta | — | 200 | — |
| Rotas administrativas sem `X-Admin-Token` | 403 | 403 | — |

Nenhuma resposta 5xx em 99 requisições (50 + 14 + 35).

### Logs das aplicações após a refatoração

Gerados em 09/12/2026 por esse roteiro (projeto 3 refeito em 16/12/2026), que copia cada projeto para um diretório temporário, sobe a aplicação, faz login
quando há login, chama as rotas (sucesso e erro) e grava as respostas e a saída do servidor. `ADMIN_TOKEN` de teste
definido; os casos sem credencial estão indicados. Nos logs, horários e avisos do servidor de desenvolvimento foram omitidos.

#### `code-smells-project` — 50 requisições, 19 rotas, nenhuma resposta 5xx

<details>
<summary>Requisições e status</summary>

```
200  GET /
200  GET /health
200  POST /login   (cliente)
200  POST /login   (admin)
401  POST /login   (senha errada)
401  POST /login   (usuário inexistente)
400  POST /login   (sem dados)
401  GET /produtos   (sem token)
401  GET /produtos   (token falso)
200  GET /produtos
200  GET /produtos/1
404  GET /produtos/999
200  GET /produtos/busca?q=Mouse
200  GET /produtos/busca?categoria=moveis&preco_min=100&preco_max=5000
201  POST /produtos   (admin)
403  POST /produtos   (cliente comum)
400  POST /produtos   (sem dados)
400  POST /produtos   (preço negativo)
400  POST /produtos   (nome vazio)
200  PUT /produtos/11
404  PUT /produtos/999
200  DELETE /produtos/11
404  DELETE /produtos/999
200  GET /usuarios
403  GET /usuarios   (cliente comum)
200  GET /usuarios/2   (próprio)
403  GET /usuarios/1   (de outro usuário)
404  GET /usuarios/999
201  POST /usuarios   (cadastro público)
400  POST /usuarios   (sem dados)
201  POST /pedidos   (próprio)
403  POST /pedidos   (em nome de outro)
400  POST /pedidos   (sem itens)
400  POST /pedidos   (produto inexistente)
400  POST /pedidos   (estoque insuficiente)
401  POST /pedidos   (sem token)
200  GET /pedidos
403  GET /pedidos   (cliente comum)
200  GET /pedidos/usuario/2   (próprio)
403  GET /pedidos/usuario/1   (de outro usuário)
200  PUT /pedidos/1/status
400  PUT /pedidos/1/status   (status inválido)
403  PUT /pedidos/1/status   (cliente comum)
200  GET /relatorios/vendas
403  GET /relatorios/vendas   (cliente comum)
200  POST /admin/query   (com X-Admin-Token)
400  POST /admin/query   (só leitura)
200  POST /admin/reset-db   (com X-Admin-Token)
403  POST /admin/query   (sem token)
403  POST /admin/reset-db   (sem token)
```

</details>

<details>
<summary>Log do servidor</summary>

```
INFO __main__: Servidor iniciado em http://127.0.0.1:5000
 * Serving Flask app 'app'
 * Debug mode: off
 * Running on http://127.0.0.1:5000
"GET / HTTP/1.1" 200
"GET /health HTTP/1.1" 200
INFO services.usuario_service: Login bem-sucedido: usuário 2
"POST /login HTTP/1.1" 200
INFO services.usuario_service: Login bem-sucedido: usuário 1
"POST /login HTTP/1.1" 200
WARNING services.usuario_service: Login falhou
"POST /login HTTP/1.1" 401
WARNING services.usuario_service: Login falhou
"POST /login HTTP/1.1" 401
"POST /login HTTP/1.1" 400
"GET /produtos HTTP/1.1" 401
"GET /produtos HTTP/1.1" 401
INFO services.produto_service: Listando 10 produtos
"GET /produtos HTTP/1.1" 200
"GET /produtos/1 HTTP/1.1" 200
"GET /produtos/999 HTTP/1.1" 404
"GET /produtos/busca?q=Mouse HTTP/1.1" 200
"GET /produtos/busca?categoria=moveis&preco_min=100&preco_max=5000 HTTP/1.1" 200
INFO services.produto_service: Produto criado com ID: 11
"POST /produtos HTTP/1.1" 201
"POST /produtos HTTP/1.1" 403
"POST /produtos HTTP/1.1" 400
"POST /produtos HTTP/1.1" 400
"POST /produtos HTTP/1.1" 400
"PUT /produtos/11 HTTP/1.1" 200
"PUT /produtos/999 HTTP/1.1" 404
INFO services.produto_service: Produto 11 deletado
"DELETE /produtos/11 HTTP/1.1" 200
"DELETE /produtos/999 HTTP/1.1" 404
"GET /usuarios HTTP/1.1" 200
"GET /usuarios HTTP/1.1" 403
"GET /usuarios/2 HTTP/1.1" 200
"GET /usuarios/1 HTTP/1.1" 403
"GET /usuarios/999 HTTP/1.1" 404
INFO services.usuario_service: Usuário criado: id 4
"POST /usuarios HTTP/1.1" 201
"POST /usuarios HTTP/1.1" 400
INFO services.notificacao_service: Notificação (e-mail) pedido 1 criado para usuario 2
INFO services.notificacao_service: Notificação (SMS) pedido 1 recebido
INFO services.notificacao_service: Notificação (push) novo pedido 1 recebido pelo sistema
"POST /pedidos HTTP/1.1" 201
"POST /pedidos HTTP/1.1" 403
"POST /pedidos HTTP/1.1" 400
"POST /pedidos HTTP/1.1" 400
"POST /pedidos HTTP/1.1" 400
"POST /pedidos HTTP/1.1" 401
"GET /pedidos HTTP/1.1" 200
"GET /pedidos HTTP/1.1" 403
"GET /pedidos/usuario/2 HTTP/1.1" 200
"GET /pedidos/usuario/1 HTTP/1.1" 403
INFO services.notificacao_service: Pedido 1 aprovado; preparar envio
"PUT /pedidos/1/status HTTP/1.1" 200
"PUT /pedidos/1/status HTTP/1.1" 400
"PUT /pedidos/1/status HTTP/1.1" 403
"GET /relatorios/vendas HTTP/1.1" 200
"GET /relatorios/vendas HTTP/1.1" 403
"POST /admin/query HTTP/1.1" 200
"POST /admin/query HTTP/1.1" 400
WARNING services.admin_service: Banco de dados resetado
"POST /admin/reset-db HTTP/1.1" 200
"POST /admin/query HTTP/1.1" 403
"POST /admin/reset-db HTTP/1.1" 403
```

</details>

#### `ecommerce-api-legacy` — 14 requisições, 3 rotas, nenhuma resposta 5xx

<details>
<summary>Requisições e status</summary>

```
200  POST /api/checkout   (conta nova)
200  POST /api/checkout   (conta existente, senha correta)
401  POST /api/checkout   (conta existente, senha errada)
401  POST /api/checkout   (conta existente, sem senha)
400  POST /api/checkout   (conta nova, sem senha)
400  POST /api/checkout   (cartão recusado)
404  POST /api/checkout   (curso inexistente)
400  POST /api/checkout   (dados incompletos)
400  POST /api/checkout   (cartão numérico)
200  GET /api/admin/financial-report   (com token)
200  DELETE /api/users/2   (com token)
200  GET /api/admin/financial-report   (após exclusão)
403  GET /api/admin/financial-report   (sem token)
403  DELETE /api/users/1   (sem token)
```

</details>

<details>
<summary>Log do servidor</summary>

```
[INFO] Frankenstein LMS rodando na porta 3000...
[INFO] Checkout concluído { userId: 2, courseId: 2, enrollmentId: 2 }
[INFO] Checkout concluído { userId: 2, courseId: 2, enrollmentId: 3 }
[INFO] Usuário removido { userId: 2 }
```

</details>

#### `task-manager-api` — 35 requisições, 22 rotas, nenhuma resposta 5xx

<details>
<summary>Requisições e status</summary>

```
200  GET /
200  GET /health
200  POST /login   (admin)
200  POST /login   (usuário comum)
401  POST /login   (senha errada)
400  POST /login   (sem dados)
401  GET /tasks   (sem token)
401  GET /tasks   (token falso)
200  GET /tasks
403  GET /tasks   (usuário comum)
200  GET /tasks/1
200  GET /tasks/search?q=a
200  GET /tasks/stats
201  POST /tasks
400  POST /tasks   (título curto)
200  PUT /tasks/11
200  DELETE /tasks/11
200  GET /users
403  GET /users   (usuário comum)
200  GET /users/2
403  GET /users/1   (outro usuário)
200  GET /users/2/tasks
201  POST /users
403  POST /users   (role admin sem token)
200  PUT /users/4
200  DELETE /users/4
200  GET /reports/summary
200  GET /reports/user/2
200  GET /categories
201  POST /categories
403  POST /categories   (usuário comum)
200  PUT /categories/5
200  DELETE /categories/5
200  DELETE /categories/1   (com tasks vinculadas)
200  GET /tasks   (após excluir categoria)
```

</details>

<details>
<summary>Log da aplicação</summary>

```
2026-12-16 INFO services.task_service: Task criada: 11 - Tarefa nova
2026-12-16 INFO services.task_service: Task atualizada: 11
2026-12-16 INFO services.task_service: Task deletada: 11
2026-12-16 INFO services.user_service: Usuário criado: 4 - Ana
2026-12-16 INFO services.user_service: Usuário deletado: 4
2026-12-16 INFO services.category_service: Categoria deletada: 5
2026-12-16 INFO services.category_service: Categoria deletada: 1
```

</details>

### Mudanças de comportamento

- Rotas comuns exigem login (`Authorization: Bearer <token>` do `POST /login`) nos projetos 1 e 3; sem credencial, 401. Dono ou papel adequado: 403.
- Projeto 2: o checkout exige a senha de conta existente (401) e não cria mais conta com senha padrão (400).
- Rotas administrativas (`/admin/*` no projeto 1; `/api/admin/financial-report` e `DELETE /api/users/:id` no projeto 2) exigem `X-Admin-Token` igual a `ADMIN_TOKEN`; sem ela, 403.
- No projeto 3, criar ou promover usuário a `admin` ou `manager` exige o mesmo token.
- Senhas, hashes e segredos saíram das respostas; senhas passam a ser gravadas com hash.
- Entradas inválidas que causavam 500 ou corrompiam dados passam a receber 4xx.
- Nos projetos Python, o padrão é debug desligado e bind em `127.0.0.1` (`HOST=0.0.0.0` no projeto 1 e `APP_HOST=0.0.0.0` no projeto 3 para expor).
- Exclusão de produto (1), de usuário (2) e de categoria (3) não deixa mais registros órfãos (mesma resposta de sucesso).
- O projeto 2 passou a exigir Node 20.17 ou superior, por causa da atualização do `sqlite3`.

A lista completa, com a rota, o antes e o depois, está em cada relatório. Alguns detalhes foram decididos na Fase 3 e
aparecem só no resumo final da skill, não no relatório aprovado: no projeto 3, `/tasks/<id>` responde 404 antes de 403
(o dono só é conhecido depois de carregar a task); no projeto 2, o texto de sucesso da exclusão de usuário mudou e o
cartão recusado não cria mais a conta.

### Pendências conhecidas

| Projeto | Pendência |
|---|---|
| Todos | Segredos antigos continuam no histórico do git e devem ser considerados comprometidos (ação fora do código) |
| 1 e 3 | CORS configurável por `CORS_ORIGINS`, mas aberto por padrão (MEDIUM; mudar o padrão quebraria clientes) |
| 1 | Cancelar pedido não devolve estoque (igual ao original; depende de regra de negócio) |
| 2 | Pacotes deprecated transitivos do `sqlite3` (`prebuild-install` etc.): sem alternativa compatível |
| 3 | `NotificationService` segue sem chamador (igual ao original) |

Nenhum finding CRITICAL ou HIGH ficou pendente por motivo de contrato.

### Comportamento em stacks diferentes

- No monólito (projeto 1), a Fase 3 criou a estrutura inteira. No projeto já em camadas (3), preservou as pastas e completou o que faltava.
- No Node/Express, a skill identificou problemas próprios da stack: queda do processo com `card` numérico, pirâmide de callbacks no relatório e pacotes deprecated no lockfile.
- Em Python, a detecção de deprecated apontou `utcnow` e `Query.get` no projeto 3 e informou que não havia ocorrência no projeto 1.
- Sem login no projeto 2, a skill aplicou a prova de senha no checkout em vez de criar um sistema de tokens.
- As fases 1 e 2 levaram de 1,6 a 3,2 minutos; a Fase 3, de 4,2 a 7 minutos.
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

No Git Bash do Windows, o `/refactor-arch` inicial vira um caminho de arquivo: defina `MSYS_NO_PATHCONV=1` antes do
comando (ou use o PowerShell). Sem o argumento, o relatório é salvo como `reports/audit-<pasta-do-projeto>.md`. Ao fim da Fase 2, responda `y`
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
curl http://127.0.0.1:5000/produtos                      # 401: exige login
TOKEN=$(curl -s -X POST -H "Content-Type: application/json" \
     -d '{"email":"joao@email.com","senha":"123456"}' http://127.0.0.1:5000/login | python -c "import sys,json;print(json.load(sys.stdin)['token'])")
curl -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/produtos
curl -X POST -H "X-Admin-Token: teste" -H "Content-Type: application/json" \
     -d '{"sql":"SELECT COUNT(*) AS n FROM produtos"}' http://127.0.0.1:5000/admin/query

# Projeto 2 (outras requisições de exemplo em api.http)
cd ../ecommerce-api-legacy
npm install
ADMIN_TOKEN=teste SEED_USER_PASSWORD=123 npm start
# em outro terminal
curl -X POST -H "Content-Type: application/json"      -d '{"usr":"Ana","eml":"ana@x.com","pwd":"segredo1","c_id":2,"card":"4111222233334444"}' http://localhost:3000/api/checkout
curl -H "X-Admin-Token: teste" http://localhost:3000/api/admin/financial-report

# Projeto 3
cd ../task-manager-api
python -m venv .venv && . .venv/Scripts/activate
pip install -r requirements.txt
ADMIN_TOKEN=teste python seed.py && ADMIN_TOKEN=teste python app.py
# em outro terminal
curl http://127.0.0.1:5000/tasks                          # 401: exige login
TOKEN=$(curl -s -X POST -H "Content-Type: application/json"      -d '{"email":"joao@email.com","password":"1234"}' http://127.0.0.1:5000/login | python -c "import sys,json;print(json.load(sys.stdin)['token'])")
curl -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/tasks
curl -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/reports/summary
```

### Ordem de execução

1. Análise manual dos três projetos
2. Criação da skill no projeto 1
3. Execução no projeto 1, iterando até as três fases passarem
4. Cópia da skill e execução no projeto 2
5. Cópia da skill e execução no projeto 3
6. Verificação final a partir de um clone limpo
