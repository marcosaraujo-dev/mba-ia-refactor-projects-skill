function createEnrollmentModel(db) {
    return {
        async create({ userId, courseId }, connection = db) {
            const { lastID } = await connection.run(
                'INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)', [userId, courseId]);
            return lastID;
        },
    };
}

module.exports = { createEnrollmentModel };
