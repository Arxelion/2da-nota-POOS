import re
import sqlite3
from Base_Datos.conexion import obtener_conexion

# Expresión regular para validar fechas en formato exacto YYYY-MM-DD
PATRON_FECHA = re.compile(r"^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$")

# Límites alineados con las restricciones CHECK definidas en Base_Datos/conexion.py
MAX_NOMBRE = 100
MAX_CIFRADO = 500
MAX_MONTO = 1_000_000_000.0


def _validar_fecha_iso(fecha: str) -> bool:
    """Verifica que la fecha tenga formato YYYY-MM-DD y sea válida."""
    return isinstance(fecha, str) and bool(PATRON_FECHA.match(fecha.strip()))


def _validar_texto_cifrado(valor: str) -> bool:
    """Valida que un campo cifrado sea texto no vacío dentro del tope de longitud."""
    return isinstance(valor, str) and 1 <= len(valor) <= MAX_CIFRADO


def crear_empleado(
    nombre: str,
    direccion_cifrada: str,
    telefono_cifrado: str,
    email_cifrado: str,
    fecha_inicio_contrato: str,
    salario: float,
    es_gerente: int = 0,
    bono_gerencial: float = 0.0,
    departamento_id: int | None = None,
) -> int | None:
    """Inserta un empleado validando tipos, rangos y longitudes antes de consultar SQLite."""
    # Validamos nombre y su largo útil (entre 2 y 100 caracteres sin espacios extremos)
    if not isinstance(nombre, str) or not (2 <= len(nombre.strip()) <= MAX_NOMBRE):
        print(f"[Aviso] El nombre debe tener entre 2 y {MAX_NOMBRE} caracteres.")
        return None

    # Validamos que los campos sensibles lleguen cifrados y dentro del límite de caracteres
    if not _validar_texto_cifrado(direccion_cifrada):
        print(f"[Aviso] La dirección cifrada debe tener entre 1 y {MAX_CIFRADO} caracteres.")
        return None
    if not _validar_texto_cifrado(telefono_cifrado):
        print(f"[Aviso] El teléfono cifrado debe tener entre 1 y {MAX_CIFRADO} caracteres.")
        return None
    if not _validar_texto_cifrado(email_cifrado):
        print(f"[Aviso] El email cifrado debe tener entre 1 y {MAX_CIFRADO} caracteres.")
        return None

    # Validamos formato de fecha exigido por la tabla empleados
    if not _validar_fecha_iso(fecha_inicio_contrato):
        print("[Aviso] La fecha de inicio debe tener el formato YYYY-MM-DD.")
        return None

    # Evitamos bool en Python (ya que isinstance(True, int) es True) y revisamos rango de salario
    if isinstance(salario, bool) or not isinstance(salario, (int, float)) or not (0 <= float(salario) <= MAX_MONTO):
        print(f"[Aviso] El salario debe ser un número entre 0 y {int(MAX_MONTO)}.")
        return None

    if isinstance(es_gerente, bool) or es_gerente not in (0, 1):
        print("[Aviso] 'es_gerente' debe ser 0 o 1.")
        return None

    if isinstance(bono_gerencial, bool) or not isinstance(bono_gerencial, (int, float)) or not (0 <= float(bono_gerencial) <= MAX_MONTO):
        print(f"[Aviso] El bono gerencial debe ser un número entre 0 y {int(MAX_MONTO)}.")
        return None

    if departamento_id is not None and (isinstance(departamento_id, bool) or not isinstance(departamento_id, int) or departamento_id <= 0):
        print("[Aviso] 'departamento_id' debe ser un entero positivo o None.")
        return None

    # Si el empleado no es gerente, su bono gerencial se fuerza a 0.0
    bono_final = float(bono_gerencial) if int(es_gerente) == 1 else 0.0

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        # Consulta parametrizada con '?' para prevenir inyección SQL
        cursor.execute(
            """
            INSERT INTO empleados (
                nombre, direccion_cifrada, telefono_cifrado, email_cifrado,
                fecha_inicio_contrato, salario, es_gerente, bono_gerencial, departamento_id
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                nombre.strip(),
                direccion_cifrada,
                telefono_cifrado,
                email_cifrado,
                fecha_inicio_contrato.strip(),
                float(salario),
                int(es_gerente),
                bono_final,
                departamento_id,
            ),
        )
        conexion.commit()
        return cursor.lastrowid

    except sqlite3.IntegrityError:
        # Se activa si falla una FK (ej. departamento_id inexistente) o un CHECK en SQLite
        if conexion is not None:
            conexion.rollback()
        print("[Error] No se pudo registrar el empleado (revisa departamento o restricciones).")
        return None
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] Error de base de datos al crear el empleado.")
        return None
    finally:
        if conexion is not None:
            conexion.close()


def obtener_empleado_por_id(empleado_id: int) -> dict | None:
    """Busca un empleado por su ID e incluye el nombre de su departamento si tiene."""
    if isinstance(empleado_id, bool) or not isinstance(empleado_id, int) or empleado_id <= 0:
        return None

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(
            """
            SELECT e.*, d.nombre AS departamento_nombre
            FROM empleados e
            LEFT JOIN departamentos d ON e.departamento_id = d.id
            WHERE e.id = ?;
            """,
            (empleado_id,),
        )
        fila = cursor.fetchone()
        return dict(fila) if fila is not None else None

    except sqlite3.Error:
        print("[Error] No fue posible consultar el empleado.")
        return None
    finally:
        if conexion is not None:
            conexion.close()


def listar_empleados(solo_gerentes: bool = False) -> list[dict]:
    """Retorna todos los empleados o solo aquellos marcados como gerentes."""
    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()

        if solo_gerentes:
            cursor.execute(
                """
                SELECT e.*, d.nombre AS departamento_nombre
                FROM empleados e
                LEFT JOIN departamentos d ON e.departamento_id = d.id
                WHERE e.es_gerente = 1
                ORDER BY e.id ASC;
                """
            )
        else:
            cursor.execute(
                """
                SELECT e.*, d.nombre AS departamento_nombre
                FROM empleados e
                LEFT JOIN departamentos d ON e.departamento_id = d.id
                ORDER BY e.id ASC;
                """
            )

        return [dict(fila) for fila in cursor.fetchall()]

    except sqlite3.Error:
        print("[Error] No fue posible listar los empleados.")
        return []
    finally:
        if conexion is not None:
            conexion.close()


def actualizar_empleado(empleado_id: int, **campos) -> bool:
    """Actualiza campos permitidos de un empleado validando formato y longitud."""
    if isinstance(empleado_id, bool) or not isinstance(empleado_id, int) or empleado_id <= 0 or not campos:
        return False

    # Lista blanca estricta de columnas permitidas para evitar inyección en nombres de columna
    columnas_permitidas = {
        "nombre",
        "direccion_cifrada",
        "telefono_cifrado",
        "email_cifrado",
        "fecha_inicio_contrato",
        "salario",
        "es_gerente",
        "bono_gerencial",
        "departamento_id",
    }

    asignaciones = []
    valores = []

    for clave, valor in campos.items():
        if clave not in columnas_permitidas:
            print(f"[Aviso] Campo '{clave}' no permitido o inexistente.")
            continue

        # Validaciones específicas según el campo que se quiera modificar
        if clave == "nombre":
            if not isinstance(valor, str) or not (2 <= len(valor.strip()) <= MAX_NOMBRE):
                print(f"[Aviso] 'nombre' debe tener entre 2 y {MAX_NOMBRE} caracteres.")
                return False
            valor = valor.strip()
        elif clave in ("direccion_cifrada", "telefono_cifrado", "email_cifrado"):
            if not _validar_texto_cifrado(valor):
                print(f"[Aviso] '{clave}' debe tener entre 1 y {MAX_CIFRADO} caracteres.")
                return False
        elif clave == "fecha_inicio_contrato":
            if not _validar_fecha_iso(valor):
                print("[Aviso] 'fecha_inicio_contrato' debe tener formato YYYY-MM-DD.")
                return False
            valor = valor.strip()
        elif clave in ("salario", "bono_gerencial"):
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not (0 <= float(valor) <= MAX_MONTO):
                print(f"[Aviso] '{clave}' debe estar entre 0 y {int(MAX_MONTO)}.")
                return False
            valor = float(valor)
        elif clave == "es_gerente":
            if isinstance(valor, bool) or valor not in (0, 1):
                print("[Aviso] 'es_gerente' debe ser 0 o 1.")
                return False
            valor = int(valor)
        elif clave == "departamento_id":
            if valor is not None and (isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0):
                print("[Aviso] 'departamento_id' debe ser un entero positivo o None.")
                return False

        asignaciones.append(f"{clave} = ?")
        valores.append(valor)

    if not asignaciones:
        return False

    valores.append(empleado_id)
    sql = f"UPDATE empleados SET {', '.join(asignaciones)} WHERE id = ?;"

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute(sql, tuple(valores))
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.IntegrityError:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No se pudo actualizar el empleado (revisa restricciones o departamento).")
        return False
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] Error de base de datos al actualizar el empleado.")
        return False
    finally:
        if conexion is not None:
            conexion.close()


def eliminar_empleado(empleado_id: int) -> bool:
    """Elimina un empleado por su ID aplicando las reglas de llave foránea de SQLite."""
    if isinstance(empleado_id, bool) or not isinstance(empleado_id, int) or empleado_id <= 0:
        return False

    conexion = None
    try:
        conexion = obtener_conexion()
        cursor = conexion.cursor()
        cursor.execute("DELETE FROM empleados WHERE id = ?;", (empleado_id,))
        conexion.commit()
        return cursor.rowcount > 0

    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible eliminar el empleado.")
        return False
    finally:
        if conexion is not None:
            conexion.close()