# ARCHITECTURE AUDIT REPORT

Project: task-manager-api
Stack:   Python 3.11.9 + Flask 3.0.0 (Flask-SQLAlchemy 3.1.1)
Files:   15 analyzed | ~1158 lines of code
Date:    2026-12-09

## Project Analysis

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3.11.9 (runtime instalado; sem .python-version)
Framework:     Flask 3.0.0 (requirements.txt pinado; sem lockfile)
Dependencies:  flask 3.0.0, flask-sqlalchemy 3.1.1, flask-cors 4.0.0 (usadas); marshmallow 3.20.1, requests 2.31.0, python-dotenv 1.0.0 (declaradas e nunca importadas)
Domain:        Gerenciador de tarefas: users, tasks, categories, relatórios e login
Architecture:  Camadas nominais: existem models/routes/services/utils, mas as rotas concentram regra, consultas ORM e serialização; services/ e utils/ quase não são usados
Source files:  15 files analyzed (~1158 lines; 4 deles são __init__.py/triviais)
DB tables:     users, tasks, categories (SQLite arquivo tasks.db; create_all no import do app; seed manual em seed.py)
Routes:        22 endpoints
================================
```

## Summary

CRITICAL: 5 | HIGH: 6 | MEDIUM: 5 | LOW: 3

## Findings

### [CRITICAL] Segredos hardcoded no código (AP-02)
File: app.py:13; services/notification_service.py:9-10
Description: `app.config['SECRET_KEY']` recebe um literal em app.py:13, e `NotificationService.__init__` grava literais em `email_user` e `email_password` (credenciais SMTP) nas linhas 9-10. Ambos ficam versionados no repositório.
Impact: quem tem acesso ao código obtém a chave de assinatura e a credencial SMTP; a chave fixa também invalidaria qualquer token assinado com ela.
Recommendation: criar `config.py` lendo `os.environ` (`SECRET_KEY`, `SMTP_*`) e `.env.example` sem segredos reais; sem `SECRET_KEY` definida, gerar chave efêmera por processo. Rotacionar as credenciais já expostas é ação externa ao código.

### [CRITICAL] Senha armazenada com MD5 sem salt (AP-05)
File: models/user.py:27-32; seed.py:19,26,33
Description: `set_password` e `check_password` usam `hashlib.md5(pwd.encode()).hexdigest()`, sem salt nem custo. O seed cria contas (inclusive `admin`) com senhas de 4 caracteres.
Impact: hashes são quebrados em segundos por tabelas arco-íris; vazamento do banco expõe todas as senhas.
Recommendation: usar `werkzeug.security.generate_password_hash`/`check_password_hash`; aceitar hash MD5 legado do `tasks.db` existente na verificação e regravá-lo no formato novo no primeiro login bem-sucedido.

### [CRITICAL] Hash de senha devolvido nas respostas da API (AP-05)
File: models/user.py:16-25; routes/user_routes.py:33,85-86,129,209
Description: `User.to_dict()` inclui `'password': self.password` (linha 21) e é serializado em GET /users/<id>, POST /users, PUT /users/<id> e POST /login (campo `user`).
Impact: qualquer cliente (sem autenticação) recebe o hash de senha de qualquer usuário.
Recommendation: remover `password` do `to_dict` e de qualquer serialização.

### [CRITICAL] Debug ligado com bind público (AP-05)
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)` expõe o debugger interativo Werkzeug em todas as interfaces.
Impact: execução remota de código via console do debugger se alcançável na rede.
Recommendation: `debug` e `host` vindos da configuração (`FLASK_DEBUG`, `HOST`), com padrão `False` e `127.0.0.1`.

### [CRITICAL] God File nas rotas: roteamento, ORM, regra e serialização juntos (AP-03)
File: routes/task_routes.py:1-299; routes/user_routes.py:1-211; routes/report_routes.py:1-223
Description: cada módulo de rotas registra endpoints, faz consultas `Model.query`, aplica validação e regras (atraso, estatísticas, produtividade, cascata de exclusão) e monta o dict de resposta. `report_routes.py` mistura relatórios (12-155) com o CRUD de categorias (157-223). Não existe camada de serviço/controller: `services/` e `utils/` não são usados pelas rotas.
Impact: nada é testável sem HTTP e banco; qualquer regra muda em vários arquivos; blueprint com nome enganoso.
Recommendation: rotas finas (parse/resposta) delegando a `services/` por domínio (task, user, category, report, auth); categorias em seu próprio blueprint, mantendo os mesmos caminhos.

### [HIGH] Autenticação falsa e rotas de dados sem guarda (AP-09)
File: routes/user_routes.py:207-211; routes/task_routes.py:11-299; routes/user_routes.py:10-183; routes/report_routes.py:12-223
Description: o login devolve `'token': 'fake-jwt-token-' + str(user.id)` (linha 210), previsível e nunca verificado. Nenhuma das 20 rotas de dados (tasks, users, reports, categories) checa credencial.
Impact: qualquer pessoa lê, altera e apaga todos os dados sem se autenticar.
Recommendation: token assinado (`itsdangerous`, id + papel + expiração) emitido no login; decorator `require_auth` (Bearer) em todas as rotas exceto `/`, `/health`, `POST /login` e `POST /users`.

### [HIGH] Papel privilegiado e flag `active` aceitos do cliente (AP-09)
File: routes/user_routes.py:52,71-78,119-125
Description: POST /users grava o `role` do corpo (`admin` incluído) e PUT /users/<id> permite alterar `role` e `active` sem qualquer checagem de quem pede.
Impact: escalada de privilégio trivial: qualquer um cria um admin ou promove a si mesmo.
Recommendation: atribuir `admin`/`manager` exige `X-Admin-Token` (ou token de admin no PUT); alterar `role`/`active` de outro usuário exige privilégio.

### [HIGH] Sem autorização por dono ou papel (AP-09)
File: routes/user_routes.py:27-40,92-151,153-183; routes/report_routes.py:103-155; routes/task_routes.py:85-238
Description: recursos de um usuário (`/users/<id>`, `/users/<id>/tasks`, `/reports/user/<id>`, tasks com `user_id`) e dados globais (`/users`, `/tasks`, `/tasks/search`, `/tasks/stats`, `/reports/summary`, escrita de categorias) são acessíveis por qualquer chamador; `user_id` no corpo de POST/PUT /tasks aceita atribuir a qualquer um. `User.is_admin` existe (models/user.py:34-38) mas nunca é usado.
Impact: um usuário comum opera sobre dados de outros e sobre dados compartilhados.
Recommendation: dono ou admin para recursos por usuário; admin (ou `X-Admin-Token`) para listagens gerais, relatórios e escrita de categorias; demais regras em Contract Changes.

### [HIGH] Regra de negócio dentro das rotas e duplicada (AP-06)
File: routes/task_routes.py:11-63,65-83,85-154,156-223,273-299; routes/user_routes.py:42-90,153-183; routes/report_routes.py:12-101,103-155
Description: a regra de "atrasada" (due_date vencida e status fora de done/cancelled) é copiada em task_routes.py:30-39, 71-80, 283-287; user_routes.py:171-180; report_routes.py:33-43, 132-135, enquanto `Task.is_overdue` (models/task.py:50-60) fica sem uso. Handlers longos misturam parse, validação, regra, persistência e resposta: `create_task` (70 linhas), `update_task` (68), `summary_report` (90), `get_tasks` (53). Taxa de conclusão calculada em 3 lugares.
Impact: mudar a regra exige editar 6 pontos, com risco de divergência; nenhum teste unitário possível.
Recommendation: mover regra para `Task.is_overdue` e para services (task, report, user); handlers só orquestram.

### [HIGH] Criação de app e dependências acopladas, com efeito colateral no import (AP-07)
File: app.py:9-16,30-31; seed.py:2; services/notification_service.py:5-10
Description: `app` é criado no nível do módulo, com configuração literal, e `db.create_all()` roda no import (linhas 30-31); `seed.py` importa `app` apenas para obter o contexto. `NotificationService` monta host/porta/credenciais SMTP no próprio construtor e guarda notificações em lista de instância, sem injeção de configuração.
Impact: impossível criar app com configuração de teste; importar o módulo toca o banco; nada é substituível em teste.
Recommendation: application factory `create_app(config=None)` com `config.py`; `app = create_app()` mantido no entry point para o seed; `NotificationService` recebe configuração por parâmetro.

### [HIGH] Exclusão de categoria deixa tasks órfãs, sem integridade referencial (AP-08)
File: routes/report_routes.py:211-223; models/task.py:13-14
Description: `delete_category` apaga a categoria sem tratar as tasks que a referenciam; SQLite não impõe a FK (sem `PRAGMA foreign_keys`) e a relação não tem cascade, então `tasks.category_id` fica apontando para um id inexistente (e `get_tasks` passa a retornar `category_name: null` sem explicação). `delete_user` (user_routes.py:140-151) já remove as tasks e o usuário no mesmo commit: mantido.
Impact: dados inconsistentes e relatórios errados.
Recommendation: na mesma transação, definir `category_id = NULL` nas tasks da categoria antes de apagá-la (comportamento mais seguro, mesmo 200); habilitar `PRAGMA foreign_keys=ON` para SQLite.

### [MEDIUM] Consultas N+1 e contagens repetidas (AP-10)
File: routes/task_routes.py:16,42,51,275-279; routes/user_routes.py:14-22; routes/report_routes.py:19-28,55-56,161-163
Description: `get_tasks` faz `User.query.get` e `Category.query.get` por task; `get_users` usa `len(u.tasks)` (lazy load por usuário); `summary_report` consulta as tasks de cada usuário em laço e faz 9 `count()` separadas (status e prioridade); `get_categories` conta tasks por categoria em laço; `task_stats` faz 4 contagens por status mais `Task.query.all()`.
Impact: número de queries cresce linearmente com os dados.
Recommendation: `joinedload`/join para nome de usuário e categoria; `GROUP BY` para contagens por status, prioridade, usuário e categoria.

### [MEDIUM] Validação ausente, incompleta e duplicada (AP-11)
File: routes/task_routes.py:87,96-100,113,162,166-171,181-184,261,264; routes/user_routes.py:44,102-106,115,124-125; routes/report_routes.py:169-180,196-202; utils/helpers.py:19-23,57-108
Description: `priority` não numérico/nulo causa `TypeError` (500) em create/update (113, 182); `title` não-string quebra `len()` (96, 167); `int(priority)`/`int(user_id)` em /tasks/search levantam `ValueError` sem proteção (261, 264); `update_category` chama `'name' in data` sem checar corpo nulo (196-197); `email`/`password`/`name`/`active` em PUT /users não são tipados (102-125); categoria aceita `color` sem validar (`is_valid_color` existe e não é usado). Validações de task e e-mail estão duplicadas entre rotas e `utils/helpers.py` (`process_task_data`, `validate_email`), com formatos de data divergentes.
Impact: entradas inválidas geram 500 ou dados corrompidos; regras divergem entre criar e atualizar.
Recommendation: módulo único de validação reutilizado por create/update; devolver 400 para os casos que hoje explodem, mantendo status e mensagens das rejeições existentes.

### [MEDIUM] Tratamento de erro disperso e `except:` sem tipo (AP-12)
File: routes/task_routes.py:62,137,151,204,221,236; routes/user_routes.py:87,130,149; routes/report_routes.py:186,207,221; utils/helpers.py:46,49,88; services/notification_service.py:23
Description: cada handler repete `try/except` próprio, vários sem tipo (captura inclusive `KeyboardInterrupt`); `get_tasks` (62-63) engole qualquer erro, inclusive bug de código, como "Erro interno"; não há `errorhandler`, então erros não tratados e 404/405 saem como HTML. Erros são só impressos (`print(str(e))`).
Impact: falhas reais ficam mascaradas e sem log; formato de erro inconsistente.
Recommendation: `except SQLAlchemyError` com rollback em ponto único (service/`db` helper), handlers centrais de erro em JSON (500 sem detalhe), logging no lugar de `print`.

### [MEDIUM] CORS aberto para qualquer origem (AP-12)
File: app.py:15
Description: `CORS(app)` sem origens definidas libera todas as origens para todas as rotas.
Impact: qualquer site pode chamar a API a partir do navegador do usuário, agravado pela ausência de autenticação.
Recommendation: origens vindas de `CORS_ORIGINS`; sem a variável, manter `*` para não quebrar clientes (parcial: decisão de implantação).

### [MEDIUM] APIs deprecated/legadas: `datetime.utcnow` e `Model.query.get` (AP-13)
File: models/task.py:15-16,52; models/user.py:14; models/category.py:11; routes/task_routes.py:31,42,51,67,72,117,122,158,188,195,215,227,285; routes/user_routes.py:29,94,136,155,172; routes/report_routes.py:35,42,45,71,105,133,192,213; services/notification_service.py:35; utils/helpers.py:38; seed.py:66-74
Description: `datetime.utcnow()` é deprecated desde o Python 3.12 (o runtime instalado é 3.11.9, então ainda sem aviso: hoje é legado, e quebra o aviso ao subir de versão); `Model.query.get()` é a API legada do SQLAlchemy 2.0 (Flask-SQLAlchemy 3.1.1 exige SQLAlchemy >= 2.0.16) e emite `LegacyAPIWarning`.
Impact: avisos hoje, risco de remoção futura; ruído nos logs.
Recommendation: `datetime.now(timezone.utc).replace(tzinfo=None)` (datas sem fuso no banco) via helper único; `db.session.get(Model, id)`.

### [LOW] Magic numbers e strings repetidos (AP-14)
File: models/task.py:39,46; routes/task_routes.py:96,99,110,113,167,169,177,182,296; routes/user_routes.py:64,71,115,120; routes/report_routes.py:67,129,151; utils/helpers.py:17,64,75,84,110-116
Description: status válidos, papéis, faixa de prioridade (1-5), tamanho de título (3-200), tamanho mínimo de senha (4) e `* 100` da taxa de conclusão aparecem literais e repetidos; as constantes em `utils/helpers.py:110-116` existem e não são usadas.
Impact: alterar uma regra exige caçar literais.
Recommendation: módulo `utils/constants.py` (ou `models/enums`) com constantes únicas usadas por modelos, services e validação.

### [LOW] Código morto, imports sem uso e nomes fracos (AP-15)
File: app.py:7; routes/task_routes.py:7; routes/user_routes.py:6; routes/report_routes.py:7-8; utils/helpers.py:2-7,9-12,19-55,57-116; models/task.py:3,38-48; models/user.py:34-38; services/notification_service.py:4-48; requirements.txt:4-6
Description: imports nunca usados (`os, sys, json`, `time`, `hashlib`, `format_date`/`calculate_percentage` importados e não chamados, `math`...); funções sem chamador (`format_date`, `validate_email`, `sanitize_string`, `generate_id`, `log_action`, `is_valid_color`, `process_task_data`, `Task.validate_status`, `Task.validate_priority`, `User.is_admin`); `NotificationService` inteira nunca é instanciada nem chamada; `marshmallow`, `requests` e `python-dotenv` estão declaradas em requirements.txt e nunca importadas. Nomes de uma letra (`t`, `u`, `p`, `d`) e `data` genérico espalhados.
Impact: ruído e falsa sensação de cobertura (validação e notificação existem no código mas não rodam).
Recommendation: remover o que não é usado; aproveitar `is_overdue`, `is_admin`, validadores e `NotificationService` somente onde substituírem duplicação; manter apenas dependências usadas (`python-dotenv` passa a carregar `.env`).

### [LOW] `print` no lugar de logging (AP-16)
File: routes/task_routes.py:149,153,219,234; routes/user_routes.py:83,89,147; services/notification_service.py:21,24; utils/helpers.py:39,41; seed.py:93-96
Description: eventos e erros vão para `print`; o "envio" de e-mail tenta SMTP real com credencial fixa e só imprime o resultado.
Impact: sem níveis, formato ou destino configurável; erros de banco se perdem.
Recommendation: módulo `logging` configurado no composition root; `print` do seed (script CLI) pode permanecer.

## Deprecated APIs

- `datetime.utcnow()` — deprecated desde Python 3.12 (instalado: 3.11.9, portanto ainda sem aviso; legado hoje). Ocorrências em models/task.py:15-16,52; models/user.py:14; models/category.py:11; routes/*.py; services/notification_service.py:35; utils/helpers.py:38; seed.py:66-74. Substituto: `datetime.now(timezone.utc)` (com `.replace(tzinfo=None)` porque o banco guarda datas sem fuso).
- `Model.query.get(id)` — API legada desde SQLAlchemy 2.0 (emite `LegacyAPIWarning`). Ocorrências em task_routes.py, user_routes.py, report_routes.py (lista no finding AP-13). Substituto: `db.session.get(Model, id)`.
- Dependências do manifesto: nenhuma marcada como deprecated nas versões pinadas (flask 3.0.0, flask-sqlalchemy 3.1.1, flask-cors 4.0.0 não têm aviso oficial conhecido; sem lockfile para checar o campo).

## Phase 3 Plan

```
task-manager-api/
├── app.py                  # entry point: create_app() + app = create_app() (seed continua importando app, db)
├── config.py               # Config lida de os.environ (SECRET_KEY, DATABASE_URI, ADMIN_TOKEN, CORS_ORIGINS, DEBUG, HOST, PORT)
├── database.py             # db = SQLAlchemy() (mantido)
├── seed.py                 # mantido; usa o novo set_password
├── .env.example
├── requirements.txt        # remove marshmallow e requests (não usadas)
├── README.md               # atualizado (variáveis, token, execução)
├── models/                 # task.py, user.py, category.py: só dados + regras do próprio modelo (is_overdue, to_dict sem password)
├── routes/                 # blueprints finos: task_routes, user_routes, category_routes (novo, extraído de report_routes), report_routes, auth
├── services/               # task_service, user_service, category_service, report_service, auth_service, notification_service (config injetada)
└── utils/                  # constants.py, validators.py, security.py (decorators require_auth/require_admin, tokens), errors.py (handlers JSON), clock.py (now_utc)
```

Principais movimentos: app factory; configuração por ambiente; rotas só parseiam e respondem; regra e consultas vão para services; overdue em `Task.is_overdue`; consultas agregadas com `GROUP BY`/join; autenticação por token assinado e autorização por dono/papel; handlers de erro centrais; `logging`; constantes únicas; remoção de código morto; mesmos caminhos, métodos, status e formato das respostas.

## Contract Changes

1. `password` (hash) removido da resposta de GET /users/<id>, POST /users, PUT /users/<id> e POST /login (campo `user`) — AP-05.
2. Hash de senha passa a ser werkzeug (salt + custo); hashes MD5 já gravados continuam válidos no login e são regravados no novo formato — AP-05.
3. POST /login: o campo `token` deixa de ser `fake-jwt-token-<id>` e passa a ser um token assinado com expiração (mesmo campo, mesma resposta) — AP-09.
4. Autenticação: toda rota exige `Authorization: Bearer <token>`; ausente, inválido, expirado ou de usuário inexistente/inativo: **401**. Ficam públicas apenas `GET /`, `GET /health`, `POST /login` (obter credencial) e `POST /users` (cadastro de conta) — AP-09.
5. Papel privilegiado = `admin` (papel gravado no token assinado) ou header `X-Admin-Token` igual a `ADMIN_TOKEN` (variável ausente, header ausente ou token errado: **403**; comparação em tempo constante) — AP-09.
6. POST /users: `role` `admin` ou `manager` exige `X-Admin-Token`; sem ele: **403** `Acesso negado` (validação de role inválido continua 400 antes) — AP-09.
7. PUT /users/<id>: alterar `role` ou `active` exige privilégio (admin ou `X-Admin-Token`), caso contrário **403** `Acesso negado`; `name`, `email` e `password` só pelo próprio dono ou privilegiado — AP-09.
8. GET /users/<id>, PUT /users/<id>, DELETE /users/<id>, GET /users/<id>/tasks e GET /reports/user/<id>: só o próprio usuário ou privilegiado; outro usuário: **403** `Acesso negado` (a checagem de autenticação vem antes do 404) — AP-09.
9. GET /tasks/<id>, PUT /tasks/<id>, DELETE /tasks/<id>: task com `user_id` só pelo dono ou privilegiado (**403** `Acesso negado`); task sem dono, qualquer usuário autenticado — AP-09.
10. POST /tasks e PUT /tasks/<id> com `user_id` de outro usuário no corpo: só privilegiado, senão **403** `Acesso negado` — AP-09.
11. GET /users, GET /tasks, GET /tasks/search, GET /tasks/stats, GET /reports/summary, POST/PUT/DELETE /categories/...: exigem privilegiado (**403** `Acesso negado` para os demais, que antes tinham acesso). GET /categories exige apenas autenticação — AP-09.
12. Entradas inválidas que antes causavam 500 passam a retornar **400**: `priority` não inteira (`Prioridade deve ser entre 1 e 5`) em POST/PUT /tasks; `title` não texto (`Título inválido`); `priority`/`user_id` não numéricos em /tasks/search (`Prioridade inválida` / `user_id inválido`); PUT /categories sem corpo (`Dados inválidos`); PUT /users com `email`/`password`/`name` não texto (`Email inválido` / `Senha inválida` / `Nome inválido`) e `active` não booleano (`Campo active inválido`) — AP-11.
13. Corpo ausente ou não-JSON passa a retornar **400** `Dados inválidos` (antes, conforme o Flask, 415 ou 400 em HTML) nas rotas que leem corpo — AP-11/AP-12.
14. DELETE /categories/<id>: as tasks da categoria têm `category_id` zerado na mesma transação (resposta 200 inalterada) — AP-08.
15. Erros não tratados e 404/405 passam a responder JSON (`{'error': ...}`) com os mesmos status; 500 nunca expõe a exceção — AP-12.
16. Configuração: `debug` desligado e bind `127.0.0.1` por padrão (`FLASK_DEBUG`/`HOST` para mudar); `SECRET_KEY` e credenciais SMTP vêm do ambiente (sem `SECRET_KEY`, chave efêmera por processo: tokens deixam de valer a cada reinício); CORS segue aberto por padrão, restringível por `CORS_ORIGINS` — AP-02, AP-05, AP-12.

---
Total: 19 findings
