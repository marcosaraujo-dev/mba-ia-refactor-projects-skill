# Análise de projeto (Fase 1)

## 1. Linguagem e runtime

| Sinal | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `*.py` | Python |
| `package.json`, `*.js`, `*.mjs` (`tsconfig.json`, `*.ts`) | JavaScript (TypeScript) |
| `pom.xml`, `build.gradle` | Java / Kotlin |
| `*.csproj`, `*.sln` | C# |
| `go.mod` | Go |
| `composer.json` | PHP |
| `Gemfile` | Ruby |

Versão: arquivo de versão (`.python-version`, `.nvmrc`, `engines`), manifesto ou runtime instalado.

## 2. Framework e dependências

- A versão vem do **lockfile**; sem lockfile, do manifesto (diga que é a faixa declarada).
- Confirme pelo import e pela inicialização no código, não só pelo manifesto.
- Marque dependência declarada e nunca importada, e import sem declaração.

| Sinal no código | Framework |
|---|---|
| `Flask(__name__)`, `Blueprint(` | Flask |
| `FastAPI(`, `APIRouter(` | FastAPI |
| `settings.py` com `INSTALLED_APPS` | Django |
| `express()`, `express.Router()` | Express |
| `@Module(`, `@Controller(` | NestJS |
| `@SpringBootApplication` | Spring Boot |
| `WebApplication.CreateBuilder` | ASP.NET Core |

## 3. Banco de dados

- Driver ou ORM importado: `sqlite3`, `SQLAlchemy`, `psycopg`, `pg`, `mysql2`, `mongoose`, `prisma`, `typeorm`.
- Tabelas: `CREATE TABLE`, `__tablename__`, classes de modelo, `schema.prisma`, migrations.
- Anote onde o schema é criado, onde há seed e se o banco é arquivo, memória ou servidor.

## 4. Domínio

Deduza das tabelas, das rotas e dos nomes das entidades. Uma linha: tipo de sistema e entidades principais.
O README do projeto ajuda, mas o código prevalece.

## 5. Arquitetura atual

| Classificação | Sinais |
|---|---|
| Monólito sem camadas | Rotas, SQL e regra de negócio nos mesmos arquivos |
| God Class | Uma classe ou módulo registra rotas, acessa dados e decide regras |
| Camadas nominais | Existem pastas (`models`, `routes`...), mas rotas contêm regra, serialização e consultas |
| MVC parcial | Há separação real em parte das camadas; liste o que falta |
| MVC / camadas | Rotas finas, controllers, models isolados, config e erros centralizados |

Para classificar, responda: onde está o roteamento? a regra de negócio? o acesso a dados? a configuração?
o tratamento de erro? como as dependências são criadas (injeção ou import global)? há testes?

## 6. Inventário de rotas

Para cada rota: método, caminho (com prefixos de router/blueprint), handler, `arquivo:linha`,
parâmetros e corpo esperados, status possíveis. Inclua rotas registradas fora do padrão
(chamadas diretas no entry point, rotas dentro de classes).

## 7. Como executar

Descubra e anote: comando de instalação, passos de preparação (seed, migrations), comando de boot,
porta e se o banco é recriado a cada execução. Fontes: README, scripts do manifesto, entry point.

## 8. Contagem

"Source files" conta arquivos de código da aplicação (sem dependências, build, testes de terceiros ou a skill).
Se arquivos vazios ou `__init__` forem desconsiderados, diga quantos.
