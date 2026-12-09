class AuditLogModel {
    constructor(db) {
        this.db = db;
    }

    record(action, exec = this.db) {
        return exec.run(
            "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
            [action]
        );
    }
}

module.exports = AuditLogModel;
