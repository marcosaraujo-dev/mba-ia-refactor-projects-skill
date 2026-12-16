# ARCHITECTURE AUDIT REPORT

Project: task-manager-api
Stack:   Python 3.11.9 + Flask 3.0.0 (Flask-SQLAlchemy 3.1.1, SQLite)
Files:   15 analyzed | ~1158 lines of code
Date:    2026-12-16

## Project Analysis

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3.11.9 (runtime local; sem arquivo de versão no projeto)
Framework:     Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 + Flask-CORS 4.0.0 (versões fixadas em requirements.txt; não há lockfile)
Dependencies:  flask, flask-sqlalchemy, flask-cors em uso; marshmallow, requests e python-dotenv declaradas e nunca importadas
Domain:        API REST de gerenciamento de tarefas: usuários, tarefas (status, prioridade, prazo, tags), categorias, relatórios e login
Architecture:  Camadas nominais — existem models/, routes/, services/ e utils/, mas as rotas concentram regra, consulta ORM e serialização; services/ e utils/ não são usados
Source files:  15 files analyzed (~1158 lines); 3 são __init__.py triviais de 1 linha
DB tables:     categories, tasks, users (SQLite em arquivo, sqlite:///tasks.db; schema criado por db.create_all() no import de app.py; seed em seed.py)
Routes:        22 endpoints
================================
```

## Summary

CRITICAL: 5 | HIGH: 6 | MEDIUM: 6 | LOW: 3

## Findings

### [CRITICAL] Segredos hardcoded no código (AP-02)
File: app.py:13; services/notification_service.py:9-10
Description: `app.config['SECRET_KEY']` recebe um literal fixo (app.py:13) e `NotificationService.__init__` grava usuário e senha SMTP em atributos (`email_user`, `email_password`) com literais (services/notification_service.py:9-10). Os valores estão versionados.
Impact: Qualquer pessoa com acesso ao repositório conhece a chave de sessão/assinatura e a credencial de e-mail; trocar o segredo exige novo commit.
Recommendation: Ler `SECRET_KEY`, `EMAIL_USER` e `EMAIL_PASSWORD` de variáveis de ambiente via `config.py`, com `.env.example` sem valores reais. Sem `SECRET_KEY` no ambiente, gerar chave aleatória por boot. Rotacionar os segredos já versionados é ação externa ao código.

### [CRITICAL] Senhas com MD5 sem salt (AP-05)
File: models/user.py:27-32; seed.py:19,26,33
Description: `set_password` e `check_password` usam `hashlib.md5(pwd.encode()).hexdigest()` (models/user.py:29,32), sem salt e sem custo. O seed grava senhas de 4 caracteres ('1234', 'abcd', 'pass') pelo mesmo caminho.
Impact: Hashes MD5 são quebrados em segundos por tabela ou força bruta; vazar `tasks.db` equivale a vazar as senhas.
Recommendation: Usar `werkzeug.security.generate_password_hash` / `check_password_hash`. Manter compatibilidade com hashes MD5 já gravados: o login que aceita o hash legado regrava o hash novo (upgrade transparente).

### [CRITICAL] Hash da senha devolvido nas respostas da API (AP-05)
File: models/user.py:16-25; routes/user_routes.py:33,85,129,209
Description: `User.to_dict()` inclui `'password': self.password` (models/user.py:21). Esse dicionário é a resposta de GET /users/<id> (user_routes.py:33), POST /users (:85), PUT /users/<id> (:129) e POST /login (:209).
Impact: O hash MD5 de qualquer usuário é exposto a quem consultar a API, o que, somado à ausência de autenticação, permite recuperar senhas.
Recommendation: Remover `password` de `to_dict()` e de qualquer resposta; serialização de usuário em função única que nunca inclui credencial.

### [CRITICAL] Modo debug ligado com bind público (AP-05)
File: app.py:34
Description: `app.run(debug=True, host='0.0.0.0', port=5000)` expõe o debugger interativo do Werkzeug em todas as interfaces.
Impact: Execução remota de código pelo console do debugger e vazamento de stack traces.
Recommendation: `debug` e `host` vindos de configuração/ambiente (`FLASK_DEBUG`, `APP_HOST`, `APP_PORT`), padrão `False` e `127.0.0.1`.

### [CRITICAL] God files em routes/: rota, ORM, regra e serialização no mesmo módulo (AP-03)
File: routes/report_routes.py:12-223; routes/task_routes.py:11-299; routes/user_routes.py:10-211
Description: Cada módulo declara rotas, executa consultas ORM, aplica regras (validação, atraso, taxa de conclusão) e monta o JSON de saída. `report_routes.py` ainda acumula dois domínios: relatórios (:12-155) e CRUD de categorias (:157-223), apesar do nome. `services/` e `utils/` existem mas nenhuma rota os usa.
Impact: Não há como testar regra sem subir HTTP; mudar uma regra exige editar vários handlers; domínios misturados no mesmo blueprint.
Recommendation: Rotas finas por domínio (tasks, users, categories, reports) que delegam a services; consultas em repositories/services; serialização e validação em módulos próprios; mover o CRUD de categorias para `category_routes.py`.

### [HIGH] Token de login falso e previsível (AP-09)
File: routes/user_routes.py:207-211
Description: O login devolve `'token': 'fake-jwt-token-' + str(user.id)`. O valor é derivável do id e nenhuma rota o verifica.
Impact: Qualquer cliente forja o "token" de qualquer usuário; o login não produz credencial utilizável.
Recommendation: Emitir token assinado (itsdangerous, já embutido no Flask) com `user_id`, `role` e expiração, assinado com `SECRET_KEY`; verificar a assinatura e o prazo em um decorator de autenticação.

### [HIGH] Rotas de dados sem autenticação nem checagem de dono (AP-09)
File: routes/task_routes.py:11,65,85,156,225,240,273; routes/user_routes.py:10,27,92,134,153; routes/report_routes.py:12,103,157,167,190,211
Description: Nenhum handler verifica identidade. Qualquer cliente lista todos os usuários e e-mails, lê relatórios, altera ou apaga tarefas e usuários de terceiros (DELETE /users/<id> apaga o usuário e todas as suas tarefas, user_routes.py:140-146) e cria/edita/apaga categorias.
Impact: Leitura e destruição de dados por qualquer pessoa com acesso de rede.
Recommendation: Autenticação por `Authorization: Bearer` em todas as rotas exceto raiz, health, login e cadastro; dono-ou-privilegiado nos recursos por usuário; papel privilegiado nas rotas sobre dados de todos e em escrita de categorias (ver Contract Changes).

### [HIGH] Papel e status de conta aceitos do cliente (AP-09)
File: routes/user_routes.py:52,71-78,119-125
Description: POST /users aceita `role` do corpo e grava `admin` ou `manager` (:52,71-78); PUT /users/<id> altera `role` e `active` sem qualquer checagem (:119-125).
Impact: Qualquer pessoa se cadastra como admin ou promove/reativa contas.
Recommendation: Atribuir papel diferente de `user` exige `X-Admin-Token`; alterar `active` exige papel privilegiado ou `X-Admin-Token`.

### [HIGH] Regra de negócio dentro dos handlers de rota (AP-06)
File: routes/task_routes.py:30-39,71-80,85-154,156-223,283-287,296; routes/report_routes.py:12-101,132-135; routes/user_routes.py:171-180
Description: A regra de "atrasada" (prazo vencido e status diferente de done/cancelled) está copiada em seis pontos, enquanto `Task.is_overdue()` (models/task.py:50-60) existe e nunca é chamado. Validação de título/status/prioridade, transições, cálculo de taxa de conclusão e agregações estão em handlers de 60 a 90 linhas (`summary_report` 12-101, `create_task` 85-154, `update_task` 156-223) que misturam parse, validação, regra, persistência e resposta.
Impact: Regras divergem entre pontos, não são testáveis isoladamente e cada mudança tem de ser replicada manualmente.
Recommendation: Regra de atraso e de taxa de conclusão no model/service (uma implementação); validação em validators; handlers só parseiam, chamam o service e respondem.

### [HIGH] Aplicação sem factory, configuração fixa e sem injeção de dependência (AP-07)
File: app.py:9-31; routes/task_routes.py:3-5; routes/user_routes.py:3-4; routes/report_routes.py:3-5
Description: `app` é criado no import, com URI do banco, chave e CORS no código; `db.create_all()` roda no import (app.py:30-31). As rotas acessam `Model.query` diretamente, sem camada intermediária substituível em teste; não há testes no projeto.
Impact: Impossível instanciar a aplicação com outra configuração (teste, produção); efeitos colaterais ao importar `app`.
Recommendation: Application factory `create_app(config)` com config lida do ambiente; blueprints registrados na factory; services recebendo a sessão/dependências; `app = create_app()` mantido em app.py para o seed continuar funcionando.

### [HIGH] Integridade referencial não imposta e escrita sem proteção (AP-08)
File: app.py:11; routes/report_routes.py:211-223; routes/user_routes.py:67-69,109-112
Description: SQLite não tem `PRAGMA foreign_keys=ON` em nenhuma camada, então as FKs de `tasks.user_id` e `tasks.category_id` (models/task.py:13-14) não são impostas. DELETE /categories/<id> remove a categoria sem tratar as tarefas que a referenciam (report_routes.py:217-220), deixando `category_id` órfão. A unicidade de e-mail é verificada com SELECT antes do INSERT/UPDATE (user_routes.py:67-69,109-112), sem tratar a violação da constraint única na corrida.
Impact: Referências órfãs; duas requisições simultâneas passam pela checagem e a segunda termina em 500.
Recommendation: Listener de conexão que ativa `PRAGMA foreign_keys=ON`; excluir categoria zerando `category_id` das tarefas na mesma transação; tratar `IntegrityError` de e-mail duplicado devolvendo 409 'Email já cadastrado'.

### [MEDIUM] Queries N+1 (AP-10)
File: routes/task_routes.py:16,42,51; routes/report_routes.py:15-28,55-56,161-163; routes/user_routes.py:14,22
Description: GET /tasks faz `User.query.get` e `Category.query.get` por tarefa (task_routes.py:42,51: 2N+1 consultas). `summary_report` consulta as tarefas de cada usuário dentro do laço (report_routes.py:55-56) e faz 14 contagens separadas que cabem em `GROUP BY` (:15-28). GET /categories conta tarefas por categoria no laço (:163). GET /users lê `len(u.tasks)` (relação lazy) por usuário (user_routes.py:22).
Impact: Número de consultas cresce linearmente com os dados.
Recommendation: Joins/eager loading e agregações com `GROUP BY` (contagem por status, prioridade, usuário e categoria em uma consulta cada).

### [MEDIUM] Validação ausente, incompleta e duplicada (AP-11)
File: routes/task_routes.py:96-114,166-184,260-264; routes/user_routes.py:64,115,125; routes/report_routes.py:169-180,196-202
Description: Tipos não são checados: `priority < 1` com string levanta TypeError (task_routes.py:113,182) e `len(title)` com número também (:96,167); `int(priority)` e `int(user_id)` na busca estouram ValueError (:261,264); `len(password)` com não-string (user_routes.py:64,115); PUT /categories usa `'name' in data` sem checar `data` nulo (report_routes.py:196-197); cadastro de categoria não valida tamanho de nome nem cor; `active` é gravado como veio (user_routes.py:125). As regras de título/prioridade são copiadas entre criar e atualizar com pequenas divergências, e o regex de e-mail está duplicado (user_routes.py:61,106; utils/helpers.py:21).
Impact: Entradas malformadas causam 500 sem corpo JSON; regra diverge entre criar e atualizar.
Recommendation: Validators únicos por entidade (compartilhados por criar e atualizar), checando presença, tipo e faixa; entrada inválida responde 400 com a mensagem original quando existia.

### [MEDIUM] Tratamento de erro disperso e genérico (AP-12)
File: routes/task_routes.py:62,137,151,204,221,236; routes/report_routes.py:186,207,221; routes/user_routes.py:87,130,149; utils/helpers.py:46,49,88
Description: Cada handler repete `try/except` com `except:` sem tipo (que captura até KeyboardInterrupt) ou `except Exception`; GET /tasks engole qualquer erro em 'Erro interno' (task_routes.py:13,62-63). Não há handler de erro central; erros do framework (404/405/500) saem em HTML.
Impact: Falhas reais ficam mascaradas e sem log; respostas de erro inconsistentes.
Recommendation: Handlers centrais (`errorhandler`) para `HTTPException`, `IntegrityError` e `Exception`, devolvendo JSON `{"error": ...}`; handlers de rota sem try/except genérico; `rollback` no service.

### [MEDIUM] CORS aberto para qualquer origem (AP-12)
File: app.py:15
Description: `CORS(app)` sem origens definidas libera todas as origens para toda a API.
Impact: Qualquer site pode consumir a API a partir do navegador do usuário.
Recommendation: Origens lidas de `CORS_ORIGINS`. Mantido como parcial: o padrão permanece `*` para não quebrar clientes atuais; produção deve definir a lista.

### [MEDIUM] `Model.query.get` legado no SQLAlchemy 2.0 (AP-13)
File: routes/task_routes.py:42,51,67,117,122,158,188,195,227; routes/user_routes.py:29,94,136,155; routes/report_routes.py:105,192,213
Description: `Model.query.get(id)` é API legada desde o SQLAlchemy 2.0 (Flask-SQLAlchemy 3.1.1 exige SQLAlchemy >= 2.0.16) e emite `LegacyAPIWarning`.
Impact: Funciona hoje; é caminho de remoção em versões futuras.
Recommendation: `db.session.get(Model, id)`.

### [MEDIUM] `datetime.utcnow()` obsoleto (AP-13)
File: models/category.py:11; models/task.py:15-16,52; models/user.py:14; routes/task_routes.py:31,72,215,285; routes/report_routes.py:35,42,45,71,133; routes/user_routes.py:172; services/notification_service.py:35; utils/helpers.py:38; seed.py:66-74
Description: `datetime.utcnow()` está deprecated desde o Python 3.12. No runtime detectado (3.11.9) não emite aviso; é legado/desatualizado aqui e passa a deprecated ao subir para 3.12+.
Impact: Aviso de depreciação e risco de remoção em versões futuras do Python.
Recommendation: Função única `utcnow()` em `utils/` baseada em `datetime.now(timezone.utc).replace(tzinfo=None)` (o banco guarda datas sem fuso), usada em models, services e seed.

### [LOW] Magic numbers e strings repetidos (AP-14)
File: models/task.py:39,46; routes/task_routes.py:96,99,110,113,167,169,177,182,296; routes/user_routes.py:64,71,115,120; routes/report_routes.py:45,67,129,151,180; utils/helpers.py:17,64,75,84,110-116
Description: Limites de título (3 e 200), prioridade (1 a 5), senha (4), lista de status e de papéis, `'#000000'`, janela de 7 dias, limite de alta prioridade (<= 2) e multiplicador 100 de percentual aparecem como literais repetidos. Constantes existem em utils/helpers.py:110-116 mas não são usadas.
Impact: Mudar um limite exige caçar cada ocorrência; risco de divergência.
Recommendation: Módulo `constants.py` (status, papéis, limites, prioridade alta, janela) usado por models, validators e services.

### [LOW] Código morto, imports sem uso e nomes ruins (AP-15)
File: utils/helpers.py:3-7,9-108; services/notification_service.py:4-48; models/task.py:3,38-48,50-60; models/user.py:34-38; app.py:7; routes/task_routes.py:7; routes/report_routes.py:7-8; routes/user_routes.py:6; requirements.txt:4-6
Description: Nunca usados (busca por chamadas no projeto): `NotificationService` inteira (nenhum import), `process_task_data`, `format_date` e `calculate_percentage` (importadas em report_routes.py:7 e não chamadas), `validate_email`, `sanitize_string`, `generate_id`, `log_action`, `parse_date` (só via `process_task_data`), `is_valid_color`, `Task.validate_status/validate_priority/is_overdue`, `User.is_admin`. Imports sem uso: `os, sys, json` (app.py:7), `json, os, sys, time` (task_routes.py:7), `json` (report_routes.py:8), `hashlib, json` (user_routes.py:6), `os, json, sys, math, hashlib` (helpers.py:3-7), `json` (task.py:3). Dependências declaradas e nunca importadas: marshmallow, requests, python-dotenv (requirements.txt:4-6). Nomes de uma letra ou abreviados (`t`, `u`, `p1..p5`, `cat`, `td`, `d`).
Impact: Ruído que esconde o que é real e duas implementações da mesma regra (helpers vs rotas).
Recommendation: Aproveitar o que é regra (atraso, validação, data) movendo para as camadas corretas; remover o restante e os imports; tirar do requirements.txt o que não é importado, ou usar `python-dotenv` se for carregar `.env`; nomes descritivos.

### [LOW] `print` no lugar de logging (AP-16)
File: routes/task_routes.py:149,153,219,234; routes/user_routes.py:83,89,147; services/notification_service.py:21,24; utils/helpers.py:39,41
Description: Eventos e erros são registrados com `print`, sem nível nem formato; os `print` de seed.py:93-96 são saída de script de linha de comando e ficam como estão.
Impact: Sem nível, timestamp ou destino configurável; erros reais se perdem na saída padrão.
Recommendation: Módulo `logging` com logger por módulo configurado na factory.

## Deprecated APIs

- `datetime.utcnow()` — deprecated desde o Python 3.12 (runtime local 3.11.9: legado, sem aviso hoje); 22 linhas em 9 arquivos (ver finding de `utcnow`). Substituto: `datetime.now(timezone.utc)` com `.replace(tzinfo=None)`, pois as colunas são `DateTime` sem fuso.
- `Model.query.get(id)` — legado desde o SQLAlchemy 2.0 (há `LegacyAPIWarning`); 16 ocorrências em 3 arquivos de rotas (ver finding de `query.get`). Substituto: `db.session.get(Model, id)`.
- Verificado e sem ocorrência: `before_first_request`, `FLASK_ENV`, `flask.json.JSONEncoder`, `asyncio.get_event_loop`, `imp`/`distutils`. Flask, Flask-SQLAlchemy e Flask-CORS nas versões fixadas não estão marcados como deprecated.

## Phase 3 Plan

```
task-manager-api/
├── app.py                      # app = create_app(); __main__ lê host/porta/debug da config
├── config.py                   # Config lida do ambiente (SECRET_KEY, DATABASE_URI, ADMIN_TOKEN, CORS_ORIGINS, e-mail)
├── constants.py                # status, papéis, limites, prioridade alta, janela de 7 dias
├── database.py                 # db = SQLAlchemy() + listener PRAGMA foreign_keys=ON
├── seed.py                     # mantido; mesmos dados e credenciais
├── .env.example                # nomes das variáveis, sem segredos reais
├── models/                     # user.py, task.py, category.py (to_dict sem senha; is_overdue único; hash werkzeug)
├── validators/                 # task_validator.py, user_validator.py, category_validator.py (criar e atualizar compartilham regras)
├── services/                   # task_service.py, user_service.py, category_service.py, report_service.py, auth_service.py, notification_service.py (credenciais do ambiente)
├── routes/                     # task_routes.py, user_routes.py, category_routes.py (extraído de report_routes), report_routes.py — finas
├── middleware/                 # auth.py (Bearer, dono/privilegiado, X-Admin-Token), errors.py (handlers centrais)
└── utils/                      # clock.py (utcnow único), logging config; helpers.py reduzido ao que for usado
```

Principais movimentos: factory + config por ambiente; services concentram regra e consulta (agregações com GROUP BY e eager loading); validators únicos; autenticação por token assinado e autorização por dono/papel; PRAGMA de FK e exclusão de categoria transacional; handlers de erro centrais com JSON; `logging` no lugar de `print`; remoção do código morto e das dependências não usadas. Rotas, métodos, status e formato das respostas preservados, salvo `Contract Changes`.

## Contract Changes

Decisão sobre papéis (negócio): "privilegiado" = papel `admin` ou `manager` gravado no token assinado.

1. POST /login, GET /users/<id>, POST /users, PUT /users/<id> — antes: resposta com campo `password` (hash MD5); depois: campo removido (CRITICAL: hash exposto; exceção 1).
2. POST /login — antes: `token` = `fake-jwt-token-<id>`; depois: token assinado com expiração, a ser enviado em `Authorization: Bearer <token>` (HIGH: token falso). Status e demais campos iguais.
3. Armazenamento de senha — antes: MD5; depois: hash com salt. Contas existentes continuam logando: o hash MD5 legado é aceito e regravado no primeiro login bem-sucedido (CRITICAL: MD5). Sem mudança de resposta.
4. Autenticação (exceção 7) — todas as rotas exigem `Authorization: Bearer <token>` e respondem 401 (`Autenticação necessária` / `Token inválido ou expirado`) quando ausente, inválido ou expirado. Ficam públicas: GET /, GET /health, POST /login, POST /users (cadastro de conta) (HIGH: rotas sem autenticação).
5. Autorização por dono (exceção 8), 403 `Acesso negado` para outro usuário não privilegiado; recurso inexistente continua 404 antes da checagem de dono:
   - GET/PUT/DELETE /users/<id>, GET /users/<id>/tasks, GET /reports/user/<id>: só o próprio usuário ou privilegiado.
   - GET/PUT/DELETE /tasks/<id>: dono da tarefa (`user_id`) ou privilegiado; tarefa sem dono: só privilegiado.
   - POST /tasks e PUT /tasks/<id>: `user_id` diferente do usuário autenticado só por privilegiado.
   - GET /tasks/search com `user_id` igual ao próprio usuário: permitido; sem `user_id` ou com `user_id` de outro: só privilegiado.
6. Autorização por papel (exceção 8), 403 `Acesso negado` para não privilegiado: GET /users, GET /tasks, GET /tasks/stats, GET /reports/summary, POST/PUT/DELETE /categories. GET /categories exige apenas autenticação (HIGH: ausência de autorização).
7. Papel privilegiado pelo cliente (exceção 3) — POST /users com `role` diferente de `user` e PUT /users/<id> com `role` exigem `X-Admin-Token` válido (variável `ADMIN_TOKEN`); ausente, errado ou sem a variável configurada: 403 `Acesso negado`. PUT /users/<id> com `active` exige privilegiado ou `X-Admin-Token`. Antes: aceito de qualquer cliente (HIGH: papel do cliente).
8. Entradas inválidas que antes davam 500 passam a 400 (exceção 4), reusando a mensagem existente quando havia: prioridade/título/senha de tipo errado em POST/PUT /tasks e /users (`Prioridade deve ser entre 1 e 5`, `Título muito curto`, `Senha deve ter no mínimo 4 caracteres`/`Senha muito curta`); `priority` ou `user_id` não numéricos em GET /tasks/search (`Prioridade inválida`, `Usuário inválido`); corpo ausente em PUT /categories/<id> (`Dados inválidos`); e-mail duplicado em corrida: 409 `Email já cadastrado` (MEDIUM: validação; HIGH: unicidade).
9. DELETE /categories/<id> — antes: tarefas mantinham `category_id` órfão; depois: `category_id` das tarefas vira `null` na mesma transação. Status 200 e mensagem iguais. Decisão de negócio sem resposta no código: aplicado o comportamento mais seguro que preserva o status de sucesso (HIGH: integridade).
10. Configuração operacional (não é rota): `python app.py` passa a escutar em 127.0.0.1 com debug desligado por padrão (`APP_HOST`, `FLASK_DEBUG` para alterar); `SECRET_KEY` vem do ambiente e, se ausente, é gerada por boot (tokens não sobrevivem a reinício); `ADMIN_TOKEN` ausente deixa as operações com `X-Admin-Token` sempre em 403 (CRITICAL: segredos e debug).

---
Total: 20 findings
