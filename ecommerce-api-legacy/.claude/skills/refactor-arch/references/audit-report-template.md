# Template do relatório de auditoria (Fase 2)

Preencha exatamente nesta ordem. Títulos e rótulos em inglês; textos em português.
`validate_report.py` confere a estrutura.

````markdown
# ARCHITECTURE AUDIT REPORT

Project: <pasta do projeto>
Stack:   <linguagem> + <framework versão>
Files:   <n> analyzed | ~<linhas> lines of code
Date:    <AAAA-MM-DD>

## Project Analysis

<bloco PHASE 1 completo, em bloco de código>

## Summary

CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <título> (AP-xx)
File: <caminho/relativo>:<linha ou início-fim>[, <outras linhas>][; <outro/arquivo>:<linhas>]
Description: <o que o código faz, citando o trecho relevante sem reproduzir segredos>
Impact: <consequência concreta>
Recommendation: <transformação proposta>

(demais findings, ordenados CRITICAL → HIGH → MEDIUM → LOW)

## Deprecated APIs

<lista com ocorrência, versão e substituto — ou "Nenhuma API deprecated identificada (verificado: ...)">

## Phase 3 Plan

<árvore alvo e principais movimentos>

## Contract Changes

<cada mudança observável que a Fase 3 fará e o motivo; ou "none">

---
Total: <n> findings
````

## Regras

- Caminhos relativos à raiz do projeto; linhas obtidas da leitura do arquivo.
- Cada ID do catálogo pode aparecer em mais de um finding quando as causas são distintas.
- Nunca copie valores de segredos para o relatório: cite o nome da variável e a linha.
- `Contract Changes` segue [contract-policy.md](contract-policy.md) e precisa ser completo: é o que o usuário aprova ao responder `y`.
- A linha da pergunta de confirmação é impressa na conversa, depois do relatório; não faz parte do arquivo.
