import os

import mysql.connector
from mysql.connector import Error


def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "academico")
    )


# ESTUDIANTES

def listar_estudiantes():
    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute("""
                SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id, c.nombre AS carrera
                FROM estudiantes e
                INNER JOIN carreras c ON c.id = e.carrera_id
                ORDER BY e.id
            """)
            return cur.fetchall()
    finally:
        con.close()


def obtener_estudiante(id):
    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute("""
                SELECT e.id, e.nombre, e.apellido, e.correo, e.carrera_id, c.nombre AS carrera
                FROM estudiantes e
                INNER JOIN carreras c ON c.id = e.carrera_id
                WHERE e.id = %s
            """, (id,))
            return cur.fetchone()
    finally:
        con.close()


def obtener_carrera(id):
    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute("SELECT id, nombre FROM carreras WHERE id = %s", (id,))
            return cur.fetchone()
    finally:
        con.close()


def existe_correo(correo, id_actual=0):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("SELECT id FROM estudiantes WHERE correo = %s AND id != %s", (correo, id_actual))
            return cur.fetchone() is not None
    finally:
        con.close()


def crear_estudiante(nombre, apellido, correo, carrera_id):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("INSERT INTO estudiantes (nombre, apellido, correo, carrera_id) VALUES (%s, %s, %s, %s)",
                        (nombre, apellido, correo, carrera_id))
            nuevo_id = cur.lastrowid
        con.commit()
        return nuevo_id
    except Error:
        con.rollback()
        raise
    finally:
        con.close()


def actualizar_estudiante(id, nombre, apellido, correo, carrera_id):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("UPDATE estudiantes SET nombre = %s, apellido = %s, correo = %s, carrera_id = %s WHERE id = %s",
                        (nombre, apellido, correo, carrera_id, id))
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        con.close()


def eliminar_estudiante(id):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("DELETE FROM estudiantes WHERE id = %s", (id,))
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        con.close()


# USUARIOS

def obtener_usuario(username):
    con = get_connection()
    try:
        with con.cursor(dictionary=True) as cur:
            cur.execute("SELECT id, username, password_hash, rol FROM usuarios WHERE username = %s", (username,))
            return cur.fetchone()
    finally:
        con.close()


def crear_usuario(username, password_hash, rol):
    con = get_connection()
    try:
        with con.cursor() as cur:
            cur.execute("INSERT INTO usuarios (username, password_hash, rol) VALUES (%s, %s, %s)",
                        (username, password_hash, rol))
        con.commit()
    except Error:
        con.rollback()
        raise
    finally:
        con.close()
