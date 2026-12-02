function createCourseModel(db) {
    return {
        findActiveById: (id, connection = db) =>
            connection.get('SELECT id, title, price FROM courses WHERE id = ? AND active = 1', [id]),
    };
}

module.exports = { createCourseModel };
