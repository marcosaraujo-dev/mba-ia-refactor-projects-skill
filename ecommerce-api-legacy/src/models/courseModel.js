class CourseModel {
    constructor(db) {
        this.db = db;
    }

    findActiveById(id, exec = this.db) {
        return exec.get('SELECT * FROM courses WHERE id = ? AND active = 1', [id]);
    }
}

module.exports = CourseModel;
