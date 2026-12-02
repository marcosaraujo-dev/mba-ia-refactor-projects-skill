const { PAYMENT_STATUS, UNKNOWN_STUDENT, MESSAGES } = require('../config/constants');
const { withDatabaseMessage } = require('../utils/errors');

function buildFinancialReport(rows) {
    const courses = new Map();

    for (const row of rows) {
        if (!courses.has(row.course_id)) {
            courses.set(row.course_id, { course: row.course_title, revenue: 0, students: [] });
        }
        if (row.enrollment_id === null) continue;

        const course = courses.get(row.course_id);
        if (row.payment_status === PAYMENT_STATUS.PAID) course.revenue += row.payment_amount;
        course.students.push({
            student: row.user_id === null ? UNKNOWN_STUDENT : row.user_name,
            paid: row.payment_amount ?? 0,
        });
    }

    return [...courses.values()];
}

function createReportService({ models }) {
    return {
        async financialReport() {
            const rows = await withDatabaseMessage(MESSAGES.DATABASE_ERROR,
                () => models.reports.listEnrollmentsByCourse());
            return buildFinancialReport(rows);
        },
    };
}

module.exports = { createReportService, buildFinancialReport };
