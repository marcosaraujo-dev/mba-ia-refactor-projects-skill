from flask import jsonify

from middlewares.auth import ensure_self_or_privileged


class ReportController:
    def __init__(self, report_service):
        self.reports = report_service

    def summary(self):
        return jsonify(self.reports.summary()), 200

    def user_report(self, user_id):
        ensure_self_or_privileged(user_id)
        user = self.reports.get_user(user_id)
        return jsonify(self.reports.user_report(user)), 200
