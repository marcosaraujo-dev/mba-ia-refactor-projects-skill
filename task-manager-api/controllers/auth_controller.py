from flask import current_app, jsonify, request

from services import auth_service


def login():
    user = auth_service.authenticate(request.get_json())
    token_service = current_app.extensions['token_service']
    return jsonify({
        'message': 'Login realizado com sucesso',
        'user': user.to_dict(),
        'token': token_service.issue(user.id),
    }), 200
