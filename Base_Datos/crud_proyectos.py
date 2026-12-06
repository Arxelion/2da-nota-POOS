import re
import sqlite3
from Base_Datos.conexion import obtener_conexion

# Expresión regular para validar fechas YYYY-MM-DD
PATRON_FECHA = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")

# Límites alineados con Base_Datos/conexion.py
MAX_NOMBRE_PROYECTO = 100
MAX_DESCRIPCION = 500
MAX_CIUDAD = 80


def _validar_fecha_iso(fecha: str) -> bool:
    """Verifica que la fecha cumpla con el formato YYYY-MM-DD."""
    return isinstance(fecha, str) and bool(PATRON_FECHA.match(fecha.strip()))


def crear_proyecto(
    nombre: str,
    fecha_inicio: str,
    descripcion: str | None = None,
    ciudad_ubicacion: str | None = None,
) -> int | None:
    """Crea un proyecto validando longitudes de texto y formato de fecha."""
    if not isinstance(nombre, str) or not (2 <= len(nombre.strip()) <= MAX_NOMBRE_PROYECTO):
        print(f"[Aviso] El nombre del proyecto debe tener entre 2 y {MAX_NOMBRE_PROYECTO} caracteres.")
        return None

    if not _validar_fecha_iso(fecha_inicio):
        print("[Aviso] La fecha de inicio debe tener el formato YYYY-MM-DD.")
        return None

    # Normalizamos descripción si viene con contenido; si está vacía o es None, queda en None
    desc_limpia = None
    if descripcion is not None:
        if not isinstance(descripcion, str) or len(descripcion) > MAX_DESCRIPCION:
            print(f"[Aviso] La descripción no puede superar los {MAX_DESCRIPCION} caracteres.")
            return None
        desc_limpia = descripcion.strip() if descripcion.strip() else None

    # Normalizamos ciudad de ubicación dentro de su tope máximo
    ciudad_limpia = None
    if ciudad_ubicacion is not None:
        if not isinstance(ciudad_ubicacion, str) or len(ciudad_ubicacion.strip()) > MAX_CIUDAD:
            print(f"[Aviso] La ciudad de ubicación no puede superar los {MAX_CIUDAD} caracteres.")
            return None
        ciudad_limpia = ciudad_ubicacion.strip() if ciudad_ubicacion.strip() else None

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        # Consulta parametrizada con '?' para prevenir inyección SQL
        cursor.execute(
            """
            INSERT INTO proyectos (nombre, descripcion, fecha_inicio, ciudad_ubicacion)
            VALUES (?, ?, ?, ?);
            """,
            (nombre.strip(), desc_limpia, fecha_inicio.strip(), ciudad_limpia),
        )
        conexion.commit()
        return cursor.lastrowid

    except sqlite3.IntegrityError:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No se pudo crear el proyecto (revisa las restricciones de datos).")
        return None
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible crear el proyecto.")
        return None
    finally:
        if conexion is not None:
            conexion.close()


def listar_proyectos() -> list[dict]:
    """Retorna todos los proyectos junto con la cantidad de empleados asignados."""
    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            SELECT
                p.*,
                COUNT(ep.empleado_id) AS empleados_asignados
            FROM proyectos p
            LEFT JOIN empleado_proyecto ep ON p.id = ep.proyecto_id
            GROUP BY p.id
            ORDER BY p.id ASC;
            """
        )
        return [dict(fila) for fila in cursor.fetchall()]

    except sqlite3.Error:
        print("[Error] No fue posible listar los proyectos.")
        return []
    finally:
        if conexion is not None:
            conexion.close()


def obtener_proyecto_por_id(proyecto_id: int) -> dict | None:
    """Busca un proyecto por su ID."""
    if isinstance(proyecto_id, bool) or not isinstance(proyecto_id, int) or proyecto_id <= 0:
        return None

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("SELECT * FROM proyectos WHERE id = ?;", (proyecto_id,))
        fila = cursor.fetchone()
        return dict(fila) if fila is not None else None

    except sqlite3.Error:
        print("[Error] No fue posible consultar el proyecto.")
        return None
    finally:
        if conexion is not None:
            conexion.close()


def asignar_empleado_a_proyecto(empleado_id: int, proyecto_id: int) -> bool:
    """Asigna un empleado a un proyecto en la tabla intermedia muchos-a-muchos."""
    if isinstance(empleado_id, bool) or not isinstance(empleado_id, int) or empleado_id <= 0:
        return False
    if isinstance(proyecto_id, bool) or not isinstance(proyecto_id, int) or proyecto_id <= 0:
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            INSERT OR IGNORE INTO empleado_proyecto (empleado_id, proyecto_id)
            VALUES (?, ?);
            """,
            (empleado_id, proyecto_id),
        )
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        if conexion is not None:
            conexion.rollback()
        print("[Error] El empleado o el proyecto indicado no existe.")
        return False
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible asignar el empleado al proyecto.")
        return False
    finally:
        if conexion is not None:
            conexion.close()


def desasignar_empleado_de_proyecto(empleado_id: int, proyecto_id: int) -> bool:
    """Quita la asignación de un empleado a un proyecto."""
    if isinstance(empleado_id, bool) or not isinstance(empleado_id, int) or empleado_id <= 0:
        return False
    if isinstance(proyecto_id, bool) or not isinstance(proyecto_id, int) or proyecto_id <= 0:
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            "DELETE FROM empleado_proyecto WHERE empleado_id = ? AND proyecto_id = ?;",
            (empleado_id, proyecto_id),
        )
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible quitar la asignación del proyecto.")
        return False
    finally:
        if conexion is not None:
            conexion.close()


def listar_empleados_de_proyecto(proyecto_id: int) -> list[dict]:
    """Lista los empleados asignados a un proyecto específico."""
    if isinstance(proyecto_id, bool) or not isinstance(proyecto_id, int) or proyecto_id <= 0:
        return []

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            SELECT e.id, e.nombre, e.es_gerente, e.departamento_id
            FROM empleados e
            INNER JOIN empleado_proyecto ep ON e.id = ep.empleado_id
            WHERE ep.proyecto_id = ?
            ORDER BY e.nombre ASC;
            """,
            (proyecto_id,),
        )
        return [dict(fila) for fila in cursor.fetchall()]

    except sqlite3.Error:
        print("[Error] No fue posible consultar los empleados del proyecto.")
        return []
    finally:
        if conexion is not None:
            conexion.close()


def eliminar_proyecto(proyecto_id: int) -> bool:
    """Elimina un proyecto si no tiene registros de tiempo asociados."""
    if isinstance(proyecto_id, bool) or not isinstance(proyecto_id, int) or proyecto_id <= 0:
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM proyectos WHERE id = ?;", (proyecto_id,))
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        # ON DELETE RESTRICT impide borrar proyectos con horas registradas
        if conexion is not None:
            conexion.rollback()
        print("[Error] No se puede eliminar el proyecto porque tiene registros de tiempo asociados.")
        return False
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible eliminar el proyecto.")
        return False
    finally:
        if conexion is not None:
            conexion.close()