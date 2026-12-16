# Playbook — dados e desempenho

## T09 Transação e integridade (AP-08)

```python
# antes
cursor.execute("INSERT INTO orders ...")
cursor.execute("UPDATE products SET stock = stock - ? ...")   # falha aqui deixa pedido parcial
db.commit()
# depois
with connection:                       # commit no sucesso, rollback na exceção
    order_id = orders.insert(connection, data)
    if not products.decrease_stock(connection, product_id, quantity):
        raise BusinessError("Estoque insuficiente")
```

Verificação e baixa atômicas: `UPDATE ... SET stock = stock - ? WHERE id = ? AND stock >= ?` e confira `rowcount`.
Considere itens repetidos no mesmo pedido.

```js
await db.run('BEGIN IMMEDIATE');
try { /* escritas */ await db.run('COMMIT'); }
catch (error) { await db.run('ROLLBACK'); throw error; }
```

Em conexão única compartilhada (SQLite), serialize as transações (fila/mutex) para que requisições
concorrentes não se misturem.

- Exclusão com dependentes: apague ou desvincule na mesma transação, ou use chave estrangeira com
  `ON DELETE`. Decida pelo comportamento menos destrutivo para histórico financeiro e declare.

### SQLite: habilitar as chaves estrangeiras (obrigatório, com ou sem ORM)

SQLite **ignora** `FOREIGN KEY` enquanto `PRAGMA foreign_keys=ON` não for executada, e a pragma vale **por
conexão**. Declarar a FK no schema/modelo não basta. A limpeza de dependentes (`UPDATE ... NULL`, `DELETE`)
continua obrigatória; a pragma é a rede de segurança que impede órfãos por qualquer outro caminho.

```python
# sqlite3 direto: na função que abre a conexão
conexao.execute("PRAGMA foreign_keys = ON")

# SQLAlchemy / Flask-SQLAlchemy: listener de conexão, registrado uma vez (ex.: database.py)
import sqlite3
from sqlalchemy import event
from sqlalchemy.engine import Engine

@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, _record):
    if isinstance(dbapi_connection, sqlite3.Connection):   # não afeta outros bancos
        dbapi_connection.execute("PRAGMA foreign_keys=ON")
```

```js
await db.exec('PRAGMA foreign_keys = ON');   // driver sqlite: logo após abrir a conexão
```

Antes de ligar, confira que seed e rotas gravam e apagam em ordem compatível com as FKs (pai antes do filho
ao inserir, filho antes do pai ao apagar); senão a pragma derruba fluxos que hoje passam. Um ORM não
dispensa isto: o finding AP-08 só está fechado quando a pragma está ativa no código.

## T10 Eliminar N+1 (AP-10)

```python
# antes
for order in orders:
    items = query("SELECT * FROM items WHERE order_id = ?", order.id)
    for item in items:
        product = query("SELECT name FROM products WHERE id = ?", item.product_id)
# depois: uma consulta com JOIN e agrupamento em memória
rows = query("""SELECT o.id, i.product_id, p.name, i.quantity
                FROM orders o LEFT JOIN items i ON i.order_id = o.id
                LEFT JOIN products p ON p.id = i.product_id ORDER BY o.id, i.id""")
```

```python
# ORM
tasks = db.session.execute(db.select(Task).options(joinedload(Task.user), joinedload(Task.category))).scalars().all()
# contagens por grupo
db.session.execute(db.select(Task.category_id, db.func.count()).group_by(Task.category_id))
```

```js
// antes: callbacks aninhados com contadores
// depois: uma consulta
const rows = await db.all(`SELECT c.id, c.title, u.name, p.amount, p.status FROM courses c
  LEFT JOIN enrollments e ON e.course_id = c.id LEFT JOIN users u ON u.id = e.user_id
  LEFT JOIN payments p ON p.enrollment_id = e.id ORDER BY c.id, e.id`);
```

Preserve a ordem e o formato do resultado, inclusive pais sem filhos (`LEFT JOIN`).
