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

Cubra **toda rota** com pelo menos um caso de sucesso e, quando fizer sentido, um de erro (404, 400, 401).
A ordem importa: crie antes de atualizar e apagar; operações destrutivas por último.

- `expect_status` + `reason`: mudança intencional. O status é exigido e o corpo não é comparado.
- `ignore_body: true` + `reason`: status comparado, formato não (mudança de campos declarada).
- `removed_keys: ["senha"]`: campos removidos de propósito; o restante do formato é comparado.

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

Compara status e formato do corpo (chaves e tipos), ignorando valores. Saída diferente de zero indica
divergência: corrija o código; só mude o manifesto se a mudança estiver declarada no relatório.

## 5. Verificações adicionais

- Log de boot sem traceback nem aviso de deprecation introduzido por você.
- Os ataques apontados no relatório deixam de funcionar (acrescente requisições que tentem reproduzi-los).
- Valores corretos nos cálculos e relatórios: o script compara formato, então confira ao menos os totais.
- Novo `scan_signals.py`: cada sinal restante é corrigido ou justificado.
- Nenhum arquivo temporário, banco ou dependência deixado no projeto.

## Sem Python

Suba a aplicação em segundo plano, execute as mesmas requisições com `curl` antes e depois, compare e encerre o processo.
