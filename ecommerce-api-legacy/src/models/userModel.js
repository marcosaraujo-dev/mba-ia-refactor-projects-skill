function createUserModel(db) {
    return {
        findByEmail: (email, connection = db) =>
            connection.get('SELECT id FROM users WHERE email = ?', [email]),

        async create({ name, email, passwordHash }, connection = db) {
            const { lastID } = await connection.run(
                'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)', [name, email, passwordHash]);
            return lastID;
        },

        deleteById: (id, connection = db) => connection.run('DELETE FROM users WHERE id = ?', [id]),
    };
}

module.exports = { createUserModel };
