// Acesso a dados de usuários. `exec` permite rodar dentro de uma transação.
class UserModel {
    constructor(db) {
        this.db = db;
    }

    findByEmail(email, exec = this.db) {
        return exec.get('SELECT id, pass FROM users WHERE email = ?', [email]);
    }

    async create({ name, email, passwordHash }, exec = this.db) {
        const result = await exec.run(
            'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
            [name, email, passwordHash]
        );
        return result.lastID;
    }

    async deleteById(id, exec = this.db) {
        await exec.run('DELETE FROM users WHERE id = ?', [id]);
    }
}

module.exports = UserModel;
