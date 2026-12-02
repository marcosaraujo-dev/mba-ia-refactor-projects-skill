# Política de contrato (Fases 2 e 3)

Define o que a refatoração pode mudar no comportamento observável. A Fase 2 usa esta política para escrever
`Contract Changes`; a Fase 3 não faz nenhuma mudança fora do que foi declarado.

## Regra geral

Preserve caminhos, métodos, status, nomes de campos e textos de mensagens. **Nenhuma rota original é removida
nem renomeada**, mesmo as perigosas: elas são protegidas.

Entrada que o original já rejeitava continua rejeitada com **o mesmo status e a mesma mensagem**, na mesma
ordem de checagem. Mensagem nova só para rejeição que antes não existia.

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

## O que vira pendência, não mudança

Exigir autenticação nas rotas comuns, paginar listagens, renomear campos ou mudar o formato das respostas
quebra os clientes atuais: registre como recomendação e marque o finding como parcial.

## Como declarar

Uma linha por mudança: rota, comportamento antes, comportamento depois, finding que a motivou.
