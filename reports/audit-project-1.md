# ARCHITECTURE AUDIT REPORT

Project: code-smells-project
Stack:   Python + Flask 3.1.1 (flask-cors 5.0.1)
Files:   4 analyzed | ~780 lines of code
Date:    2026-12-09

## Project Analysis

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python (sem arquivo de versão; usa apenas stdlib + Flask)
Framework:     Flask 3.1.1 (requirements.txt, versão fixa, sem lockfile)
Dependencies:  flask==3.1.1, flask-cors==5.0.1 (ambas importadas); sqlite3 (stdlib)
Domain:        API de e-commerce: produtos, usuários, pedidos/itens e relatório de vendas
Architecture:  Camadas nominais — controllers.py e models.py existem, mas models.py mistura SQL, regra de negócio e serialização; app.py mistura rotas, SQL administrativo e composição; database.py mistura conexão global, schema e seed
Source files:  4 files analyzed (~780 lines)
DB tables:     produtos, usuarios, pedidos, itens_pedido (SQLite em arquivo loja.db, schema e seed criados em database.py)
Routes:        19 endpoints
================================
```

## Summary

CRITICAL: 5 | HIGH: 4 | MEDIUM: 4 | LOW: 3

## Findings

### [CRITICAL] SQL Injection em praticamente todas as consultas, e endpoint que executa SQL do cliente (AP-01)
File: models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155, 157-161, 163-166, 174, 188, 192, 220, 224, 279-281, 289-299; app.py:61-69
Description: Todas as queries são montadas por concatenação de strings com valores vindos do cliente (nome, descricao, categoria, email, senha, status, termo de busca `q`, `categoria`, ids de itens). `login_usuario` concatena email e senha no WHERE, permitindo bypass de login. `buscar_produtos` concatena `termo` e `categoria` no LIKE/WHERE. `executar_query` em `/admin/query` passa `dados.get("sql")` direto para `cursor.execute`.
Impact: Leitura, alteração e destruição arbitrária do banco, bypass de autenticação (`' OR '1'='1`) e execução de qualquer SQL por qualquer cliente.
Recommendation: Placeholders `?` com tupla em todas as queries; `/admin/query` passa a aceitar somente leitura (SELECT) em conexão `query_only`, protegido por `X-Admin-Token` (ver AP-04).

### [CRITICAL] Segredo hardcoded e repetido na resposta (AP-02)
File: app.py:7; controllers.py:289
Description: `app.config["SECRET_KEY"]` recebe um literal no código-fonte e o mesmo valor é devolvido no JSON de `/health` (chave `secret_key`).
Impact: Qualquer pessoa com acesso ao repositório ou a `/health` conhece o segredo usado para assinar dados de sessão/tokens.
Recommendation: Ler `SECRET_KEY` de variável de ambiente (`config.py`), sem valor padrão fixo; remover o campo da resposta de `/health`. Rotacionar o segredo já versionado é ação externa ao código.

### [CRITICAL] God File: models.py e app.py concentram várias responsabilidades (AP-03)
File: models.py:1-314; app.py:32-78; database.py:7-86
Description: `models.py` reúne quatro domínios (produtos, usuários, pedidos, relatório) com SQL, regra de negócio (total do pedido, estoque, desconto progressivo em 256-262) e serialização manual. `app.py` registra rotas, define handlers inline e executa SQL administrativo diretamente (47-78). `database.py` faz conexão global, DDL e seed na mesma função `get_db`.
Impact: Impossível testar ou evoluir um domínio sem tocar nos outros; regras e SQL acoplados; alto risco de regressão.
Recommendation: Separar em `config`, `database` (conexão + schema/seed), `models/` por entidade (apenas acesso a dados), `services/` (regras), `controllers/` finos, `routes/` (blueprints) e `middlewares/` (auth e erros), com `create_app()` como composition root.

### [CRITICAL] Endpoints administrativos destrutivos e de execução arbitrária sem autenticação (AP-04)
File: app.py:47-57, 59-78
Description: `POST /admin/reset-db` apaga todas as tabelas e `POST /admin/query` executa SQL arbitrário; nenhum dos dois verifica identidade.
Impact: Qualquer cliente de rede apaga ou exfiltra o banco inteiro.
Recommendation: Manter as rotas, desabilitadas por padrão e exigindo `X-Admin-Token` igual a `ADMIN_TOKEN` (comparação em tempo constante); sempre 403 caso contrário. `/admin/query` só aceita leitura.

### [CRITICAL] Credenciais e configuração interna mal protegidas (AP-05)
File: database.py:75-83; models.py:83, 99, 105-120, 122-131; controllers.py:284-289; app.py:8, 88
Description: Senhas são gravadas e comparadas em texto puro (seeds `admin123` etc. em database.py:76-78; `criar_usuario` e `login_usuario`). `get_todos_usuarios` e `get_usuario_por_id` devolvem o campo `senha` (models.py:83, 99). `/health` devolve `secret_key`, `debug` e `db_path`. `DEBUG=True` e `app.run(host="0.0.0.0", debug=True)` expõem o debugger interativo na rede.
Impact: Vazamento de todas as senhas por `GET /usuarios`; execução remota de código pelo debugger do Werkzeug; comprometimento de contas.
Recommendation: Hash com `werkzeug.security` (migrando linhas em texto puro na inicialização), remover `senha`, `secret_key`, `debug` e `db_path` das respostas, `debug` e `host` vindos da configuração com padrão `False` e `127.0.0.1`.

### [HIGH] Regra de negócio e efeitos colaterais em controllers e na camada de dados (AP-06)
File: controllers.py:24-62, 64-96, 188-220, 237-255; models.py:133-169, 235-273
Description: Controllers validam, aplicam política e disparam "notificações" (e-mail/SMS/push simulados com print em 208-210; avisos em 247-250). `models.criar_pedido` calcula total, verifica estoque e baixa estoque; `relatorio_vendas` aplica desconto progressivo (256-262) dentro da função de acesso a dados. Handlers longos misturam parse, validação, regra, persistência e resposta.
Impact: Regra não reutilizável nem testável isoladamente; mudar política exige editar SQL.
Recommendation: Extrair `services/` (produto, usuário, pedido, relatório) com as regras; models só acessam dados; controllers só traduzem HTTP.

### [HIGH] Estado global mutável e acoplamento sem injeção de dependência (AP-07)
File: database.py:4-11, 86; controllers.py:3, 264-270; models.py:1
Description: `db_connection` é variável de módulo reatribuída em `get_db` (`global`), compartilhada por todas as requisições com `check_same_thread=False`; schema e seed rodam na primeira chamada. Controllers e models importam `get_db` diretamente; `/health` em controllers executa SQL.
Impact: Conexão única compartilhada entre threads (corrupção e erros de concorrência), sem como substituir o banco em testes.
Recommendation: Conexão por requisição em `flask.g`, fechada em `teardown_appcontext`; schema/seed executados na factory; caminho do banco vindo de `config`.

### [HIGH] Escritas múltiplas sem transação e sem integridade referencial (AP-08)
File: models.py:133-169, 65-70; database.py:36-53
Description: `criar_pedido` verifica estoque em um laço e depois insere pedido, itens e baixa estoque sem `rollback` em caso de falha; a verificação e a escrita não são atômicas (estoque pode ficar negativo sob concorrência) e a mesma consulta de produto é repetida. As tabelas não têm chaves estrangeiras: `deletar_produto` deixa linhas órfãs em `itens_pedido`, e pedidos podem apontar para usuário inexistente.
Impact: Pedidos parciais, estoque inconsistente, órfãos e histórico de vendas corrompido.
Recommendation: Transação única com `rollback` e baixa condicional de estoque (`UPDATE ... WHERE estoque >= ?`); `FOREIGN KEY` no schema e `PRAGMA foreign_keys=ON`; exclusão de produto remove seus itens de pedido na mesma transação; pedido exige usuário existente.

### [HIGH] Autenticação falsa e autorização ausente (AP-09)
File: controllers.py:167-186; app.py:11-30; controllers.py:128-144, 188-235, 257-262
Description: `login` valida credenciais mas não emite credencial alguma, e nenhuma rota verifica identidade. Todas as rotas de dados (produtos, usuários, pedidos, relatórios) estão abertas; qualquer pessoa lista todos os usuários, lê pedidos de qualquer `usuario_id`, cria pedidos em nome de outros, altera status de pedidos e edita o catálogo. O campo `tipo` (admin/cliente) existe mas nunca é verificado.
Impact: Acesso total a dados e operações de qualquer usuário sem autenticação.
Recommendation: Login emite token assinado (`itsdangerous`, com id e tipo, expirável); middleware exige `Authorization: Bearer` nas rotas de dados; recurso de um usuário só pelo dono ou privilegiado; rotas globais e de escrita no catálogo exigem papel admin ou `X-Admin-Token`.

### [MEDIUM] Query N+1 e várias contagens que cabem em uma consulta (AP-10)
File: models.py:187-199, 219-231, 139-146, 154-166, 239-254
Description: `get_pedidos_usuario` e `get_todos_pedidos` executam uma consulta de itens por pedido e uma de produto por item (cursor2/cursor3). `criar_pedido` consulta o produto dentro de dois laços. `relatorio_vendas` faz quatro `COUNT` separados.
Impact: Número de queries cresce com pedidos e itens; lentidão.
Recommendation: JOIN de `itens_pedido` com `produtos` para os pedidos selecionados (uma ou duas queries); `GROUP BY status` no relatório; carregar produtos do pedido de uma vez.

### [MEDIUM] Validação ausente, incompleta e duplicada (AP-11)
File: controllers.py:24-54, 64-93, 111-126, 167-175, 188-206, 237-243
Description: `criar_produto` e `atualizar_produto` repetem a validação e divergem (atualizar não checa tamanho do nome nem categoria). Tipos não são verificados: `preco`/`estoque` como texto geram `TypeError` e 500; `float(preco_min)` inválido gera 500; item de pedido sem `produto_id`/`quantidade` gera `KeyError`; `quantidade` zero ou negativa é aceita; `login` e `atualizar_status_pedido` quebram com corpo ausente (`None.get`).
Impact: Dados inválidos persistidos e respostas 500 para entrada malformada.
Recommendation: Validação única reutilizada por criar/atualizar; rejeitar tipos e faixas inválidos com 400; mensagens e ordem de checagem originais preservadas.

### [MEDIUM] Tratamento de erro disperso e que vaza detalhes (AP-12)
File: controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262, 291-292; app.py:77-78
Description: Cada handler repete `try/except Exception` e devolve `str(e)` ao cliente, expondo mensagens internas do SQLite e de Python.
Impact: Vazamento de detalhes de implementação e duplicação de ~20 blocos.
Recommendation: Handler de erro central (`errorhandler(Exception)`) que registra o erro em log e responde 500 com mensagem genérica no formato `{"erro": ...}`.

### [MEDIUM] CORS aberto para qualquer origem (AP-12)
File: app.py:9
Description: `CORS(app)` sem origens definidas libera todas as origens para todas as rotas.
Impact: Qualquer site pode chamar a API a partir do navegador do usuário.
Recommendation: Origens configuráveis por `CORS_ORIGINS`. Padrão atual (`*`) mantido para não quebrar clientes: recomendação parcial.

### [LOW] Magic numbers e strings repetidos (AP-14)
File: controllers.py:47, 49, 52, 242; models.py:256-262; app.py:83, 86
Description: Limites de nome (2 e 200), lista de categorias, lista de status de pedido, faixas e percentuais do desconto (10000/0.1, 5000/0.05, 1000/0.02) e largura do separador literais no código; strings de status (`'pendente'`, `'aprovado'`, `'cancelado'`) repetidas em models.py:40, 150, 247-253.
Impact: Difícil alterar e auditar regras.
Recommendation: Constantes nomeadas em módulo de configuração/constantes.

### [LOW] Nomenclatura ruim, duplicação e código morto (AP-15)
File: controllers.py:14, 24, 56, 64, 98, 136; models.py:2, 12-21, 31-40, 187-199, 219-231, 304-313; database.py:2
Description: Parâmetro e variável `id` sombreiam o builtin; `cursor2`/`cursor3`; `import sqlite3` não usado em models.py e `import os` não usado em database.py; a serialização de produto aparece três vezes e a de pedido duas vezes; `criar_usuario(..., tipo)` nunca recebe `tipo` do controller.
Impact: Leitura difícil e correções que precisam ser repetidas.
Recommendation: Nomes explícitos (`produto_id`), helpers únicos de serialização, remoção de imports não usados.

### [LOW] print no lugar de logging e notificações simuladas por print (AP-16)
File: app.py:56, 83-86; controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250
Description: Logs, erros e "envio" de e-mail/SMS/push são `print`; o log de login registra o e-mail em texto simples.
Impact: Sem níveis, formato ou destino de log; notificações falsas parecem reais.
Recommendation: Módulo `logging` com níveis; notificações simuladas viram `logger.info` em um serviço de notificação.

## Deprecated APIs

Nenhuma API deprecated identificada (verificado: Flask 3.1.1 e flask-cors 5.0.1 não usam `before_first_request`, `FLASK_ENV`, `flask.json.JSONEncoder`; não há `datetime.utcnow`, `imp`, `distutils` nem `asyncio.get_event_loop` no código).

## Phase 3 Plan

```
code-smells-project/
├── app.py                  # create_app() + app = create_app(); entry point
├── config.py               # SECRET_KEY, ADMIN_TOKEN, DB_PATH, DEBUG, HOST, PORT, CORS_ORIGINS
├── constants.py            # categorias, status, limites, faixas de desconto
├── database.py             # get_db (flask.g), close_db, init_schema, seed
├── models/                 # produto, usuario, pedido, relatorio (somente SQL parametrizado)
├── services/               # regras: produto, usuario, pedido, relatorio, notificacao
├── controllers/            # handlers finos por domínio + admin + health
├── routes/                 # blueprints com as mesmas URLs
├── middlewares/            # auth.py (token Bearer, papel, X-Admin-Token), errors.py
├── requirements.txt
├── .env.example
└── README.md
```

Principais movimentos: SQL parametrizado; conexão por requisição; schema com FKs; hash de senha; token assinado; transação em `criar_pedido`; handler de erro central; logging; admin protegido por token.

## Contract Changes

1. `GET /usuarios`, `GET /usuarios/<id>`: campo `senha` removido da resposta (AP-05).
2. `GET /health`: campos `secret_key`, `debug` e `db_path` removidos (AP-02, AP-05).
3. `POST /admin/reset-db` e `POST /admin/query`: continuam existindo, mas desabilitados por padrão; exigem header `X-Admin-Token` igual a `ADMIN_TOKEN`; variável ausente, header ausente ou token errado: 403 (AP-04). `/admin/query` aceita apenas SELECT (outro comando: 400, "Apenas consultas de leitura são permitidas"); corpo ausente: 400 "Query não informada" em vez de 500 (AP-01).
4. `POST /login`: resposta de sucesso ganha o campo `token` (nunca renomeia nada); expira após `TOKEN_TTL_SECONDS` (AP-09).
5. Autenticação (`Authorization: Bearer <token>`, ausente/inválido/expirado: 401) passa a ser exigida em `GET /produtos`, `GET /produtos/busca`, `GET /produtos/<id>`, `POST/PUT/DELETE /produtos`, `GET /usuarios`, `GET /usuarios/<id>`, `POST /pedidos`, `GET /pedidos`, `GET /pedidos/usuario/<usuario_id>`, `PUT /pedidos/<id>/status`, `GET /relatorios/vendas`. Ficam públicas: `GET /`, `GET /health`, `POST /login`, `POST /usuarios` (cadastro) e as rotas `/admin/*` (protegidas por `X-Admin-Token`) (AP-09).
6. Autorização por papel: `POST/PUT/DELETE /produtos`, `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status` e `GET /relatorios/vendas` exigem `tipo = admin` no token ou `X-Admin-Token` válido; outro usuário: 403 "Acesso negado" (AP-09).
7. Autorização por dono: `GET /usuarios/<id>`, `GET /pedidos/usuario/<usuario_id>` e `POST /pedidos` (campo `usuario_id`) só pelo próprio usuário ou privilegiado; outro: 403 "Acesso negado" (AP-09).
8. Entradas inválidas que antes causavam 500 passam a retornar 400 com mensagem nova: `preco`/`estoque` não numéricos, `preco_min`/`preco_max` inválidos, itens de pedido sem `produto_id`/`quantidade` ou com `quantidade` <= 0, `login` e `PUT /pedidos/<id>/status` sem corpo JSON, nome/categoria no `PUT /produtos/<id>` com as mesmas regras do `POST` (AP-11).
9. `POST /pedidos` com `usuario_id` inexistente: 400 "Usuário não encontrado" (antes criava pedido órfão) (AP-08).
10. `DELETE /produtos/<id>`: a mesma resposta 200; itens de pedido que referenciam o produto são removidos na mesma transação em vez de ficarem órfãos (AP-08).
11. Respostas 500 deixam de expor o texto da exceção: `{"erro": "Erro interno do servidor"}` (AP-12).
12. Senhas passam a ser armazenadas com hash; linhas existentes em texto puro são migradas na inicialização; `POST /login` continua aceitando as mesmas credenciais (AP-05).
13. `SECRET_KEY` vem do ambiente; sem ela, é gerada uma chave aleatória por processo (tokens deixam de valer ao reiniciar). Servidor passa a subir com `debug=False` e `127.0.0.1` por padrão (AP-02, AP-05).

---
Total: 16 findings
