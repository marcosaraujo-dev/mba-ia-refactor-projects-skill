# Notas — Python / Flask

## Auditoria
- `app.run(debug=True, host="0.0.0.0")` expõe o debugger interativo: AP-05.
- `CORS(app)` sem origens definidas: AP-12/uso inadequado de middleware; reporte conforme o risco.
- `sqlite3` com `check_same_thread=False` e conexão global: AP-07.
- Flask-SQLAlchemy: `relationship` lazy acessado em laço é N+1; `len(obj.children)` carrega tudo.
- `except:` sem tipo captura inclusive `KeyboardInterrupt`.

## Refatoração
- Application factory `create_app()`; blueprints em `routes/`; `register_blueprint` ou `add_url_rule` no composition root.
- `sqlite3` puro: conexão por requisição em `flask.g`, fechada em `teardown_appcontext`; schema e seed em módulo próprio, executados na factory.
- SQLAlchemy: manter `db = SQLAlchemy()` e `db.init_app(app)` (padrão da extensão, não é estado global problemático); sessão via `db.session`.
- Scripts que importam `app` (seed, CLI) continuam funcionando: exporte `app = create_app()` no entry point.
- Hash: `werkzeug.security`. Token: `itsdangerous`. Ambos já vêm com Flask.
- `request.get_json(silent=True)` evita 415/400 em HTML; mantenha o status e a mensagem originais.
- `debug` e `host` vindos da configuração, com padrão `False` e `127.0.0.1`.
- Se usar `.env`, `python-dotenv` só quando já for dependência do projeto.

## Execução
- Ambiente virtual fora do projeto ou em `.venv` ignorado; `pip install -r requirements.txt`.
- No Windows, defina `PYTHONUTF8=1` para evitar erro de codificação no console.
