# Catálogo de anti-patterns (Fase 2)

## Severidade

| Nível | Critério |
|---|---|
| CRITICAL | Falha grave de segurança ou arquitetura: expõe dados, permite invasão ou viola por completo a separação de responsabilidades |
| HIGH | Forte violação de MVC/SOLID que trava manutenção e testes, ou risco sério de integridade |
| MEDIUM | Padronização, duplicação, desempenho moderado, validação ou uso inadequado de middleware |
| LOW | Legibilidade, nomes, magic numbers, ruído |

Ajuste um nível quando o contexto justificar (ex.: injection em script local sem entrada externa) e explique.

## Índice

| ID | Anti-pattern | Severidade |
|---|---|---|
| AP-01 | Injection (SQL, NoSQL, comando) | CRITICAL |
| AP-02 | Segredo hardcoded | CRITICAL |
| AP-03 | God Class / God File | CRITICAL |
| AP-04 | Endpoint administrativo ou destrutivo sem autenticação | CRITICAL |
| AP-05 | Credencial ou dado sensível mal protegido | CRITICAL |
| AP-06 | Regra de negócio em controller, rota ou camada de dados | HIGH |
| AP-07 | Estado global mutável e acoplamento sem injeção de dependência | HIGH |
| AP-08 | Múltiplas escritas sem transação ou sem integridade referencial | HIGH |
| AP-09 | Autenticação falsa ou autorização ausente | HIGH |
| AP-10 | Query N+1 | MEDIUM |
| AP-11 | Validação ausente, incompleta ou duplicada | MEDIUM |
| AP-12 | Tratamento de erro disperso, genérico ou que vaza detalhes | MEDIUM |
| AP-13 | API ou dependência deprecated | MEDIUM |
| AP-14 | Magic numbers e strings | LOW |
| AP-15 | Nomenclatura ruim e código morto | LOW |
| AP-16 | `print`/`console.log` no lugar de logging | LOW |

## Sinais de detecção

### AP-01 Injection — CRITICAL
- Query montada com concatenação, f-string, template literal, `%` ou `.format` contendo valor externo.
- `eval`, `exec`, shell com entrada do usuário; endpoint que recebe SQL ou comando pronto.
- **Não é:** placeholders (`?`, `%s` com tupla, `$1`) ou ORM parametrizado.

### AP-02 Segredo hardcoded — CRITICAL
- Literal atribuído a nome com `SECRET`, `KEY`, `PASSWORD`, `PASS`, `TOKEN`, `API`; prefixos como `sk_`, `pk_live_`.
- Connection string com senha; segredo repetido em resposta ou log.
- Seeds com senha de exemplo contam como AP-05, salvo se forem contas reais de administração.

### AP-03 God Class / God File — CRITICAL
- Um módulo ou classe faz duas ou mais destas coisas: roteamento, SQL/ORM, regra de negócio, schema/seed, integração externa.
- Um arquivo de "models" com vários domínios, validação e formatação juntos.

### AP-04 Endpoint administrativo ou destrutivo sem autenticação — CRITICAL
- Caminho com `admin`, `reset`, `debug`, `query`, `exec`, ou que apaga/expõe dados em massa, sem verificação de identidade.

### AP-05 Credencial ou dado sensível mal protegido — CRITICAL
- Senha em texto puro; MD5/SHA1/base64 ou "hash" caseiro; sem salt; senha padrão no cadastro.
- Campo de senha/hash, segredo ou configuração interna em resposta (`to_dict`, serializers, `health`).
- Cartão, senha ou token em log.
- Modo debug ligado e bind público em configuração de produção.

### AP-06 Regra de negócio fora do lugar — HIGH
- Cálculo, política, transição de estado ou efeito colateral dentro de handler de rota ou de função de acesso a dados.
- Handler longo (mais de ~30 linhas) misturando parse, validação, regra, persistência e resposta.

### AP-07 Estado global mutável / acoplamento — HIGH
- Variável de módulo reatribuída ou mutada em requisições (`global`, caches em objeto literal, conexão única).
- Dependências criadas dentro de quem as usa, sem possibilidade de substituição em teste.

### AP-08 Transação e integridade — HIGH
- Sequência de inserts/updates dependentes sem `transaction`/`commit` único e `rollback`.
- Verificação seguida de escrita sem proteção (estoque, unicidade).
- Exclusão que deixa filhos órfãos; ausência de chaves estrangeiras.
- SQLite sem `PRAGMA foreign_keys=ON` em qualquer camada (driver ou ORM, ex.: SQLAlchemy sem listener de conexão):
  a FK declarada não é imposta.

### AP-09 Autenticação falsa ou ausente — HIGH
- Token previsível ou não verificado; login que não produz credencial usada depois.
- Campo de privilégio (`role`, `tipo`, `is_admin`) aceito do cliente.
- Ação sobre recurso de outro usuário sem checagem.
- Rotas de dados (produtos, usuários, pedidos, relatórios...) sem nenhuma guarda de autenticação, mesmo havendo login.
- Fluxo que reaproveita conta existente identificada só por e-mail ou id, sem verificar a senha.
- **Fechamento:** HIGH é corrigido na Fase 3, não adiado; a mudança de contrato vem de
  [contract-policy.md](contract-policy.md) (itens 7 a 9).

### AP-10 N+1 — MEDIUM
- Consulta dentro de `for`, `forEach`, `map` ou callback por item.
- Acesso a relacionamento lazy dentro de laço; várias contagens que cabem em um `GROUP BY`.

### AP-11 Validação — MEDIUM
- Corpo ou query string usados sem checar presença, tipo e faixa; `int()`/`float()` sem proteção.
- Mesma validação copiada entre criar e atualizar, com divergências.

### AP-12 Tratamento de erro — MEDIUM
- `try/except` ou `if (err)` repetido em cada handler; `except:` sem tipo; erro ignorado em callback.
- `str(e)` ou stack devolvidos ao cliente; ausência de handler central.

### AP-13 Deprecated — MEDIUM
- Ver [deprecated-apis.md](deprecated-apis.md). Inclui pacotes marcados como deprecated no lockfile.

### AP-14 Magic numbers e strings — LOW
- Limites, percentuais, status e listas de valores literais, em especial repetidos.

### AP-15 Nomenclatura e código morto — LOW
- Nomes de uma letra ou abreviados, nomes que sombreiam builtins (`id`, `list`), `data`, `manager`.
- Import, função, variável ou módulo nunca usados. Confirme com busca antes de afirmar.

### AP-16 Logging — LOW
- `print`/`console.log` como log; "envio" de e-mail ou notificação simulado por print.

## Cuidados

- Um finding por problema e causa: agrupe ocorrências do mesmo anti-pattern no mesmo arquivo, listando as linhas.
- Não infle a contagem com repetições nem invente problema para preencher uma severidade.
- Problema real fora do catálogo também é reportado, com severidade pelos critérios acima.
