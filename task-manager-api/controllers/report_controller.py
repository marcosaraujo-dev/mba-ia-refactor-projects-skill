from flask import jsonify

from middleware import auth


class ReportController:
    def __init__(self, report_service):
        self.service = report_service

    def summary_report(self):
        return jsonify(self.service.summary()), 200

    def user_report(self, user_id):
        user = self.service.get_user(user_id)
        auth.require_owner_or_privileged(user.id)
        return jsonify(self.service.user_report(user)), 200
