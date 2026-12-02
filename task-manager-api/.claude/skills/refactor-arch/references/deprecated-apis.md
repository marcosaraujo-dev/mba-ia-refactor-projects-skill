# APIs e dependências deprecated (AP-13)

## Método

1. Compare o código com a **versão detectada** do runtime e das bibliotecas.
2. Procure `"deprecated"` no lockfile e avisos na instalação.
3. Quando possível, execute com avisos ligados (`python -W default`, `node --trace-deprecation`) durante a linha de base.
4. Para biblioteca fora desta tabela, consulte a documentação oficial antes de afirmar. Sem confirmação, não reporte.
5. Diferencie **deprecated** (há aviso oficial) de **legado/desatualizado** (funciona, sem aviso) e diga qual é.

## Tabela

| Ecossistema | Obsoleto | Desde | Equivalente moderno |
|---|---|---|---|
| Python | `datetime.utcnow()`, `datetime.utcfromtimestamp()` | 3.12 | `datetime.now(timezone.utc)`; se o banco guarda datas sem fuso, `.replace(tzinfo=None)` |
| Python | `asyncio.get_event_loop()` sem loop ativo | 3.12 | `asyncio.run()` / `get_running_loop()` |
| Python | módulos `imp`, `distutils` | removidos em 3.12 | `importlib`, `setuptools`/`packaging` |
| SQLAlchemy | `Model.query.get(id)` (legado) | 2.0 | `db.session.get(Model, id)` |
| SQLAlchemy | `Model.query...` (estilo legado) | 2.0 | `db.session.execute(db.select(Model))` |
| Flask | `before_first_request`, `FLASK_ENV` | removidos em 2.3 | inicialização na factory, `--debug` / `FLASK_DEBUG` |
| Flask | `flask.json.JSONEncoder` | removido em 2.3 | `app.json` provider |
| Node | `new Buffer()` | 6 | `Buffer.from()` / `Buffer.alloc()` |
| Node | `url.parse()` | 11 (documentação) | `new URL()` |
| Node | `util.isArray`, `util._extend` | 4–22 | `Array.isArray`, spread |
| Node | `crypto.createCipher` | 10 | `crypto.createCipheriv` |
| Express | `req.param()`, `res.send(status)`, `app.del()` | 4 | `req.params/body/query`, `res.sendStatus()`, `app.delete()` |
| Express | `body-parser` separado | 4.16 | `express.json()`, `express.urlencoded()` |
| npm | pacotes com campo `deprecated` no lockfile | — | atualizar a dependência direta que os traz |

## No relatório

Informe a API encontrada, onde, desde quando é obsoleta e o substituto. Para dependência transitiva,
indique a dependência direta responsável. Sem nada encontrado, escreva isso na seção `Deprecated APIs`.
