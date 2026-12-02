# Playbook — qualidade

## T11 Validação centralizada (AP-11)

```python
# antes: copiado em criar e atualizar, sem checar tipo
if preco < 0: ...
# depois
def validate_product(data):
    if not isinstance(data, dict):
        raise ValidationError("Dados inválidos")
    for field, message in REQUIRED_FIELDS:
        if field not in data:
            raise ValidationError(message)
    if not isinstance(data["price"], (int, float)) or isinstance(data["price"], bool) or data["price"] < 0:
        raise ValidationError("Preço inválido")
```

Mantenha as mensagens originais e a ordem das checagens. Converta query string com tratamento de erro (400).

## T12 Erro central (AP-12)

```python
# antes, em cada handler
try: ...
except Exception as e: return jsonify({"error": str(e)}), 500
# depois
class AppError(Exception):
    status = 400
class NotFoundError(AppError):
    status = 404

def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app(error):
        return jsonify({"error": str(error)}), error.status
    @app.errorhandler(HTTPException)
    def handle_http(error):
        return jsonify({"error": error.description}), error.code
    @app.errorhandler(Exception)
    def handle_unexpected(error):
        app.logger.exception("erro não tratado")
        return jsonify({"error": "Erro interno"}), 500
```

```js
const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
function errorHandler(error, req, res, next) {
  const status = error.status || 500;
  if (status >= 500) logger.error(error);
  res.status(status).send(status >= 500 ? 'Erro interno' : error.message);
}
```

Use o **formato de resposta que o projeto já devolve** (JSON ou texto, nomes dos campos).

## T13 APIs deprecated (AP-13)

```python
# antes
datetime.utcnow()
Model.query.get(id)
# depois
def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)   # mantém datas sem fuso já persistidas
db.session.get(Model, id)
```

```js
new Buffer(value)      // antes
Buffer.from(value)     // depois
```

Dependência deprecated no lockfile: atualize a dependência direta (verifique mudança de versão maior e teste),
regenerando o lockfile. Se não for seguro, registre como pendência.

## T14 Constantes, nomes, limpeza e logging (AP-14, AP-15, AP-16)

```python
# antes
if total > 10000: discount = total * 0.1
elif total > 5000: discount = total * 0.05
# depois
DISCOUNT_TIERS = ((10000, 0.10), (5000, 0.05), (1000, 0.02))
def discount_for(total):
    rate = next((rate for threshold, rate in DISCOUNT_TIERS if total > threshold), 0)
    return total * rate
```

```js
const { usr: name, eml: email } = req.body;     // nomes claros internamente; contrato inalterado
```

```python
logger = logging.getLogger(__name__)
logger.info("pedido criado", extra={"order_id": order.id})
```

- Use enum/constantes para status e papéis, em um único lugar.
- Apague imports, funções e módulos confirmadamente sem uso.
- Configure o logging uma vez, no entry point.
