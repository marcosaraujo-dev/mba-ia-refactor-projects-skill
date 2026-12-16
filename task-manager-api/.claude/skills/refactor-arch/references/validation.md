# Validação (Fase 3)

Objetivo: provar que a aplicação sobe e que os endpoints originais continuam respondendo.

## 1. Preparar o ambiente

Instale as dependências conforme o projeto (ambiente virtual, `npm install`). Se a instalação criar pastas no
projeto, garanta que estejam ignoradas pelo git.

## 2. Manifesto de requisições

Em um diretório **temporário**, crie `manifest.json` a partir do inventário de rotas:

```json
{
  "base_url": "http://127.0.0.1:<porta>",
  "requests": [
    {"name": "listar", "method": "GET", "path": "/itens"},
    {"name": "criar", "method": "POST", "path": "/itens", "body": {"nome": "x"}},
    {"name": "reset sem token", "method": "POST", "path": "/admin/reset",
     "expect_status": 403, "reason": "AP-04: exige token"},
    {"name": "reset com token", "method": "POST", "path": "/admin/reset",
     "headers": {"X-Admin-Token": "${ADMIN_TOKEN}"}}
  ]
}
```

Rotas protegidas por login (`contract-policy.md`, itens 7 a 9): faça o login primeiro, com `capture` guarde o
token e envie `"Authorization": "Bearer ${TOKEN}"` nas demais requisições — o resultado precisa ser idêntico à
linha de base. Para cada grupo protegido acrescente casos sem token (`expect_status` 401) e de outro usuário (403):

```json
{"name": "login", "method": "POST", "path": "/login", "body": {"email": "a@b.c", "senha": "x"},
 "capture": {"TOKEN": "token"}, "volatile_keys": ["token"]},
{"name": "listar", "method": "GET", "path": "/itens", "headers": {"Authorization": "Bearer ${TOKEN}"}},
{"name": "listar sem token", "method": "GET", "path": "/itens", "expect_status": 401, "reason": "AP-09"}
```

`capture` lê campos do corpo JSON da resposta (caminho com pontos) para variáveis usadas em `headers`.

Cubra **toda rota** com pelo menos um caso de sucesso e, quando fizer sentido, um de erro (404, 400, 401).
A ordem importa: crie antes de atualizar e apagar; operações destrutivas por último.

A comparação exige **mesmo status e mesmo corpo**, incluindo textos de mensagens. Datas e horas são ignoradas
automaticamente. Para o resto, declare no item (os quatro primeiros exigem `reason`):

- `expect_status`: mudança intencional; o status é exigido e o corpo não é comparado.
- `removed_keys`: campos removidos de propósito; falha se ainda aparecerem.
- `added_keys`: campos novos permitidos.
- `ignore_body`: só o status é comparado. Use como último recurso.
- `volatile_keys` (no item ou na raiz do manifesto): valor muda a cada execução (token, id aleatório); compara só o tipo.

## 3. Linha de base (código original, antes de editar)

```
python "${CLAUDE_SKILL_DIR}/scripts/smoke_test.py" capture --manifest <tmp>/manifest.json \
  --out <tmp>/baseline.json --project . --start "<comando de boot>" [--setup "<seed>"]
```

O script copia o projeto para um diretório temporário (banco novo, projeto intacto), sobe a aplicação,
executa o manifesto e encerra o processo. A porta precisa estar livre.

## 4. Comparação (código refatorado)

```
python "${CLAUDE_SKILL_DIR}/scripts/smoke_test.py" compare --manifest <tmp>/manifest.json \
  --baseline <tmp>/baseline.json --project . --start "<comando de boot>" [--setup "<seed>"] \
  [--env ADMIN_TOKEN=valor-de-teste]
```

Saída diferente de zero indica divergência: **corrija o código**. Só altere o manifesto se a mudança estiver
declarada em `Contract Changes`; uma mensagem diferente para a mesma entrada rejeitada é regressão.

## 5. Verificações adicionais

- Log de boot sem traceback nem aviso de deprecation introduzido por você.
- Os ataques apontados no relatório deixam de funcionar (acrescente requisições que tentem reproduzi-los).
- Cálculos e relatórios com dados criados no próprio manifesto, para que os totais sejam comparados.
- Projeto com SQLite: prove que `PRAGMA foreign_keys` retorna 1 em uma conexão real da aplicação (ex.: Flask,
  dentro de `app_context`, `db.session.execute(text('PRAGMA foreign_keys')).scalar()`), e que apagar o pai
  de um filho não tratado é rejeitado pelo banco.
- Novo `scan_signals.py`: cada sinal restante é corrigido ou justificado.
- Nenhum arquivo temporário, banco ou dependência deixado no projeto.

## Sem Python

Suba a aplicação em segundo plano, execute as mesmas requisições com `curl` antes e depois, compare e encerre o processo.
