# Playbook de refatoração — índice

Leia somente os arquivos que cobrem os findings do relatório.

| Anti-pattern | Transformação | Arquivo |
|---|---|---|
| AP-01 | T01 Consultas parametrizadas | [security.md](security.md) |
| AP-02 | T02 Segredos para configuração de ambiente | [security.md](security.md) |
| AP-04 | T03 Proteger endpoint administrativo | [security.md](security.md) |
| AP-05 | T04 Hash de senha e serialização segura | [security.md](security.md) |
| AP-09 | T05 Token assinado e controle de privilégio | [security.md](security.md) |
| AP-03 | T06 Dividir God Class em camadas | [architecture.md](architecture.md) |
| AP-06 | T07 Controller fino e service com a regra | [architecture.md](architecture.md) |
| AP-07 | T08 Factory e injeção de dependência | [architecture.md](architecture.md) |
| AP-08 | T09 Transação e integridade | [data-performance.md](data-performance.md) |
| AP-10 | T10 Eliminar N+1 | [data-performance.md](data-performance.md) |
| AP-11 | T11 Validação centralizada | [quality.md](quality.md) |
| AP-12 | T12 Tratamento de erro central | [quality.md](quality.md) |
| AP-13 | T13 Substituir APIs deprecated | [quality.md](quality.md) |
| AP-14, AP-15, AP-16 | T14 Constantes, nomes, limpeza e logging | [quality.md](quality.md) |

Ordem recomendada: T08 e T06 (esqueleto) → T02 → T12 → T01/T04/T03/T05 → T07/T09/T10/T11 → T13/T14.

Os exemplos usam Python e JavaScript; aplique a mesma ideia na linguagem do projeto.
