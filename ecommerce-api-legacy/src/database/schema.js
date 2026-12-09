const { PAYMENT_STATUS } = require('../utils/constants');
const { hashPassword, unusablePasswordHash } = require('../services/passwordService');

const SCHEMA_SQL = `
    CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, pass TEXT);
    CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER);
    CREATE TABLE enrollments (
        id INTEGER PRIMARY KEY,
        user_id INTEGER REFERENCES users(id),
        course_id INTEGER REFERENCES courses(id)
    );
    CREATE TABLE payments (
        id INTEGER PRIMARY KEY,
        enrollment_id INTEGER REFERENCES enrollments(id),
        amount REAL,
        status TEXT
    );
    CREATE TABLE audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME);
`;

async function seedPassword(config) {
    return config.seedUserPassword
        ? hashPassword(config.seedUserPassword)
        : unusablePasswordHash();
}

async function initDb(db, config) {
    await db.exec('PRAGMA foreign_keys = ON');
    await db.exec(SCHEMA_SQL);

    const passwordHash = await seedPassword(config);
    await db.run(
        'INSERT INTO users (name, email, pass) VALUES (?, ?, ?)',
        ['Leonan', 'leonan@fullcycle.com.br', passwordHash]
    );
    await db.run("INSERT INTO courses (title, price, active) VALUES ('Clean Architecture', 997.00, 1), ('Docker', 497.00, 1)");
    await db.run('INSERT INTO enrollments (user_id, course_id) VALUES (1, 1)');
    await db.run(
        'INSERT INTO payments (enrollment_id, amount, status) VALUES (1, 997.00, ?)',
        [PAYMENT_STATUS.PAID]
    );
}

module.exports = { initDb };
