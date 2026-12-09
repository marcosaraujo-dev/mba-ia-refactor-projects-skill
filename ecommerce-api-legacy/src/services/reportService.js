const { PAYMENT_STATUS } = require('../utils/constants');

const UNKNOWN_STUDENT = 'Unknown';

class ReportService {
    constructor({ reportModel }) {
        this.reportModel = reportModel;
    }

    async financialReport() {
        const rows = await this.reportModel.listCourseEnrollments();
        const byCourse = new Map();

        for (const row of rows) {
            if (!byCourse.has(row.course_id)) {
                byCourse.set(row.course_id, { course: row.course_title, revenue: 0, students: [] });
            }
            if (row.enrollment_id !== null) this.addEnrollment(byCourse.get(row.course_id), row);
        }
        return [...byCourse.values()];
    }

    addEnrollment(courseData, row) {
        const hasPayment = row.payment_amount !== null;
        if (hasPayment && row.payment_status === PAYMENT_STATUS.PAID) {
            courseData.revenue += row.payment_amount;
        }
        courseData.students.push({
            student: row.user_name !== null ? row.user_name : UNKNOWN_STUDENT,
            paid: hasPayment ? row.payment_amount : 0
        });
    }
}

module.exports = ReportService;
