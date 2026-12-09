# task-manager-api

API de Task Manager em Python/Flask (MVC em camadas: `routes` → `controllers` → `services` → `models`).

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env      # opcional; ajuste as variáveis
python seed.py            # popula tasks.db com usuários, categorias e tasks de exemplo
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000` (debug desligado por padrão). Rode o `seed.py` antes do primeiro boot,
caso contrário não haverá usuário para fazer login.

## Configuração (variáveis de ambiente)

Ver `.env.example`. Principais: `SECRET_KEY` (assina os tokens; sem ela, usa chave efêmera fora de produção e
**falha em produção** com `APP_ENV=production`), `ADMIN_TOKEN`, `TOKEN_TTL`, `DATABASE_URL`, `FLASK_DEBUG`, `HOST`,
`PORT`, `CORS_ORIGINS`, `SMTP_*`.

## Autenticação

1. `POST /login` com `{"email", "password"}` devolve `token` (assinado, com expiração).
2. Envie `Authorization: Bearer <token>` nas demais rotas. Públicas: `GET /`, `GET /health`, `POST /login`, `POST /users`.
3. Usuário comum acessa apenas os próprios recursos (usuário, tasks, relatório). Listagens gerais, `/tasks/search`,
   `/tasks/stats`, `/reports/summary` e escrita de categorias exigem papel `admin` ou o header `X-Admin-Token`
   (valor de `ADMIN_TOKEN`). Criar usuário com papel `admin`/`manager` exige `X-Admin-Token`.

Senhas antigas (MD5) continuam válidas e são regravadas com hash forte no primeiro login.

## Estrutura

```
app.py          composition root (create_app)      config.py   configuração por ambiente
routes/         método + caminho + guarda          controllers/ entrada/saída HTTP
services/       regra de negócio e transações      models/      entidades, consultas e serialização
middlewares/    autenticação e erro central        utils/       constantes, validadores, relógio
```
