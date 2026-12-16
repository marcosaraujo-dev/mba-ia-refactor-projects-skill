from flask import request


def json_body():
    """Corpo JSON como objeto; qualquer outra coisa (ausente, inválido, lista) vira None."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None
