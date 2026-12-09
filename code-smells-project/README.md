# code-smells-project

API de E-commerce em Python/Flask, refatorada para camadas MVC (relatório: `../reports/audit-project-1.md`).

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000` (`HOST` e `PORT` configuráveis). O banco SQLite (`loja.db`) é criado
no primeiro boot, com produtos e usuários de exemplo. Variáveis de ambiente: ver `.env.example`.

Contas de exemplo: `admin@loja.com` / `admin123` (admin) e `joao@email.com` / `123456` (cliente).

## Estrutura

```
app.py          composition root (create_app)
config.py       configuração por variáveis de ambiente
constants.py    categorias, status, limites, faixas de desconto
database.py     conexão por requisição, schema, seed
routes/         tabela de rotas com a guarda de acesso de cada uma
controllers/    handlers finos (HTTP → service)
validators/     validação de entrada
services/       regras de negócio e transações
models/         SQL parametrizado
middlewares/    autenticação/autorização e tratamento de erro central
```

## Autenticação

- `POST /login` devolve `token` (válido por `TOKEN_TTL_SECONDS`); envie `Authorization: Bearer <token>`.
- Públicas: `/`, `/health`, `POST /login`, `POST /usuarios`.
- Rotas de catálogo (escrita), `GET /usuarios`, `GET /pedidos`, `PUT /pedidos/<id>/status` e relatórios exigem usuário `admin`.
- Recursos de um usuário (`/usuarios/<id>`, `/pedidos/usuario/<id>`, `POST /pedidos`) só pelo dono ou admin.
- `X-Admin-Token` (valor de `ADMIN_TOKEN`) também vale como credencial administrativa.
- `/admin/reset-db` e `/admin/query` (somente SELECT) exigem `X-Admin-Token`; sem `ADMIN_TOKEN` definido, respondem 403.

## Pendências fora do código

- O valor antigo de `SECRET_KEY` esteve versionado no código: rotacione-o em qualquer ambiente que o tenha usado.
