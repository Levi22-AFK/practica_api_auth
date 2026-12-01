from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

import db

load_dotenv()

# Registra un usuario con la contraseña cifrada
username = input("Username: ").strip()
password = input("Password: ")
rol = input("Rol (admin/editor): ").strip().lower()

if username == "" or password == "":
    print("El username y el password son obligatorios")
elif len(username) > 50:
    print("El username puede tener máximo 50 caracteres")
elif rol not in ("admin", "editor"):
    print("El rol debe ser admin o editor")
elif db.obtener_usuario(username) is not None:
    print("El usuario " + username + " ya existe")
else:
    db.crear_usuario(username, generate_password_hash(password), rol)
    print("Usuario " + username + " creado con rol " + rol)
