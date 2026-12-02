# ARCHITECTURE AUDIT REPORT

Project: code-smells-project
Stack:   Python 3.11.9 + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code
Date:    2026-12-02

## Project Analysis

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3.11.9 (runtime instalado)
Framework:     Flask 3.1.1 (requirements.txt)
Dependencies:  flask 3.1.1, flask-cors 5.0.1; sqlite3 (biblioteca padrão)
Domain:        API de e-commerce: produtos, usuários, pedidos, itens de pedido e relatório de vendas
Architecture:  Monólito com camadas nominais: controllers.py e models.py existem, mas há SQL em app.py e controllers.py, regra de negócio em models.py e conexão global
Source files:  4 files analyzed (~780 lines)
DB tables:     produtos, usuarios, pedidos, itens_pedido (SQLite, arquivo loja.db, schema e seed no primeiro acesso)
Routes:        19 endpoints
================================
```

## Summary

CRITICAL: 6 | HIGH: 4 | MEDIUM: 5 | LOW: 3

## Findings

### [CRITICAL] SQL montado por concatenação em toda a camada de dados (AP-01)
File: models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155, 157-166, 174, 188, 192, 220, 224, 279-281, 289-297
Description: Todas as consultas com parâmetro concatenam o valor na string SQL, inclusive e-mail e senha do login, o termo e a categoria da busca, os campos de cadastro e os itens do pedido.
Impact: Login sem senha por injeção, leitura e alteração de qualquer tabela; um apóstrofo legítimo em um nome causa erro 500.
Recommendation: Usar placeholders `?` em todas as consultas, nos repositórios por domínio.

### [CRITICAL] Endpoints administrativos sem autenticação, um deles executa SQL arbitrário (AP-04)
File: app.py:47-57, 59-78
Description: `POST /admin/reset-db` apaga as quatro tabelas e `POST /admin/query` executa o campo `sql` recebido do cliente, inclusive escrita e DDL, sem qualquer verificação.
Impact: Qualquer pessoa com acesso à porta apaga, lê ou altera todo o banco.
Recommendation: Manter as rotas, desabilitadas por padrão, exigindo `X-Admin-Token` igual a `ADMIN_TOKEN`; a consulta passa a aceitar somente leitura.

### [CRITICAL] SECRET_KEY hardcoded e devolvida pela API (AP-02)
File: app.py:7; controllers.py:289
Description: `SECRET_KEY` é um literal no código e o mesmo valor é repetido no campo `secret_key` da resposta de `GET /health`.
Impact: O segredo está no repositório e disponível a qualquer cliente anônimo.
Recommendation: Ler `SECRET_KEY` do ambiente (com valor aleatório quando ausente) e retirar o campo da resposta.

### [CRITICAL] God File: dados, regra de negócio e rotas misturados (AP-03)
File: models.py:1-314; app.py:11-78; database.py:7-86
Description: models.py concentra quatro domínios com SQL, serialização, cálculo de pedido e política de desconto; app.py registra rotas e executa SQL; `get_db` abre conexão, cria schema e faz seed.
Impact: Não há como testar ou alterar uma responsabilidade sem tocar nas outras.
Recommendation: Separar em config, camada de banco, repositórios (models), serviços, controllers e blueprints.

### [CRITICAL] Senhas em texto puro e expostas nas respostas (AP-05)
File: database.py:75-83; models.py:79-86, 95-102, 109-111, 126-129
Description: Senhas são gravadas e comparadas em texto puro, o seed cria uma conta administradora com senha previsível e `GET /usuarios` e `GET /usuarios/<id>` devolvem o campo `senha`.
Impact: Uma única requisição anônima entrega as credenciais de todos os usuários, inclusive do administrador.
Recommendation: Gravar hash com `werkzeug.security`, migrar registros existentes no boot, retirar `senha` das respostas e permitir configurar as senhas do seed por ambiente.

### [CRITICAL] Modo debug com bind público e configuração interna no health (AP-05)
File: app.py:8, 88; controllers.py:285-289
Description: A aplicação sobe com `debug=True` em `0.0.0.0` e `GET /health` informa ambiente de produção, caminho do banco, estado do debug e o segredo.
Impact: O debugger interativo do Werkzeug fica exposto na rede, com risco de execução de código, e a configuração interna é revelada.
Recommendation: `DEBUG` e `HOST` vindos do ambiente, com padrão `False` e `127.0.0.1`; remover os campos internos do health.

### [HIGH] Regra de negócio na camada de dados e nos controllers (AP-06)
File: models.py:133-169, 235-273; controllers.py:24-62, 208-210, 247-250, 264-290
Description: O acesso a dados valida estoque, calcula o total e aplica faixas de desconto; os controllers validam, disparam notificações simuladas e, no health, executam SQL direto.
Impact: As regras não podem ser testadas sem banco e HTTP e tendem a divergir quando repetidas.
Recommendation: Mover regras para serviços (pedido, produto, relatório, notificação) e deixar controllers apenas traduzindo HTTP.

### [HIGH] Conexão SQLite global compartilhada entre requisições (AP-07)
File: database.py:4-11; models.py:1; controllers.py:3, 266
Description: `db_connection` é uma variável global reatribuída, criada com `check_same_thread=False`, com caminho fixo e importada diretamente por quem a usa.
Impact: Requisições concorrentes dividem a mesma transação, o commit de uma pode gravar o trabalho incompleto de outra, e não há como trocar o banco em teste.
Recommendation: Application factory, uma conexão por requisição em `flask.g` fechada no teardown e caminho do banco na configuração.

### [HIGH] Pedido sem transação controlada, estoque desprotegido e sem integridade referencial (AP-08)
File: models.py:65-70, 133-169; database.py:36-53
Description: A criação do pedido verifica o estoque e só depois grava, sem `rollback`; itens repetidos são verificados isoladamente; não há chaves estrangeiras e excluir um produto deixa itens órfãos.
Impact: Estoque negativo em pedidos concorrentes ou com item repetido, gravações parciais pendentes após erro e histórico apontando para produtos inexistentes.
Recommendation: Uma transação com `rollback`, baixa de estoque condicional (`estoque >= quantidade`) e `FOREIGN KEY` onde não quebrar o contrato; a exclusão com histórico fica como pendência (exclusão lógica).

### [HIGH] Login sem credencial e rotas sensíveis sem autorização (AP-09)
File: app.py:14-26, 28; controllers.py:167-183
Description: O login apenas devolve os dados do usuário, sem token ou sessão; cadastro e exclusão de produtos, listagem de usuários, pedidos de qualquer usuário, mudança de status e relatório são anônimos.
Impact: Qualquer cliente age em nome de qualquer usuário e altera o catálogo.
Recommendation: Exigir autenticação e autorização por papel. Exigir isso nas rotas comuns quebra os clientes atuais: fica registrado como pendência, fora desta refatoração.

### [MEDIUM] Consultas N+1 na listagem e na criação de pedidos (AP-10)
File: models.py:139-146, 154-166, 187-199, 219-231
Description: Para cada pedido há uma consulta de itens e, para cada item, uma consulta do nome do produto; a criação consulta o mesmo produto duas vezes por item.
Impact: O número de consultas cresce com pedidos vezes itens e degrada as listagens.
Recommendation: Buscar itens e nomes com um `JOIN` único e reaproveitar o produto já lido.

### [MEDIUM] Validação ausente, incompleta e divergente (AP-11)
File: controllers.py:30-54, 74-90, 118-121, 148-160, 169-171, 195-203, 239-245; app.py:61-62
Description: Tipos não são verificados, a atualização de produto não repete os limites de nome e categoria da criação, `float()` e o corpo da requisição são usados sem proteção, quantidade negativa é aceita, e não se verifica usuário inexistente no pedido nem e-mail duplicado.
Impact: Erros 500 para entrada inválida, estoque aumentado por quantidade negativa, pedidos órfãos e contas duplicadas.
Recommendation: Validadores únicos compartilhados por criação e atualização, preservando a ordem e as mensagens atuais.

### [MEDIUM] Tratamento de erro repetido que vaza a exceção (AP-12)
File: controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262, 291-292; app.py:77-78
Description: Cada handler repete `except Exception` e devolve `str(e)` ao cliente.
Impact: Mensagens internas e de banco são expostas e não há registro com stack trace.
Recommendation: Handler central de erros, exceções de domínio com status próprio e mensagem genérica para 500.

### [MEDIUM] CORS liberado para qualquer origem (AP-12)
File: app.py:9
Description: `CORS(app)` é aplicado sem lista de origens, inclusive às rotas administrativas.
Impact: Páginas de qualquer origem podem chamar a API pelo navegador do usuário.
Recommendation: Origens configuráveis por `CORS_ORIGINS`; o padrão continua aberto para não quebrar clientes, ficando a restrição como pendência de implantação.

### [MEDIUM] Serialização e montagem de pedidos duplicadas (AP-15)
File: models.py:12-21, 31-40, 304-313, 79-86, 95-102, 171-201, 203-233
Description: O mapeamento de produto aparece três vezes, o de usuário duas, e as duas listagens de pedidos são quase idênticas. Severidade elevada de LOW para MEDIUM porque a duplicação já cobre a maior parte do arquivo.
Impact: Uma mudança de campo precisa ser repetida em vários pontos e pode divergir.
Recommendation: Uma função de serialização por entidade e uma única montagem de pedidos com filtro opcional.

### [LOW] Números e strings literais em regras (AP-14)
File: controllers.py:47-53, 242, 285-286; models.py:149, 247-262; app.py:36, 88
Description: Limites de nome, categorias, status de pedido, faixas de desconto, versão e porta estão escritos no meio do código.
Impact: Alterar uma política exige procurar literais espalhados.
Recommendation: Constantes nomeadas no domínio e versão e porta na configuração.

### [LOW] Imports sem uso e nomes pouco descritivos (AP-15)
File: models.py:2, 24, 187, 191, 219, 223; database.py:2; controllers.py:14, 56, 64, 98
Description: `sqlite3` em models.py e `os` em database.py não são usados; `id` sombreia o builtin e há `cursor2` e `cursor3`.
Impact: Ruído que dificulta a leitura.
Recommendation: Remover imports e adotar nomes descritivos, mantendo o parâmetro `id` apenas onde a rota exige.

### [LOW] print usado como log e como notificação, com dados pessoais (AP-16)
File: controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250; app.py:56, 83-86
Description: Eventos, erros e envios simulados de e-mail, SMS e push são feitos com `print`, incluindo o e-mail do usuário.
Impact: Sem níveis, sem stack trace e com dado pessoal na saída padrão.
Recommendation: Módulo `logging`, sem dados pessoais, e um serviço de notificação isolado.

## Deprecated APIs

Nenhuma API deprecated identificada (verificado: código dos 4 arquivos contra a tabela de referência para Python 3.11.9 e Flask 3.1.1, e a varredura de sinais). Não há lockfile para conferir pacotes transitivos; avisos de execução serão observados na linha de base da Fase 3.

## Phase 3 Plan

```
code-smells-project/
├── app.py                  # entry point e composition root (create_app, app)
├── requirements.txt
├── .env.example
├── README.md
└── src/
    ├── config.py           # variáveis de ambiente
    ├── constants.py        # categorias, status, faixas de desconto
    ├── errors.py           # exceções de domínio e handler central
    ├── database/           # conexão por requisição, schema, seed, migração de senhas
    ├── models/             # repositórios: produto, usuario, pedido (SQL parametrizado)
    ├── services/           # produto, usuario, pedido, relatorio, notificacao, admin
    ├── validators/         # validação de entrada
    ├── controllers/        # tradução HTTP por domínio
    ├── routes/             # blueprints
    └── middlewares/        # token administrativo
```

Principais movimentos: dividir models.py por domínio; levar regras para services; tirar SQL de app.py e controllers.py; remover controllers.py, models.py e database.py da raiz depois de migrados. `python app.py` continua sendo o comando de boot, na porta 5000.

## Contract Changes

- `GET /usuarios` e `GET /usuarios/<id>`: antes incluíam `senha`; depois o campo não é devolvido (AP-05).
- `GET /health`: antes incluía `secret_key`, `db_path` e `debug`; depois esses três campos saem, os demais permanecem (AP-02, AP-05).
- `POST /admin/reset-db`: antes aberto; depois 403 sem `ADMIN_TOKEN` configurado e header `X-Admin-Token` correto (AP-04).
- `POST /admin/query`: antes aberto; depois mesma proteção por token, com 403 quando falhar (AP-04).
- `POST /admin/query`: antes executava qualquer SQL; depois só leitura, escrita ou DDL recebem 400, e a coluna `senha` é devolvida nula (AP-04, AP-05).
- Todas as rotas com erro interno: antes 500 com o texto da exceção; depois 500 com mensagem genérica (em `/health`, no campo `detalhes`) (AP-12).
- Rotas com corpo JSON (`POST /produtos`, `PUT /produtos/<id>`, `POST /usuarios`, `POST /login`, `POST /pedidos`, `PUT /pedidos/<id>/status`, `POST /admin/query`): antes corpo ausente, malformado ou que não é objeto causava 500; depois 400 (AP-11).
- `POST /produtos` e `PUT /produtos/<id>`: antes tipos inválidos em `nome`, `descricao`, `preco`, `estoque` ou `categoria` causavam 500 ou gravavam dado inválido; depois 400 (AP-11).
- `PUT /produtos/<id>`: antes aceitava nome fora de 2 a 200 caracteres e categoria desconhecida; depois 400 com as mesmas mensagens da criação (AP-11).
- `GET /produtos/busca`: antes `preco_min` ou `preco_max` não numérico causava 500; depois 400 (AP-11).
- `POST /pedidos`: antes item malformado causava 500 e quantidade não inteira ou menor que 1 era aceita; depois 400 (AP-11).
- `POST /pedidos`: antes aceitava `usuario_id` inexistente; depois 400 (AP-08, AP-11).
- `POST /pedidos`: antes itens repetidos podiam somar mais que o estoque; depois 400 com a mensagem de estoque insuficiente (AP-08).
- `POST /usuarios`: antes aceitava e-mail já cadastrado e campos que não são texto; depois 400 (AP-11).
- Rotas com texto livre (login, busca, cadastros): antes aspas alteravam o SQL ou causavam 500; depois são tratadas como texto comum (AP-01).
- Armazenamento: senhas passam a ser gravadas com hash, e as já existentes em `loja.db` são convertidas no boot; o login continua aceitando as mesmas senhas (AP-05).
- Execução: antes debug ligado e bind em `0.0.0.0`; depois debug desligado e bind em `127.0.0.1`, ajustáveis por `DEBUG` e `HOST` (AP-05).

---
Total: 18 findings
