from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt


def rol_requerido(*roles):
    def decorador(funcion):
        @wraps(funcion)
        def envoltura(*args, **kwargs):
            rol = get_jwt().get("rol")
            if rol not in roles:
                return jsonify({"error": "No tiene permiso para realizar esta acción"}), 403
            return funcion(*args, **kwargs)
        return envoltura
    return decorador
