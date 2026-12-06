import sqlite3
from Base_Datos.conexion import obtener_conexion

# Topes alineados con Base_Datos/conexion.py
MAX_NOMBRE_DEPTO = 60


def crear_departamento(nombre: str, gerente_id: int | None = None) -> int | None:
    """Crea un departamento nuevo validando largo del nombre y gerente opcional."""
    if not isinstance(nombre, str) or not (2 <= len(nombre.strip()) <= MAX_NOMBRE_DEPTO):
        print(f"[Aviso] El nombre del departamento debe tener entre 2 y {MAX_NOMBRE_DEPTO} caracteres.")
        return None

    if gerente_id is not None and (isinstance(gerente_id, bool) or not isinstance(gerente_id, int) or gerente_id <= 0):
        print("[Aviso] 'gerente_id' debe ser un entero positivo o None.")
        return None

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        # Consulta parametrizada con '?' para evitar inyección SQL
        cursor.execute(
            """
            INSERT INTO departamentos (nombre, gerente_id)
            VALUES (?, ?);
            """,
            (nombre.strip(), gerente_id),
        )
        conexion.commit()
        return cursor.lastrowid

    except sqlite3.IntegrityError:
        # Falla si el nombre está duplicado (UNIQUE), gerente_id no existe o viola CHECK
        if conexion is not None:
            conexion.rollback()
        print("[Error] Ya existe un departamento con ese nombre o el gerente no es válido.")
        return None
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] Error de base de datos al crear el departamento.")
        return None
    finally:
        if conexion is not None:
            conexion.close()


def listar_departamentos() -> list[dict]:
    """Lista todos los departamentos con el nombre de su gerente y cantidad de empleados."""
    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            SELECT
                d.id,
                d.nombre,
                d.gerente_id,
                g.nombre AS gerente_nombre,
                COUNT(e.id) AS total_empleados
            FROM departamentos d
            LEFT JOIN empleados g ON d.gerente_id = g.id
            LEFT JOIN empleados e ON e.departamento_id = d.id
            GROUP BY d.id, d.nombre, d.gerente_id, g.nombre
            ORDER BY d.id ASC;
            """
        )
        return [dict(fila) for fila in cursor.fetchall()]

    except sqlite3.Error:
        print("[Error] No fue posible listar los departamentos.")
        return []
    finally:
        if conexion is not None:
            conexion.close()


def obtener_departamento_por_id(departamento_id: int) -> dict | None:
    """Busca un departamento específico por su ID."""
    if isinstance(departamento_id, bool) or not isinstance(departamento_id, int) or departamento_id <= 0:
        return None

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            SELECT d.*, g.nombre AS gerente_nombre
            FROM departamentos d
            LEFT JOIN empleados g ON d.gerente_id = g.id
            WHERE d.id = ?;
            """,
            (departamento_id,),
        )
        fila = cursor.fetchone()
        return dict(fila) if fila is not None else None

    except sqlite3.Error:
        print("[Error] No fue posible consultar el departamento.")
        return None
    finally:
        if conexion is not None:
            conexion.close()


def asignar_gerente_departamento(departamento_id: int, gerente_id: int | None) -> bool:
    """Asigna o remueve (si gerente_id es None) el gerente de un departamento."""
    if isinstance(departamento_id, bool) or not isinstance(departamento_id, int) or departamento_id <= 0:
        return False
    if gerente_id is not None and (isinstance(gerente_id, bool) or not isinstance(gerente_id, int) or gerente_id <= 0):
        print("[Aviso] 'gerente_id' debe ser un entero positivo o None.")
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            "UPDATE departamentos SET gerente_id = ? WHERE id = ?;",
            (gerente_id, departamento_id),
        )
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        if conexion is not None:
            conexion.rollback()
        print("[Error] El empleado indicado como gerente no existe.")
        return False
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] Error al asignar gerente al departamento.")
        return False
    finally:
        if conexion is not None:
            conexion.close()


def asignar_empleado_departamento(empleado_id: int, departamento_id: int | None) -> bool:
    """Asigna o cambia a un empleado de departamento (o lo deja sin departamento si es None)."""
    if isinstance(empleado_id, bool) or not isinstance(empleado_id, int) or empleado_id <= 0:
        return False
    if departamento_id is not None and (isinstance(departamento_id, bool) or not isinstance(departamento_id, int) or departamento_id <= 0):
        print("[Aviso] 'departamento_id' debe ser un entero positivo o None.")
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            "UPDATE empleados SET departamento_id = ? WHERE id = ?;",
            (departamento_id, empleado_id),
        )
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        if conexion is not None:
            conexion.rollback()
        print("[Error] El departamento indicado no existe.")
        return False
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] Error al asignar empleado al departamento.")
        return False
    finally:
        if conexion is not None:
            conexion.close()


def eliminar_departamento(departamento_id: int) -> bool:
    """Elimina un departamento por su ID (empleados asociados quedan con departamento_id = NULL)."""
    if isinstance(departamento_id, bool) or not isinstance(departamento_id, int) or departamento_id <= 0:
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM departamentos WHERE id = ?;", (departamento_id,))
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible eliminar el departamento.")
        return False
    finally:
        if conexion is not None:
            conexion.close()