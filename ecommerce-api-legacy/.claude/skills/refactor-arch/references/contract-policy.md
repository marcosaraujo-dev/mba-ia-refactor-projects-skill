# Política de contrato (Fases 2 e 3)

Define o que a refatoração pode mudar no comportamento observável. A Fase 2 usa esta política para escrever
`Contract Changes`; a Fase 3 não faz nenhuma mudança fora do que foi declarado.

## Regra geral

Preserve caminhos, métodos, status, nomes de campos e textos de mensagens, **salvo as exceções abaixo**.
**Nenhuma rota original é removida nem renomeada**, mesmo as perigosas: elas são protegidas.

Entrada que o original já rejeitava continua rejeitada com **o mesmo status e a mesma mensagem**, na mesma
ordem de checagem. Mensagem nova só para rejeição que antes não existia.

## Regra de fechamento (CRITICAL e HIGH)

**A Fase 3 fecha todo finding CRITICAL e HIGH. Não existe "parcial" nem "pendente" porque a correção muda o
contrato ou "quebraria os clientes atuais".** Se a correção exige mudança observável, a Fase 2 a declara em
`Contract Changes` e o usuário a aprova ao responder `y`; a Fase 3 a aplica.

**Aplique a `Recommendation` inteira.** Cada item da recomendação de um finding CRITICAL/HIGH é uma
correção a aplicar (ex.: "limpar dependentes **e** habilitar `PRAGMA foreign_keys=ON`"), com ou sem ORM.
Aplicar só parte do que o relatório recomenda é inconsistência: o relatório final lista cada item com o
arquivo onde foi aplicado, e o item não aplicado vira pendência explícita com motivo.

Só ficam como pendência, com motivo explícito:

1. Ação que o código não pode executar (rotacionar segredo já versionado, reescrever histórico do git).
2. Decisão de negócio que o código não responde. Mesmo assim aplique o comportamento mais seguro que preserve o
   status de sucesso original e declare-o (ex.: exclusão de registro com dependentes remove os dependentes na
   mesma transação, em vez de deixar órfãos).

MEDIUM e LOW cuja correção quebra clientes (paginar listagens, renomear campos, mudar o formato das respostas)
continuam como recomendação, marcados como parcial.

## Exceções permitidas, sempre declaradas

1. Remover da resposta senha, hash, segredo e configuração interna.
2. Endpoint administrativo, destrutivo em massa ou de execução arbitrária **continua existindo**, mas fica
   desabilitado por padrão e exige o token definido em `ADMIN_TOKEN`, enviado no header `X-Admin-Token`.
   Variável ausente, header ausente ou token errado: sempre **403**. Comparação em tempo constante.
   Execução de consulta enviada pelo cliente aceita, além disso, apenas leitura.
3. Atribuir papel privilegiado pelo cliente passa a exigir o mesmo token.
4. Rejeitar com 4xx entradas inválidas que antes causavam 500 ou corrompiam dados.
5. Respostas 500 deixam de expor o texto da exceção.
6. Acrescentar campo à resposta (nunca renomear) quando uma correção exigir.
7. **Autenticação nas rotas comuns (AP-09).** Toda rota que lê ou grava dados exige a credencial emitida pelo
   login do próprio projeto, enviada em `Authorization: Bearer <token>`. Ausente, inválida ou expirada:
   **401**. Ficam públicas apenas as rotas necessárias para obter a credencial (login e cadastro de conta) e as
   de descoberta/saúde (raiz, health), além das que já são protegidas por `X-Admin-Token`.
   - Se o projeto não tem login, não invente um sistema novo: aplique os itens 8 e 9 ao que existe.
8. **Autorização por dono e por papel (AP-09).** Recurso de um usuário específico (id no caminho, na query ou
   no corpo) só é acessado pelo próprio dono ou por privilegiado; outro usuário: **403**. Rota que opera sobre
   dados de todos os usuários ou altera dados compartilhados (catálogo, relatórios, listagem geral), quando o
   projeto distingue papéis, exige papel privilegiado (papel gravado no token assinado) ou `X-Admin-Token`; se
   não distingue papéis, basta a autenticação do item 7. Mensagem: a mesma já usada pelo projeto para acesso
   negado, ou `Acesso negado`.
9. **Identificação sem prova (AP-09).** Fluxo que reaproveita conta existente identificada só por e-mail ou
   id (ex.: checkout, "esqueci a senha") passa a exigir e verificar a senha: conta existente com senha
   ausente ou errada: **401**; conta nova continua sendo criada. Nenhuma senha padrão.

## Como declarar

Uma linha por mudança: rota, comportamento antes, comportamento depois, finding que a motivou.
Para o item 7, uma linha por rota (ou grupo de rotas) listando o que fica público.
