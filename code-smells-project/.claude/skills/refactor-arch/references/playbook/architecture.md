# Playbook — arquitetura

## T06 Dividir God Class (AP-03)

Passos: listar responsabilidades → um model por entidade → um service por caso de uso com regra →
um controller por recurso → routes só mapeando → composition root montando tudo.

```js
// antes
class Manager {
  constructor() { this.db = new Database(':memory:'); }
  initDb() { /* schema e seed */ }
  setupRoutes(app) { app.post('/orders', (req, res) => { /* SQL + regra + resposta */ }); }
}
// depois
// models/orderModel.js
module.exports = (db) => ({ create: (data) => db.run('INSERT INTO orders (user_id) VALUES (?)', [data.userId]) });
// services/orderService.js
module.exports = ({ orderModel }) => ({ place: async (input) => orderModel.create(input) });
// controllers/orderController.js
module.exports = ({ orderService }) => ({ create: async (req, res) => res.status(201).json(await orderService.place(req.body)) });
// routes/orderRoutes.js
module.exports = (controller) => express.Router().post('/orders', asyncHandler(controller.create));
```

Mova o código em passos pequenos, preservando comportamento; depois melhore.

## T07 Controller fino e service (AP-06)

```python
# antes (na rota ou no acesso a dados)
@bp.post("/orders")
def create_order():
    data = request.get_json()
    if not data.get("items"): return jsonify({"error": "..."}), 400
    total = 0
    for item in data["items"]:
        ...  # consulta, regra de estoque, cálculo, insert, "envio" de e-mail
    db.commit()
    return jsonify({"total": total}), 201

# depois
@bp.post("/orders")
def create_order():
    command = validate_order(request.get_json(silent=True))     # validators
    order = order_service.place(command)                          # regra + transação
    return jsonify({"total": order.total}), 201                   # apresentação

class OrderService:
    def __init__(self, orders, products, notifier):
        self.orders, self.products, self.notifier = orders, products, notifier
```

Regras puras (descontos, atraso, transições) viram funções ou métodos do model, testáveis sem banco.
Efeitos externos ficam atrás de uma interface (`notifier`), com implementação que apenas registra em log
quando não há integração real.

## T08 Factory e injeção de dependência (AP-07)

```python
# antes
db_connection = None
def get_db():
    global db_connection
    ...
# depois
def create_app(settings=None):
    app = Flask(__name__)
    settings = settings or Settings()
    database = Database(settings.database_path)      # conexão por requisição
    app.teardown_appcontext(database.close)
    register_routes(app, build_controllers(database, settings))
    register_error_handlers(app)
    return app
```

```js
function createApp({ config, db }) {
  const app = express();
  app.use(express.json());
  app.use(buildRoutes(buildControllers(buildServices(buildModels(db)), config)));
  app.use(errorHandler);
  return app;
}
```

- Entry point: carrega config, abre o banco, prepara o schema, cria o app e só então escuta a porta.
- Inicialização assíncrona precisa terminar antes de aceitar requisições.
- Cache global sem leitor: remover; com leitor: objeto injetado, com limite.
- Preserve o comando de boot original (o entry point antigo pode permanecer chamando a factory).
