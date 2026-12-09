const sqlite3 = require('sqlite3');

const IN_MEMORY = ':memory:';

// Wrapper com Promises sobre uma única conexão SQLite.
// Todas as chamadas passam por uma fila; dentro de `transaction` o callback
// recebe um executor direto, então nenhuma outra requisição interfere na transação.
class Database {
    constructor(filename = IN_MEMORY) {
        this.raw = new sqlite3.Database(filename);
        this.queue = Promise.resolve();
    }

    static executorFor(raw) {
        return {
            run: (sql, params = []) => new Promise((resolve, reject) => {
                raw.run(sql, params, function onDone(err) {
                    if (err) reject(err);
                    else resolve({ lastID: this.lastID, changes: this.changes });
                });
            }),
            get: (sql, params = []) => new Promise((resolve, reject) => {
                raw.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
            }),
            all: (sql, params = []) => new Promise((resolve, reject) => {
                raw.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
            }),
            exec: (sql) => new Promise((resolve, reject) => {
                raw.exec(sql, (err) => (err ? reject(err) : resolve()));
            })
        };
    }

    enqueue(task) {
        const result = this.queue.then(task);
        this.queue = result.catch(() => undefined);
        return result;
    }

    run(sql, params) { return this.enqueue(() => this.direct.run(sql, params)); }

    get(sql, params) { return this.enqueue(() => this.direct.get(sql, params)); }

    all(sql, params) { return this.enqueue(() => this.direct.all(sql, params)); }

    exec(sql) { return this.enqueue(() => this.direct.exec(sql)); }

    get direct() {
        if (!this.executor) this.executor = Database.executorFor(this.raw);
        return this.executor;
    }

    transaction(work) {
        return this.enqueue(async () => {
            await this.direct.exec('BEGIN');
            try {
                const result = await work(this.direct);
                await this.direct.exec('COMMIT');
                return result;
            } catch (error) {
                await this.direct.exec('ROLLBACK');
                throw error;
            }
        });
    }

    close() {
        return new Promise((resolve, reject) => {
            this.raw.close((err) => (err ? reject(err) : resolve()));
        });
    }
}

module.exports = Database;
