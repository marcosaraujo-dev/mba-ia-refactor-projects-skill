# Arquitetura alvo: MVC (Fase 3)

## Camadas

| Camada | Responsabilidade | Pode depender de | Não pode |
|---|---|---|---|
| `config` | Ler ambiente, valores padrão seguros, constantes de configuração | — | Conter segredo real |
| `models` | Entidades e acesso a dados; consultas parametrizadas; serialização segura | `config`, banco | Conhecer HTTP, request ou response |
| `services` (quando houver regra) | Regra de negócio, transação, integrações | `models`, `config` | Conhecer HTTP |
| `controllers` | Ler a entrada já roteada, validar, chamar service/model, montar resposta e status | `services`, `models`, `validators` | SQL, regra de negócio |
| `views` / `routes` | Mapear método e caminho para o controller; formato de apresentação | `controllers` | Lógica |
| `middlewares` | Erro central, autenticação, logging | `config` | Regra de domínio |
| entry point | Composition root: criar config, banco, dependências, registrar rotas e middlewares | todas | Regra, SQL |

Em API REST, a "View" é o roteamento mais a serialização da resposta.

## Estrutura de referência

Adapte nomes às convenções da linguagem e preserve o comando de execução do projeto.

```
src/  (ou a raiz, se o projeto já for assim)
├── config/
├── models/        um arquivo por entidade
├── services/      um por caso de uso ou domínio com regra
├── controllers/   um por recurso
├── routes/ ou views/
├── middlewares/
├── utils/         apenas o que é genérico e usado
└── app            composition root (factory)
```

## Decisões obrigatórias

- **Configuração** vem de variáveis de ambiente. Segredo sem valor definido: gerar aleatório em desenvolvimento
  e falhar na inicialização em produção. Fornecer `.env.example`.
- **Injeção de dependência** por parâmetro ou factory. Nada de conexão global reatribuída; use o ciclo de vida
  do framework (contexto de requisição, pool) ou uma instância criada no composition root.
- **Erros**: exceções de aplicação com status, um handler central, resposta no mesmo formato que o projeto já usa,
  sem detalhes internos; o detalhe vai para o log. Erros do cliente (JSON inválido, rota inexistente) mantêm 4xx.
- **Logging** com o recurso padrão da stack, com nível; nunca senha, token ou cartão.
- **Transação** envolvendo toda operação de múltiplas escritas.
- **Validação** em um lugar por recurso, compartilhada entre criar e atualizar.
- **Dependências novas** somente se indispensáveis e gratuitas; prefira o que a stack já traz.

## Compatibilidade de contrato

Siga [contract-policy.md](contract-policy.md) e o `Contract Changes` aprovado.

## Projeto que já tem camadas

Mantenha pastas e nomes válidos. Acrescente o que falta (em geral `config`, `controllers`, `services`,
`middlewares`), esvazie as rotas movendo regra e consulta, use o que já existe e está sem uso
(helpers, métodos do model) e apague o que continuar morto.

## Pronto quando

- `controllers` existe como camada própria, um por recurso, mesmo em projeto que já tinha `routes` e `services`:
  `routes` só mapeia método, caminho e guardas de acesso para o controller; não leia o corpo nem monte a resposta nelas.
- Nenhum SQL/consulta ou regra em `routes`; nenhum objeto HTTP em `models` e `services`.
- Nenhum segredo no código. Handler de erro único. Entry point curto e identificável.
