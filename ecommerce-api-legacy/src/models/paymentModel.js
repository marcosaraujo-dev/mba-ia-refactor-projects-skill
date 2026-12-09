class PaymentModel {
    constructor(db) {
        this.db = db;
    }

    create({ enrollmentId, amount, status }, exec = this.db) {
        return exec.run(
            'INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)',
            [enrollmentId, amount, status]
        );
    }

    deleteByUserId(userId, exec = this.db) {
        return exec.run(
            'DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)',
            [userId]
        );
    }
}

module.exports = PaymentModel;
