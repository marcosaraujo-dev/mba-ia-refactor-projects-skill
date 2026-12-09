---
name: refactor-arch
description: Analisa, audita e refatora um projeto backend para o padrão MVC, em qualquer linguagem ou framework. Detecta a stack, gera relatório de auditoria com anti-patterns por severidade (arquivo e linha), pede confirmação e só então refatora, validando boot e endpoints. Use em /refactor-arch para auditoria de arquitetura, segurança e qualidade com refatoração automatizada.
argument-hint: "[caminho-do-relatorio.md]"
disable-model-invocation: true
allowed-tools: Read Grep Glob Bash(python "${CLAUDE_SKILL_DIR}/scripts/inventory.py" *) Bash(python "${CLAUDE_SKILL_DIR}/scripts/scan_signals.py" *) Bash(python "${CLAUDE_SKILL_DIR}/scripts/validate_report.py" *)
---

# refactor-arch

Três fases sequenciais sobre o projeto do diretório atual: **análise → auditoria → refatoração**.
Argumento opcional (caminho do relatório): `$ARGUMENTS`

## Regras invioláveis

1. **Nada do projeto é criado, alterado ou apagado antes da confirmação** no fim da Fase 2.
   Antes disso, só leitura; arquivos temporários vão para o diretório temporário do sistema.
2. **Não presuma a stack.** Tudo sai da detecção da Fase 1.
3. **Todo finding tem arquivo e linhas conferidos** com leitura do arquivo. Nunca estime.
4. **Não declare sucesso sem evidência** de boot e de resposta dos endpoints. Pendência é listada, não omitida.
5. Ignore a pasta da própria skill, dependências instaladas e artefatos de build.

## Carregamento sob demanda

Leia cada arquivo **somente quando chegar à fase que o usa**. Scripts são executados, não lidos.

| Fase | Ler | Executar |
|---|---|---|
| 1 | [project-analysis.md](references/project-analysis.md) | `inventory.py` |
| 2 | [anti-patterns-catalog.md](references/anti-patterns-catalog.md), [deprecated-apis.md](references/deprecated-apis.md), [audit-report-template.md](references/audit-report-template.md), [contract-policy.md](references/contract-policy.md) e a nota da stack detectada | `scan_signals.py`, `validate_report.py` |
| 3 | [mvc-guidelines.md](references/mvc-guidelines.md), [playbook/index.md](references/playbook/index.md) (e só os arquivos que ele indicar), [validation.md](references/validation.md) | `smoke_test.py` |

Notas por stack (leia apenas a detectada; para outras stacks, siga o núcleo genérico):
[python-flask.md](references/stacks/python-flask.md) · [node-express.md](references/stacks/node-express.md)

Scripts usam Python 3 sem dependências: `python "${CLAUDE_SKILL_DIR}/scripts/<nome>.py" --help`.
Se não houver Python, execute o mesmo procedimento manualmente com as ferramentas de leitura e busca.

## Fase 1 — Análise

1. `python "${CLAUDE_SKILL_DIR}/scripts/inventory.py" .`
2. Leia `project-analysis.md` e **todos** os arquivos-fonte listados.
3. Monte o inventário de rotas (método, caminho, handler, arquivo:linha). Ele é usado na Fase 3.
4. Imprima o resumo exatamente neste formato:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem e versão, se conhecida>
Framework:     <framework e versão do manifesto/lockfile>
Dependencies:  <dependências principais>
Domain:        <domínio em uma linha, com as entidades>
Architecture:  <classificação e justificativa curta>
Source files:  <n> files analyzed (~<linhas> lines)
DB tables:     <tabelas/coleções, e o banco usado>
Routes:        <n> endpoints
================================
```

## Fase 2 — Auditoria

1. Leia os arquivos da Fase 2.
2. `python "${CLAUDE_SKILL_DIR}/scripts/scan_signals.py" .` — a saída são **candidatos**.
   Confirme cada um no código e descarte falsos positivos.
3. Percorra o catálogo inteiro por leitura: God Class, regra de negócio fora do lugar, transação,
   autorização e duplicação não aparecem em busca textual.
4. Verifique APIs e dependências deprecated para as versões detectadas. Se não houver nenhuma, diga isso.
5. Escreva `Contract Changes` seguindo `contract-policy.md`; nenhuma rota original é removida. Todo finding
   CRITICAL/HIGH tem correção completa planejada: se ela muda o contrato, declare a mudança, não adie o finding.
6. Escreva o relatório conforme o template em um arquivo **temporário** (fora do projeto) e valide:
   `python "${CLAUDE_SKILL_DIR}/scripts/validate_report.py" <relatorio.md> --root .`
   Corrija até passar.
7. Imprima o relatório completo na conversa e **encerre o turno** com a linha:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Não continue sem resposta. Uso de ferramentas depois dessa pergunta, no mesmo turno, é violação da regra 1.

## Após a resposta

Com qualquer resposta, salve o relatório (conteúdo idêntico ao impresso) em:
- o caminho de `$ARGUMENTS`, se informado;
- senão, `reports/audit-<nome-da-pasta-do-projeto>.md` na raiz do repositório git (ou do projeto, sem git).

Resposta diferente de `y`/`yes`/`s`/`sim`: encerre sem alterar o projeto.

## Fase 3 — Refatoração

1. **Linha de base antes de editar** (`validation.md`): capture as respostas de todos os endpoints do código original.
2. Leia `mvc-guidelines.md`, o índice do playbook e os arquivos que ele indicar para os findings.
3. Desenhe a estrutura alvo. Em projeto que já tem camadas, **evolua o que existe**: mova e divida, não recrie.
4. Aplique as transformações por severidade (CRITICAL → LOW), mantendo rotas, métodos, status e formato
   das respostas. As únicas mudanças de contrato permitidas são as declaradas no relatório.
   **Todo CRITICAL e HIGH termina `resolvido`**: não o adie por "quebrar clientes" (`contract-policy.md`).
5. Atualize manifesto, exemplo de variáveis de ambiente (sem segredos reais) e instruções de execução.
6. **Valide** (`validation.md`): boot, comparação com a linha de base e nova execução de `scan_signals.py`.
   Falhou: corrija e repita. Não termine com diferença não explicada.
7. Imprima:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore>

## Findings Resolution
<ID — resolvido | parcial | pendente, com motivo; CRITICAL/HIGH só pendente por ação externa ao código>

## Contract Changes
<mudanças intencionais, ou "none">

## Validation
  <✓ ou ✗> Application boots without errors
  <✓ ou ✗> Endpoints: <n>/<total> responding as expected
  <✓ ou ✗> Remaining signals: <n> (justificados acima)
================================
```

Não faça commit nem push, e não altere o índice do git (`git add`, `git rm`, `git mv`): mova e apague arquivos
com comandos comuns. Versionar é decisão do usuário.
