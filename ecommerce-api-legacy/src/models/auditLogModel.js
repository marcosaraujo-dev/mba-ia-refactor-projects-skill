function createAuditLogModel(db) {
    return {
        create: (action, connection = db) => connection.run(
            "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))", [action]),
    };
}

module.exports = { createAuditLogModel };
