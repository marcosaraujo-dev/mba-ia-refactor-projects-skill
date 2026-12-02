const sqlite3 = require('sqlite3');

function promisified(db) {
    const call = (method, sql, params) => new Promise((resolve, reject) => {
        db[method](sql, params, (error, result) => (error ? reject(error) : resolve(result)));
    });

    return {
        run: (sql, params = []) => new Promise((resolve, reject) => {
            // `function` é necessário para ler this.lastID e this.changes.
            db.run(sql, params, function onRun(error) {
                if (error) return reject(error);
                resolve({ lastID: this.lastID, changes: this.changes });
            });
        }),
        get: (sql, params = []) => call('get', sql, params),
        all: (sql, params = []) => call('all', sql, params),
        exec: (sql) => new Promise((resolve, reject) => {
            db.exec(sql, (error) => (error ? reject(error) : resolve()));
        }),
    };
}

// A conexão é única: toda operação passa por uma fila, para que nada se misture a uma transação em curso.
function createDatabase(filename) {
    const db = new sqlite3.Database(filename);
    const direct = promisified(db);
    let queue = Promise.resolve();

    const enqueue = (task) => {
        const result = queue.then(task);
        queue = result.catch(() => {});
        return result;
    };

    const runInTransaction = async (work) => {
        await direct.exec('BEGIN IMMEDIATE');
        try {
            const result = await work(direct);
            await direct.exec('COMMIT');
            return result;
        } catch (error) {
            await direct.exec('ROLLBACK');
            throw error;
        }
    };

    return {
        run: (sql, params) => enqueue(() => direct.run(sql, params)),
        get: (sql, params) => enqueue(() => direct.get(sql, params)),
        all: (sql, params) => enqueue(() => direct.all(sql, params)),
        exec: (sql) => enqueue(() => direct.exec(sql)),
        // `work` recebe a conexão da transação e deve usá-la em todas as consultas.
        transaction: (work) => enqueue(() => runInTransaction(work)),
        close: () => enqueue(() => new Promise((resolve, reject) => {
            db.close((error) => (error ? reject(error) : resolve()));
        })),
    };
}

module.exports = { createDatabase };
