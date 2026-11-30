import os
import re
from datetime import timedelta

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_jwt_extended import JWTManager, create_access_token, jwt_required
from mysql.connector import Error
from werkzeug.security import check_password_hash

import db
from auth import rol_requerido

load_dotenv()

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = os.environ["JWT_SECRET"]
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)
app.json.ensure_ascii = False  # para que los acentos salgan bien en el JSON
app.json.sort_keys = False

jwt = JWTManager(app)


# Mensajes cuando hay problemas con el token
@jwt.unauthorized_loader
def sin_token(motivo):
    return jsonify({"error": "Se requiere un token de acceso"}), 401


@jwt.invalid_token_loader
def token_invalido(motivo):
    return jsonify({"error": "Token inválido"}), 401


@jwt.expired_token_loader
def token_expirado(jwt_header, jwt_payload):
    return jsonify({"error": "El token expiró, vuelva a iniciar sesión"}), 401


# VALIDACIONES

def leer_datos():
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        return None
    return {
        "nombre": str(datos.get("nombre") or "").strip(),
        "apellido": str(datos.get("apellido") or "").strip(),
        "correo": str(datos.get("correo") or "").strip().lower(),
        "carrera_id": datos.get("carrera_id"),
    }


def validar_estudiante(datos, id_actual=0):
    # devuelve (mensaje, codigo) si hay un error, o None si todo esta bien
    if datos is None:
        return "Debe enviar los datos en formato JSON", 400

    faltan = []
    for campo in ["nombre", "apellido", "correo", "carrera_id"]:
        if datos[campo] in ("", None):
            faltan.append(campo)
    if faltan:
        return "Faltan campos obligatorios: " + ", ".join(faltan), 400

    if len(datos["nombre"]) > 80 or len(datos["apellido"]) > 80:
        return "El nombre y el apellido pueden tener máximo 80 caracteres", 400
    if len(datos["correo"]) > 120 or not re.match(r"^[\w\.-]+@[\w\.-]+\.\w+$", datos["correo"]):
        return "El correo no tiene un formato válido", 400

    try:
        datos["carrera_id"] = int(datos["carrera_id"])
    except (ValueError, TypeError):
        return "carrera_id debe ser un número", 400
    if db.obtener_carrera(datos["carrera_id"]) is None:
        return "La carrera no existe", 400

    if db.existe_correo(datos["correo"], id_actual):
        return "Ese correo ya está registrado", 409
    return None


# LOGIN

@app.route("/api/login", methods=["POST"])
def login():
    datos = request.get_json(silent=True) or {}
    username = str(datos.get("username") or "").strip()
    password = str(datos.get("password") or "")
    if username == "" or password == "":
        return jsonify({"error": "Debe enviar username y password"}), 400

    usuario = db.obtener_usuario(username)
    if usuario is None or not check_password_hash(usuario["password_hash"], password):
        return jsonify({"error": "Usuario o contraseña incorrectos"}), 401

    token = create_access_token(identity=usuario["username"], additional_claims={"rol": usuario["rol"]})
    return jsonify(access_token=token), 200


# ESTUDIANTES

@app.route("/api/estudiantes", methods=["GET"])
def listar_estudiantes():
    estudiantes = db.listar_estudiantes()
    return jsonify(estudiantes), 200


@app.route("/api/estudiantes", methods=["POST"])
@jwt_required()
@rol_requerido("editor", "admin")
def crear_estudiante():
    datos = leer_datos()
    error = validar_estudiante(datos)
    if error:
        return jsonify({"error": error[0]}), error[1]
    try:
        nuevo_id = db.crear_estudiante(datos["nombre"], datos["apellido"], datos["correo"], datos["carrera_id"])
    except Error as e:
        if e.errno == 1062:
            return jsonify({"error": "Ese correo ya está registrado"}), 409
        return jsonify({"error": "Error en la base de datos: " + str(e)}), 500
    estudiante = db.obtener_estudiante(nuevo_id)
    return jsonify({"mensaje": "Estudiante creado correctamente", "estudiante": estudiante}), 201


@app.route("/api/estudiantes/<int:id>", methods=["PUT"])
@jwt_required()
@rol_requerido("editor", "admin")
def editar_estudiante(id):
    if db.obtener_estudiante(id) is None:
        return jsonify({"error": "El estudiante no existe"}), 404
    datos = leer_datos()
    error = validar_estudiante(datos, id)
    if error:
        return jsonify({"error": error[0]}), error[1]
    try:
        db.actualizar_estudiante(id, datos["nombre"], datos["apellido"], datos["correo"], datos["carrera_id"])
    except Error as e:
        if e.errno == 1062:
            return jsonify({"error": "Ese correo ya está registrado"}), 409
        return jsonify({"error": "Error en la base de datos: " + str(e)}), 500
    estudiante = db.obtener_estudiante(id)
    return jsonify({"mensaje": "Estudiante actualizado correctamente", "estudiante": estudiante}), 200


@app.route("/api/estudiantes/<int:id>", methods=["DELETE"])
@jwt_required()
@rol_requerido("admin")
def eliminar_estudiante(id):
    if db.obtener_estudiante(id) is None:
        return jsonify({"error": "El estudiante no existe"}), 404
    try:
        db.eliminar_estudiante(id)
    except Error as e:
        return jsonify({"error": "Error en la base de datos: " + str(e)}), 500
    return jsonify({"mensaje": "Estudiante eliminado correctamente"}), 200


# ERRORES

@app.errorhandler(404)
def no_encontrado(e):
    return jsonify({"error": "Ruta no encontrada"}), 404


@app.errorhandler(405)
def metodo_no_permitido(e):
    return jsonify({"error": "Método no permitido"}), 405


if __name__ == "__main__":
    app.run(debug=True)
