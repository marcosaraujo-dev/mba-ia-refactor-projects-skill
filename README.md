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
