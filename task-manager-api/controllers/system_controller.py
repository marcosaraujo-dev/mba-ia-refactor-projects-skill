from flask import jsonify

from utils.clock import utc_now

API_NAME = 'Task Manager API'
API_VERSION = '1.0'


class SystemController:
    def health(self):
        return jsonify({'status': 'ok', 'timestamp': str(utc_now())})

    def index(self):
        return jsonify({'message': API_NAME, 'version': API_VERSION})
