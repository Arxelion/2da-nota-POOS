from datetime import datetime
import sqlite3
from Base_Datos.conexion import obtener_conexion

# Límites alineados con Base_Datos/conexion.py
MIN_HORAS = 0.5
MAX_HORAS = 24.0
MIN_DESC = 3
MAX_DESC = 400


def _validar_fecha_cl(fecha: str) -> bool:
    """Verifica que la fecha tenga formato chileno DD-MM-YYYY."""
    if not isinstance(fecha, str):
        return False
    texto = fecha.strip()
    if len(texto) != 10:
        return False
    try:
        datetime.strptime(texto, "%d-%m-%Y")
        return True
    except ValueError:
        return False


def registrar_horas(
    empleado_id: int,
    proyecto_id: int,
    fecha: str,
    horas: float,
    descripcion: str,
) -> int | None:
    """Registra horas trabajadas validando IDs, fecha, rango de horas y descripción."""
    if isinstance(empleado_id, bool) or not isinstance(empleado_id, int) or empleado_id <= 0:
        print("[Aviso] 'empleado_id' debe ser un entero positivo.")
        return None
    if isinstance(proyecto_id, bool) or not isinstance(proyecto_id, int) or proyecto_id <= 0:
        print("[Aviso] 'proyecto_id' debe ser un entero positivo.")
        return None

    if not _validar_fecha_cl(fecha):
        print("[Aviso] La fecha debe tener el formato DD-MM-YYYY.")
        return None

    if isinstance(horas, bool) or not isinstance(horas, (int, float)) or not (MIN_HORAS <= float(horas) <= MAX_HORAS):
        print(f"[Aviso] Las horas deben estar entre {MIN_HORAS} y {MAX_HORAS}.")
        return None

    if not isinstance(descripcion, str) or not (MIN_DESC <= len(descripcion.strip()) <= MAX_DESC):
        print(f"[Aviso] La descripción debe tener entre {MIN_DESC} y {MAX_DESC} caracteres.")
        return None

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            INSERT INTO registros_tiempo (empleado_id, proyecto_id, fecha, horas, descripcion, aprobado)
            VALUES (?, ?, ?, ?, ?, 0);
            """,
            (empleado_id, proyecto_id, fecha.strip(), float(horas), descripcion.strip()),
        )
        conexion.commit()
        return cursor.lastrowid

    except sqlite3.IntegrityError:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No se pudo registrar el tiempo (verifica empleado, proyecto y restricciones).")
        return None
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] Error de base de datos al registrar las horas.")
        return None
    finally:
        if conexion is not None:
            conexion.close()


def listar_registros_tiempo(
    empleado_id: int | None = None,
    proyecto_id: int | None = None,
    solo_pendientes: bool = False,
) -> list[dict]:
    """Lista registros de tiempo ordenados cronológicamente (DD-MM-YYYY) con filtros opcionales."""
    sql = """
        SELECT
            rt.*,
            e.nombre AS empleado_nombre,
            p.nombre AS proyecto_nombre
        FROM registros_tiempo rt
        INNER JOIN empleados e ON rt.empleado_id = e.id
        INNER JOIN proyectos p ON rt.proyecto_id = p.id
        WHERE 1 = 1
    """
    parametros = []

    if empleado_id is not None:
        if isinstance(empleado_id, bool) or not isinstance(empleado_id, int) or empleado_id <= 0:
            print("[Aviso] Filtro 'empleado_id' no válido.")
            return []
        sql += " AND rt.empleado_id = ?"
        parametros.append(empleado_id)

    if proyecto_id is not None:
        if isinstance(proyecto_id, bool) or not isinstance(proyecto_id, int) or proyecto_id <= 0:
            print("[Aviso] Filtro 'proyecto_id' no válido.")
            return []
        sql += " AND rt.proyecto_id = ?"
        parametros.append(proyecto_id)

    if solo_pendientes:
        sql += " AND rt.aprobado = 0"

    # Ordena cronológicamente extrayendo YYYY, MM y DD desde DD-MM-YYYY
    sql += " ORDER BY substr(rt.fecha, 7, 4) DESC, substr(rt.fecha, 4, 2) DESC, substr(rt.fecha, 1, 2) DESC, rt.id DESC;"

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(sql, tuple(parametros))
        return [dict(fila) for fila in cursor.fetchall()]

    except sqlite3.Error:
        print("[Error] No fue posible consultar los registros de tiempo.")
        return []
    finally:
        if conexion is not None:
            conexion.close()


def aprobar_registro_tiempo(registro_id: int, aprobado: int = 1) -> bool:
    """Aprueba (aprobado=1) o deja pendiente (aprobado=0) un registro de horas."""
    if isinstance(registro_id, bool) or not isinstance(registro_id, int) or registro_id <= 0:
        return False
    if isinstance(aprobado, bool) or aprobado not in (0, 1):
        print("[Aviso] 'aprobado' debe ser 0 o 1.")
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            "UPDATE registros_tiempo SET aprobado = ? WHERE id = ?;",
            (int(aprobado), registro_id),
        )
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible actualizar el estado de aprobación.")
        return False
    finally:
        if conexion is not None:
            conexion.close()


def eliminar_registro_tiempo(registro_id: int) -> bool:
    """Elimina un registro de tiempo por su ID."""
    if isinstance(registro_id, bool) or not isinstance(registro_id, int) or registro_id <= 0:
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM registros_tiempo WHERE id = ?;", (registro_id,))
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible eliminar el registro de tiempo.")
        return False
    finally:
        if conexion is not None:
            conexion.close()