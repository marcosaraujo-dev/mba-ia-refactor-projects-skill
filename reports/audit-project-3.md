# ARCHITECTURE AUDIT REPORT

Project: task-manager-api
Stack:   Python + Flask 3.0.0
Files:   15 analyzed | ~1158 lines of code
Date:    2026-12-02

## Project Analysis

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python (sem versão fixada no projeto; 3.11.9 instalado)
Framework:     Flask 3.0.0 (requirements.txt)
Dependencies:  flask-sqlalchemy 3.1.1, flask-cors 4.0.0; declaradas e nunca importadas: marshmallow, requests, python-dotenv
Domain:        Gerenciador de tarefas: tasks, usuários, categorias, relatórios e login
Architecture:  Camadas nominais: há models/routes/services/utils, mas as rotas concentram validação, regra, consultas e serialização
Source files:  15 files analyzed (~1158 lines), 3 deles __init__ vazios ou triviais
DB tables:     users, tasks, categories (SQLite em arquivo, via SQLAlchemy)
Routes:        22 endpoints
================================
```

## Summary

CRITICAL: 3 | HIGH: 4 | MEDIUM: 6 | LOW: 3

## Findings

### [CRITICAL] Segredos hardcoded no código (AP-02)
File: app.py:11-13; services/notification_service.py:7-10
Description: `SECRET_KEY` e a URI do banco são literais em `app.py`; `NotificationService` traz servidor, conta e `email_password` SMTP fixos.
Impact: Quem lê o repositório obtém a chave de assinatura da aplicação e a credencial de e-mail; trocar exige alterar código.
Recommendation: Módulo `config/` lendo variáveis de ambiente, `SECRET_KEY` aleatória quando ausente, SMTP sem valor padrão de senha e `.env.example` sem segredos. A senha já versionada deve ser revogada pelo dono da conta.

### [CRITICAL] Senhas com MD5 sem salt e hash exposto nas respostas (AP-05)
File: models/user.py:16-25, 27-32; seed.py:19, 26, 33
Description: `set_password` usa `hashlib.md5`; `User.to_dict()` inclui `password`, devolvido por GET/POST/PUT de usuários e pelo login. O seed cria contas (inclusive admin) com senhas de 4 caracteres.
Impact: Qualquer chamador obtém o hash de qualquer usuário e o quebra em segundos.
Recommendation: Hash com `werkzeug.security`, verificação do MD5 legado com regravação no login, remoção de `password` da serialização.

### [CRITICAL] Debugger ligado com bind público (AP-05)
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)`.
Impact: O debugger interativo do Werkzeug fica acessível na rede e permite executar código se o PIN for obtido; erros expõem stack trace.
Recommendation: `debug` e `host` vindos da configuração, com padrão `False` e `127.0.0.1`.

### [HIGH] Regra de negócio, validação e serialização dentro das rotas (AP-06)
File: routes/task_routes.py:11-63, 65-83, 85-154, 156-223, 273-299; routes/user_routes.py:42-90, 92-132, 134-151, 153-183, 185-211
Description: Os handlers fazem parse, validação, cálculo de atraso, montagem de dicionários, cascata de exclusão e persistência. `Task.is_overdue()` existe no model, mas o cálculo é reescrito nas rotas.
Impact: Regras não são testáveis sem HTTP e mudam em vários lugares ao mesmo tempo.
Recommendation: Rotas apenas mapeiam URL; controllers tratam requisição/resposta; services concentram regras; models serializam e calculam atraso.

### [HIGH] Arquivo de relatórios acumula dois domínios, consultas e regras (AP-03)
File: routes/report_routes.py:12-101, 103-155, 157-223
Description: O mesmo módulo registra rotas, consulta o ORM e calcula métricas de relatórios, além de conter o CRUD completo de categorias. Severidade ajustada de CRITICAL para HIGH: é um módulo de 223 linhas em projeto com models já separados.
Impact: Mudanças em categorias e em relatórios colidem; `summary_report` tem cerca de 90 linhas.
Recommendation: Separar rotas, controllers e services de categorias e de relatórios.

### [HIGH] Configuração e criação da aplicação acopladas ao import (AP-07)
File: app.py:9-20, 30-31; services/notification_service.py:5-16
Description: A app é montada e `db.create_all()` roda no import do módulo; não há factory. `NotificationService` fixa a própria configuração e cria o cliente SMTP internamente.
Impact: Não é possível subir a aplicação com outra configuração ou banco em testes sem efeitos colaterais.
Recommendation: `create_app(config)` como composition root, mantendo `app = create_app()` para o seed; configuração injetada no serviço de notificação.

### [HIGH] Login com token falso, rotas sem autorização e papel escolhido pelo cliente (AP-09)
File: routes/user_routes.py:52, 71-78, 119-125, 134-151, 207-211
Description: O token é `'fake-jwt-token-' + id` e nenhuma rota o verifica; `role` é aceito em POST e PUT; qualquer chamador altera senha, status ou exclui qualquer usuário e suas tasks.
Impact: Qualquer pessoa se torna admin, assume contas ou apaga dados.
Recommendation: Token assinado com expiração (`itsdangerous`) e papel privilegiado condicionado a `ADMIN_TOKEN`. Exigir autenticação nas rotas comuns quebraria os clientes atuais: fica como pendência (finding parcial).

### [MEDIUM] Consultas N+1 em listagens e relatórios (AP-10)
File: routes/task_routes.py:16, 41-57; routes/user_routes.py:12-23; routes/report_routes.py:53-68, 159-164
Description: GET /tasks busca usuário e categoria por task; GET /users usa `len(u.tasks)`; o resumo consulta tasks por usuário; GET /categories conta por categoria.
Impact: O número de consultas cresce linearmente com os registros.
Recommendation: `joinedload` para relacionamentos e contagens agregadas com `GROUP BY`.

### [MEDIUM] Validação incompleta, divergente e duplicada (AP-11)
File: routes/task_routes.py:92-144, 166-213, 247-264; routes/user_routes.py:54-72, 102-125, 197-201; routes/report_routes.py:169-182, 196-202; utils/helpers.py:57-108
Description: Tipos não são checados (`priority` ou `title` de tipo errado, `int(priority)` na busca, corpo `null` em PUT de categoria causam 500; senha numérica no login idem). PUT aceita nome vazio de usuário e categoria; `user_id`/`category_id` iguais a 0 ou "" pulam a checagem e são gravados. Criação e atualização repetem regras e `process_task_data` é uma terceira versão não usada.
Impact: Erros 500 para entrada inválida e referências ou valores inválidos no banco.
Recommendation: Validadores únicos por entidade, preservando mensagens e ordem das checagens atuais.

### [MEDIUM] Tratamento de erro repetido e genérico, sem handler central (AP-12)
File: routes/task_routes.py:62-63, 137-138, 151-154, 204-205, 221-223, 236-238; routes/user_routes.py:87-90, 130-132, 149-151; routes/report_routes.py:186-188, 207-209, 221-223; utils/helpers.py:46, 49, 88; services/notification_service.py:23-25
Description: `try/except` copiado em cada handler, vários `except:` sem tipo; a exceção é descartada ou só impressa.
Impact: Falhas ficam sem diagnóstico e o formato do erro depende de cada rota.
Recommendation: Handler central que registra a exceção, faz rollback e devolve as mesmas mensagens atuais por rota.

### [MEDIUM] CORS liberado para qualquer origem (AP-12)
File: app.py:15
Description: `CORS(app)` sem lista de origens.
Impact: Qualquer site pode chamar a API a partir do navegador do usuário, incluindo rotas destrutivas.
Recommendation: Origens configuráveis por `CORS_ORIGINS`; o padrão continua `*` para não quebrar clientes (finding parcial).

### [MEDIUM] Uso de datetime.utcnow, deprecated a partir do Python 3.12 (AP-13)
File: models/task.py:15-16, 52; models/category.py:11; models/user.py:14; routes/task_routes.py:31, 72, 215, 285; routes/report_routes.py:35, 42, 45, 71, 133; routes/user_routes.py:172; seed.py:66-67, 69-70, 74; services/notification_service.py:35; utils/helpers.py:38
Description: `datetime.utcnow()` usado como default de coluna e em comparações.
Impact: Gera `DeprecationWarning` em Python 3.12+ e remoção futura.
Recommendation: Função única `utcnow()` com `datetime.now(timezone.utc).replace(tzinfo=None)`, mantendo o formato gravado.

### [MEDIUM] Query.get, API legada do SQLAlchemy 2.0 (AP-13)
File: routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227; routes/user_routes.py:29, 94, 136, 155; routes/report_routes.py:105, 192, 213
Description: `Model.query.get(id)` em todas as buscas por chave.
Impact: Emite `LegacyAPIWarning` e prende o código ao estilo 1.x.
Recommendation: `db.session.get(Model, id)`.

### [LOW] Status, papéis, limites e cores literais repetidos (AP-14)
File: routes/task_routes.py:96-113, 167-182; routes/user_routes.py:64, 71, 115, 120; routes/report_routes.py:19-28, 129, 180; models/task.py:39, 46; utils/helpers.py:110-116
Description: Listas e limites repetidos nas rotas, embora `utils/helpers.py` declare constantes que ninguém usa.
Impact: Alterar uma regra exige caçar literais.
Recommendation: Módulo único de constantes usado por validadores e services.

### [LOW] Código morto, imports e dependências sem uso, nomes curtos (AP-15)
File: utils/helpers.py:1-7, 9-108; models/task.py:3, 38-60; models/user.py:34-38; routes/task_routes.py:7; routes/user_routes.py:6; routes/report_routes.py:7-8, 24-28; app.py:7; services/notification_service.py:4-48; requirements.txt:4-6
Description: Funções de `helpers` sem chamada (duas apenas importadas), métodos de model não usados, `NotificationService` nunca instanciado, imports ociosos, três dependências nunca importadas, nomes como `p1`, `t`, `u`, `c`.
Impact: Ruído que induz o leitor a achar que há validação e notificação ativas.
Recommendation: Remover o que não tem uso, usar os métodos de model que passam a ter chamada, limpar o manifesto; manter `NotificationService` configurável.

### [LOW] print no lugar de logging (AP-16)
File: routes/task_routes.py:149, 153, 219, 234; routes/user_routes.py:83, 89, 147; services/notification_service.py:21, 24; utils/helpers.py:39, 41
Description: Eventos e erros são escritos com `print`. Os `print` do seed são saída de CLI e não entram.
Impact: Sem nível, origem ou stack trace.
Recommendation: Módulo `logging` com `logger.exception` no handler central.

## Deprecated APIs

- `datetime.utcnow()`: deprecated desde Python 3.12 (ambiente local 3.11.9, ainda sem aviso); substituto `datetime.now(timezone.utc)`. Ocorrências no finding AP-13 correspondente.
- `Model.query.get()`: legado desde SQLAlchemy 2.0 (instalado 2.1.9, trazido por flask-sqlalchemy 3.1.1; não há lockfile); substituto `db.session.get()`.
- `Model.query...`: estilo legado, sem aviso de remoção; a Fase 3 concentra o acesso nos models/services e troca apenas `Query.get`.

## Phase 3 Plan

```
task-manager-api/
├── app.py                  # create_app() e app = create_app()
├── config/settings.py      # ambiente
├── database.py
├── seed.py
├── .env.example
├── models/                 # user, task, category
├── routes/                 # task, user, report, category, system (só mapeamento)
├── controllers/            # task, user, auth, report, category
├── services/               # task, user, auth, report, category, notification
├── middlewares/            # error_handler, admin_token
└── utils/                  # constants, validators, errors, clock
```

Movimentos: regras saem de `routes/` para `services/`; validação vai para `utils/validators.py`; categorias saem de `report_routes.py`; `utils/helpers.py` é substituído; erros centralizados; consultas agregadas no lugar dos laços.

## Contract Changes

Nenhuma rota é removida ou renomeada.

| Rota | Antes | Depois | Finding |
|---|---|---|---|
| GET /users/<id>, POST /users, PUT /users/<id>, POST /login | resposta do usuário inclui `password` | campo removido | AP-05 |
| POST /users, PUT /users/<id> | `role` `admin` ou `manager` aceito de qualquer cliente | exige header `X-Admin-Token` igual a `ADMIN_TOKEN`; sem variável, header ou com valor errado: 403 `{"error": "Acesso negado"}`. `role` `user` não muda | AP-09 |
| POST /login | `token` = `fake-jwt-token-<id>` | mesmo campo, com token assinado e com expiração; nenhuma rota passa a exigi-lo | AP-09 |
| POST /tasks, PUT /tasks/<id> | `title`, `description`, `priority` ou `tags` de tipo inválido: 500 (prioridade fracionária era gravada) | 400 com a mensagem do campo | AP-11 |
| POST /tasks, PUT /tasks/<id> | `user_id`/`category_id` igual a 0, "", false ou estrutura vazia era gravado ou causava 500; objeto/lista causava 500 | 404 com a mensagem atual de não encontrado; `null` continua desassociando | AP-11 |
| GET /tasks/search | `priority` ou `user_id` não numérico: 500 | 400 | AP-11 |
| POST /users, PUT /users/<id> | `name`, `email`, `password` ou `active` de tipo inválido: 500; PUT com nome vazio era aceito e nome `null` dava 500 | 400 | AP-11 |
| POST /login | `email` ou `password` de tipo inválido: 500 ou 401 | 401 `Credenciais inválidas` | AP-11 |
| POST /categories, PUT /categories/<id> | `name`, `description` ou `color` de tipo inválido: 500; PUT com corpo `null` ou nome `null`: 500; nome vazio era aceito | 400 | AP-11 |
| Rotas com corpo JSON | corpo que não é objeto e causava 500 | 400 `Dados inválidos` | AP-11 |
| Qualquer rota | exceção não tratada mostrava a página do debugger | 500 `{"error": "Erro interno"}` | AP-12 |
| Execução (`python app.py`) | debug ligado, bind em 0.0.0.0 | padrão sem debug em 127.0.0.1; `FLASK_DEBUG` e `HOST` permitem alterar | AP-05 |

Compatibilidade: bancos existentes com hash MD5 continuam autenticando e são regravados no primeiro login.

Pendências previstas: autenticação nas rotas comuns (AP-09), CORS com origens restritas por padrão (AP-12), senhas curtas do seed e mínimo de 4 caracteres (AP-05), revogação da senha SMTP já versionada (AP-02), paginação das listagens.

---
Total: 16 findings
