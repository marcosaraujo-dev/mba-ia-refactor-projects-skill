# task-manager-api

API de Task Manager em Python/Flask, organizada em camadas MVC.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias. As senhas do seed são apenas para desenvolvimento.

## Configuração

Variáveis de ambiente, ou um arquivo `.env` (modelo em `.env.example`). Todas são opcionais em desenvolvimento.

| Variável | Padrão | Uso |
|---|---|---|
| `APP_ENV` | — | `production` torna `SECRET_KEY` obrigatória |
| `SECRET_KEY` | aleatória a cada boot | assina o token de login |
| `DATABASE_URL` | `sqlite:///tasks.db` | banco |
| `FLASK_DEBUG` | desligado | debugger; não use em rede |
| `HOST` / `PORT` | `127.0.0.1` / `5000` | bind de `python app.py` |
| `CORS_ORIGINS` | `*` | origens permitidas |
| `ADMIN_TOKEN` | vazio (nega) | header `X-Admin-Token` para atribuir `admin` ou `manager` |
| `TOKEN_MAX_AGE` | `3600` | validade do token, em segundos |
| `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD` | — | `NotificationService` |

## Estrutura

```
app.py          composition root (create_app)
config/         configuração do ambiente
routes/         método e caminho → controller
controllers/    entrada HTTP e resposta
services/       regras de negócio e transações
models/         entidades, consultas e serialização
middlewares/    erro central e token administrativo
utils/          constantes, validação, exceções
```
