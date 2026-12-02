# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, já com produtos e usuários de exemplo. Senhas são gravadas com hash; um `loja.db` antigo, com senhas em texto puro, é convertido no boot.

## Configuração

Variáveis de ambiente (veja `.env.example`, que não é carregado automaticamente):

| Variável | Padrão | Uso |
|---|---|---|
| `APP_ENV` | `producao` (apenas informativo) | Declarada como `production`/`producao`, exige `SECRET_KEY` e gera senhas de seed aleatórias |
| `SECRET_KEY` | aleatória | Chave do Flask |
| `DEBUG` | `false` | Modo debug |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | Endereço do servidor; use `HOST=0.0.0.0` para expor na rede |
| `DATABASE_PATH` | `loja.db` | Arquivo do banco |
| `ADMIN_TOKEN` | vazio | Habilita `/admin/*`, enviado no header `X-Admin-Token` |
| `CORS_ORIGINS` | qualquer origem | Lista separada por vírgula |
| `SEED_ADMIN_PASSWORD`, `SEED_JOAO_PASSWORD`, `SEED_MARIA_PASSWORD` | senhas de demonstração | Usadas ao popular um banco vazio |

`POST /admin/query` aceita apenas uma consulta de leitura.

## Estrutura

```
app.py              ponto de entrada
src/factory.py      composition root
src/routes/         método e caminho -> controller
src/controllers/    entrada e resposta HTTP
src/validators/     validação de entrada
src/services/       regras de negócio e transações
src/models/         acesso a dados
src/database/       conexão, schema e seed
src/middlewares/    token administrativo
src/config.py       variáveis de ambiente
src/constants.py    valores de domínio
src/errors.py       exceções e handler central
```
