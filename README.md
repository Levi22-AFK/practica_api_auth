# Práctica 3 - Autenticación y autorización con JWT en Flask

- Apellidos: Chima Quispe
- Nombres: Jehu Levi
- Paralelo: B
- CI: 9884282
- Fecha: 30/11/2026

## Descripción

API en Flask con el CRUD de estudiantes de la práctica 2 (relacionados con carreras).
Se agregó la tabla `usuarios` para iniciar sesión con JWT y dar permisos según el rol:

- Sin token: solo puede consultar (GET).
- editor: puede consultar, crear (POST) y editar (PUT).
- admin: puede hacer todo, incluido eliminar (DELETE).

## Requisitos

- Python 3.10 o superior
- XAMPP
- VS Code con Thunder Client

## Pasos para ejecutar

1. Iniciar MySQL en XAMPP.
2. En phpMyAdmin crear la base de datos `academico`, seleccionarla y en Importar subir el archivo `academico.sql`.
3. Crear y activar el entorno virtual:
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
4. Instalar las librerías:
   ```
   pip install -r requirements.txt
   ```
5. Crear el archivo `.env` (se puede copiar `.env.example`) y poner una clave en JWT_SECRET:
   ```
   DB_HOST=localhost
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=
   DB_NAME=academico
   JWT_SECRET=una_clave_secreta_larga
   ```
6. Ejecutar:
   ```
   python app.py
   ```
   La API queda en http://127.0.0.1:5000

Para registrar otro usuario con la contraseña cifrada se ejecuta `python crear_usuario.py` y el programa pide el username, el password y el rol.

## Usuarios de prueba

| username | password | rol |
|---|---|---|
| admin | admin123 | admin |
| editor | editor123 | editor |

## Rutas

| Ruta | Método | Función | Acceso |
|---|---|---|---|
| /api/login | POST | login | Público |
| /api/estudiantes | GET | listar_estudiantes | Público |
| /api/estudiantes | POST | crear_estudiante | editor, admin |
| /api/estudiantes/<id> | PUT | editar_estudiante | editor, admin |
| /api/estudiantes/<id> | DELETE | eliminar_estudiante | admin |

## Pruebas en Thunder Client

1. Hacer POST a `/api/login` con `{"username": "admin", "password": "admin123"}` y copiar el access_token (dura 30 minutos).
2. En las rutas protegidas ir a Auth > Bearer y pegar el token.
3. Body de ejemplo para POST y PUT:
   ```json
   {"nombre": "Juan", "apellido": "Pérez", "correo": "juan.perez@gmail.com", "carrera_id": 2}
   ```

Las capturas están en la carpeta `capturas/`: login, consulta, creación, edición, eliminación y los errores 400, 401, 403, 404 y 409.
