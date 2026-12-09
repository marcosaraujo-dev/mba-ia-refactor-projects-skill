from flask import jsonify

from controllers._request import json_body


class AuthController:
    def __init__(self, auth_service):
        self.auth = auth_service

    def login(self):
        data = json_body()
        return jsonify(self.auth.login(data.get('email'), data.get('password'))), 200
