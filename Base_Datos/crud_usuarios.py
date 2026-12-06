import re
import sqlite3
from Base_Datos.conexion import obtener_conexion

# Límites alineados con Base_Datos/conexion.py
MIN_USERNAME = 3
MAX_USERNAME = 30
MIN_HASH = 10
MAX_HASH = 256
MAX_PERMISOS = 300

# Caracteres seguros para username (letras, números, punto, guion y guion bajo)
PATRON_USERNAME = re.compile(r"^[A-Za-z0-9._-]+$")


def _validar_hash(password_hash: str) -> bool:
    """Valida formato básico salt_hex:hash_hex y longitud permitida."""
    if not isinstance(password_hash, str) or not (MIN_HASH <= len(password_hash) <= MAX_HASH):
        return False
    if ":" not in password_hash:
        return False
    partes = password_hash.split(":")
    return len(partes) == 2 and all(len(p) > 0 for p in partes)


def crear_usuario(
    username: str,
    password_hash: str,
    empleado_id: int,
    rol_id: int,
) -> int | None:
    """Crea un usuario validando username, formato de hash y llaves foráneas."""
    if not isinstance(username, str):
        print("[Aviso] El nombre de usuario debe ser un texto.")
        return None

    username_limpio = username.strip()
    if not (MIN_USERNAME <= len(username_limpio) <= MAX_USERNAME):
        print(f"[Aviso] El username debe tener entre {MIN_USERNAME} y {MAX_USERNAME} caracteres.")
        return None

    if not PATRON_USERNAME.match(username_limpio):
        print("[Aviso] El username solo puede contener letras, números, '.', '_' o '-'.")
        return None

    if not _validar_hash(password_hash):
        print("[Aviso] El hash de contraseña no tiene un formato o longitud válidos.")
        return None

    if isinstance(empleado_id, bool) or not isinstance(empleado_id, int) or empleado_id <= 0:
        print("[Aviso] 'empleado_id' debe ser un entero positivo.")
        return None

    if isinstance(rol_id, bool) or not isinstance(rol_id, int) or rol_id <= 0:
        print("[Aviso] 'rol_id' debe ser un entero positivo.")
        return None

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        # Consulta parametrizada con '?' para prevenir inyección SQL
        cursor.execute(
            """
            INSERT INTO usuarios (username, password_hash, empleado_id, rol_id)
            VALUES (?, ?, ?, ?);
            """,
            (username_limpio, password_hash, empleado_id, rol_id),
        )
        conexion.commit()
        return cursor.lastrowid

    except sqlite3.IntegrityError:
        # Falla si username ya existe, empleado_id ya tiene usuario, rol_id no existe o falla CHECK
        if conexion is not None:
            conexion.rollback()
        print("[Error] No se pudo crear el usuario (username duplicado, empleado ya asignado o rol inválido).")
        return None
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] Error de base de datos al crear el usuario.")
        return None
    finally:
        if conexion is not None:
            conexion.close()


def obtener_usuario_por_username(username: str) -> dict | None:
    """Busca un usuario por username e incluye información de su rol y permisos."""
    if not isinstance(username, str):
        return None

    username_limpio = username.strip()
    if not (1 <= len(username_limpio) <= MAX_USERNAME):
        return None

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            SELECT
                u.id,
                u.username,
                u.password_hash,
                u.empleado_id,
                u.rol_id,
                r.nombre AS rol_nombre,
                r.permisos AS rol_permisos
            FROM usuarios u
            INNER JOIN roles r ON u.rol_id = r.id
            WHERE u.username = ?;
            """,
            (username_limpio,),
        )
        fila = cursor.fetchone()
        return dict(fila) if fila is not None else None

    except sqlite3.Error:
        print("[Error] No fue posible buscar el usuario.")
        return None
    finally:
        if conexion is not None:
            conexion.close()


def listar_usuarios() -> list[dict]:
    """Lista usuarios registrados omitiendo password_hash por seguridad."""
    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            SELECT
                u.id,
                u.username,
                u.empleado_id,
                e.nombre AS empleado_nombre,
                u.rol_id,
                r.nombre AS rol_nombre
            FROM usuarios u
            INNER JOIN empleados e ON u.empleado_id = e.id
            INNER JOIN roles r ON u.rol_id = r.id
            ORDER BY u.id ASC;
            """
        )
        return [dict(fila) for fila in cursor.fetchall()]

    except sqlite3.Error:
        print("[Error] No fue posible listar los usuarios.")
        return []
    finally:
        if conexion is not None:
            conexion.close()


def actualizar_password_usuario(usuario_id: int, nuevo_password_hash: str) -> bool:
    """Actualiza el hash de contraseña de un usuario validando su formato."""
    if isinstance(usuario_id, bool) or not isinstance(usuario_id, int) or usuario_id <= 0:
        return False
    if not _validar_hash(nuevo_password_hash):
        print("[Aviso] El nuevo hash de contraseña no tiene un formato válido.")
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            "UPDATE usuarios SET password_hash = ? WHERE id = ?;",
            (nuevo_password_hash, usuario_id),
        )
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible actualizar la contraseña.")
        return False
    finally:
        if conexion is not None:
            conexion.close()


def listar_roles() -> list[dict]:
    """Retorna todos los roles configurados en el sistema."""
    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("SELECT id, nombre, permisos FROM roles ORDER BY id ASC;")
        return [dict(fila) for fila in cursor.fetchall()]

    except sqlite3.Error:
        print("[Error] No fue posible listar los roles.")
        return []
    finally:
        if conexion is not None:
            conexion.close()