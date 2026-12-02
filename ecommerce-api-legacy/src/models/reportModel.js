// Uma linha por matrícula; cursos sem matrícula aparecem uma vez, com enrollment_id nulo.
// Considera o primeiro pagamento de cada matrícula.
const ENROLLMENTS_BY_COURSE = `
    SELECT c.id AS course_id, c.title AS course_title,
           e.id AS enrollment_id,
           u.id AS user_id, u.name AS user_name,
           p.amount AS payment_amount, p.status AS payment_status
      FROM courses c
      LEFT JOIN enrollments e ON e.course_id = c.id
      LEFT JOIN users u ON u.id = e.user_id
      LEFT JOIN payments p ON p.id = (SELECT MIN(id) FROM payments WHERE enrollment_id = e.id)
     ORDER BY c.id, e.id
`;

function createReportModel(db) {
    return {
        listEnrollmentsByCourse: () => db.all(ENROLLMENTS_BY_COURSE),
    };
}

module.exports = { createReportModel };
