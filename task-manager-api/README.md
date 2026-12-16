# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env   # preencha SECRET_KEY e ADMIN_TOKEN
python seed.py
python app.py
```

Configuração por variáveis de ambiente (ver `.env.example`): `SECRET_KEY` (obrigatória com `APP_ENV=production`; em desenvolvimento, se ausente, é gerada a cada boot e os tokens não sobrevivem a reinício), `ADMIN_TOKEN`, `DATABASE_URI`, `CORS_ORIGINS`, `APP_HOST` (padrão `127.0.0.1`), `APP_PORT`, `FLASK_DEBUG` (padrão desligado), `TOKEN_TTL_SECONDS`, `EMAIL_*`.

## Autenticação

`POST /login` devolve um `token` assinado com expiração. Todas as rotas, exceto `GET /`, `GET /health`, `POST /login` e `POST /users`, exigem `Authorization: Bearer <token>` (401 se ausente, inválido ou expirado). Usuário comum acessa só os próprios recursos; `admin` e `manager` (privilegiados) acessam os de todos (403 `Acesso negado` caso contrário). Criar usuário com papel diferente de `user` e alterar `role` exigem o header `X-Admin-Token` igual a `ADMIN_TOKEN`.

## Estrutura

`routes/` (mapeamento e guardas) → `controllers/` (entrada/saída HTTP) → `validators/` e `services/` (regra e transação) → `models/` (entidades). `factory.py` é o composition root; `middleware/` guarda autenticação e tratamento central de erros.

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.
