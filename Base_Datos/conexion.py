import hashlib
import os
import sqlite3
from pathlib import Path

# Ruta absoluta hacia 'conexion.db' dentro de la carpeta Base_Datos/.
# Evita que el archivo .db se cree en otro directorio si ejecutan scripts desde distintas rutas.
RUTA_BD = Path(__file__).resolve().parent / "conexion.db"


def _generar_hash_semilla(password: str) -> str:
    """Genera un hash PBKDF2-HMAC-SHA256 con salt aleatorio.

    El formato resultante es 'salt_hex:hash_hex', compatible con
    ServicioCifrado.verificar_password().
    """
    salt = os.urandom(16)
    hash_bytes = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{hash_bytes.hex()}"


def obtener_conexion() -> sqlite3.Connection:
    """Crea y configura una conexión segura hacia SQLite."""
    conexion = sqlite3.connect(RUTA_BD, timeout=10.0)
    conexion.execute("PRAGMA foreign_keys = ON;")
    conexion.execute("PRAGMA journal_mode = WAL;")
    conexion.execute("PRAGMA synchronous = NORMAL;")
    conexion.execute("PRAGMA busy_timeout = 5000;")
    conexion.execute("PRAGMA recursive_triggers = OFF;")
    conexion.row_factory = sqlite3.Row
    return conexion


def inicializar_bd() -> bool:
    """Crea las tablas del sistema con restricciones de longitud/seguridad y datos semilla."""
    sql_esquema = """
    PRAGMA foreign_keys = ON;

    -- 1. roles
    CREATE TABLE IF NOT EXISTS roles (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre   TEXT NOT NULL UNIQUE
            CHECK (typeof(nombre) = 'text' AND length(trim(nombre)) BETWEEN 2 AND 40),
        permisos TEXT NOT NULL
            CHECK (typeof(permisos) = 'text' AND length(trim(permisos)) BETWEEN 1 AND 300)
    );

    -- 2. departamentos
    CREATE TABLE IF NOT EXISTS departamentos (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre     TEXT NOT NULL UNIQUE
            CHECK (typeof(nombre) = 'text' AND length(trim(nombre)) BETWEEN 2 AND 60),
        gerente_id INTEGER NULL,
        FOREIGN KEY (gerente_id) REFERENCES empleados (id)
            ON UPDATE CASCADE
            ON DELETE SET NULL
    );

    -- 3. empleados (fecha en formato chileno DD-MM-YYYY)
    CREATE TABLE IF NOT EXISTS empleados (
        id                    INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre                TEXT NOT NULL
            CHECK (typeof(nombre) = 'text' AND length(trim(nombre)) BETWEEN 2 AND 100),
        direccion_cifrada     TEXT NOT NULL
            CHECK (typeof(direccion_cifrada) = 'text' AND length(direccion_cifrada) BETWEEN 1 AND 500),
        telefono_cifrado      TEXT NOT NULL
            CHECK (typeof(telefono_cifrado) = 'text' AND length(telefono_cifrado) BETWEEN 1 AND 500),
        email_cifrado         TEXT NOT NULL
            CHECK (typeof(email_cifrado) = 'text' AND length(email_cifrado) BETWEEN 1 AND 500),
        fecha_inicio_contrato TEXT NOT NULL
            CHECK (typeof(fecha_inicio_contrato) = 'text' AND fecha_inicio_contrato GLOB '[0-3][0-9]-[0-1][0-9]-[0-9][0-9][0-9][0-9]'),
        salario               REAL NOT NULL CHECK (typeof(salario) IN ('integer', 'real') AND salario >= 0 AND salario <= 1000000000),
        es_gerente            INTEGER NOT NULL DEFAULT 0 CHECK (es_gerente IN (0, 1)),
        bono_gerencial        REAL NOT NULL DEFAULT 0 CHECK (typeof(bono_gerencial) IN ('integer', 'real') AND bono_gerencial >= 0 AND bono_gerencial <= 1000000000),
        departamento_id       INTEGER NULL,
        FOREIGN KEY (departamento_id) REFERENCES departamentos (id)
            ON UPDATE CASCADE
            ON DELETE SET NULL
    );

    CREATE INDEX IF NOT EXISTS idx_empleados_nombre ON empleados (nombre);
    CREATE INDEX IF NOT EXISTS idx_empleados_departamento ON empleados (departamento_id);

    -- 4. usuarios
    CREATE TABLE IF NOT EXISTS usuarios (
        id            INTEGER PRIMARY KEY AUTOINCREMENT,
        username      TEXT NOT NULL UNIQUE
            CHECK (typeof(username) = 'text' AND length(trim(username)) BETWEEN 3 AND 30),
        password_hash TEXT NOT NULL
            CHECK (typeof(password_hash) = 'text' AND length(password_hash) BETWEEN 10 AND 256),
        empleado_id   INTEGER NOT NULL UNIQUE,
        rol_id        INTEGER NOT NULL,
        FOREIGN KEY (empleado_id) REFERENCES empleados (id)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        FOREIGN KEY (rol_id) REFERENCES roles (id)
            ON UPDATE CASCADE
            ON DELETE RESTRICT
    );

    -- 5. proyectos (fecha_inicio en formato chileno DD-MM-YYYY)
    CREATE TABLE IF NOT EXISTS proyectos (
        id               INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre           TEXT NOT NULL
            CHECK (typeof(nombre) = 'text' AND length(trim(nombre)) BETWEEN 2 AND 100),
        descripcion      TEXT NULL
            CHECK (descripcion IS NULL OR (typeof(descripcion) = 'text' AND length(descripcion) <= 500)),
        fecha_inicio     TEXT NOT NULL
            CHECK (typeof(fecha_inicio) = 'text' AND fecha_inicio GLOB '[0-3][0-9]-[0-1][0-9]-[0-9][0-9][0-9][0-9]'),
        ciudad_ubicacion TEXT NULL
            CHECK (ciudad_ubicacion IS NULL OR (typeof(ciudad_ubicacion) = 'text' AND length(ciudad_ubicacion) <= 80))
    );

    CREATE INDEX IF NOT EXISTS idx_proyectos_nombre ON proyectos (nombre);

    -- 6. empleado_proyecto (relación N:M)
    CREATE TABLE IF NOT EXISTS empleado_proyecto (
        empleado_id INTEGER NOT NULL,
        proyecto_id INTEGER NOT NULL,
        PRIMARY KEY (empleado_id, proyecto_id),
        FOREIGN KEY (empleado_id) REFERENCES empleados (id)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        FOREIGN KEY (proyecto_id) REFERENCES proyectos (id)
            ON UPDATE CASCADE
            ON DELETE CASCADE
    );

    -- 7. registros_tiempo (fecha en formato chileno DD-MM-YYYY)
    CREATE TABLE IF NOT EXISTS registros_tiempo (
        id          INTEGER PRIMARY KEY AUTOINCREMENT,
        empleado_id INTEGER NOT NULL,
        proyecto_id INTEGER NOT NULL,
        fecha       TEXT NOT NULL
            CHECK (typeof(fecha) = 'text' AND fecha GLOB '[0-3][0-9]-[0-1][0-9]-[0-9][0-9][0-9][0-9]'),
        horas       REAL NOT NULL
            CHECK (typeof(horas) IN ('integer', 'real') AND horas >= 0.5 AND horas <= 24),
        descripcion TEXT NOT NULL
            CHECK (typeof(descripcion) = 'text' AND length(trim(descripcion)) BETWEEN 3 AND 400),
        aprobado    INTEGER NOT NULL DEFAULT 0 CHECK (aprobado IN (0, 1)),
        FOREIGN KEY (empleado_id) REFERENCES empleados (id)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        FOREIGN KEY (proyecto_id) REFERENCES proyectos (id)
            ON UPDATE CASCADE
            ON DELETE RESTRICT
    );

    CREATE INDEX IF NOT EXISTS idx_rt_empleado ON registros_tiempo (empleado_id);
    CREATE INDEX IF NOT EXISTS idx_rt_proyecto ON registros_tiempo (proyecto_id);
    CREATE INDEX IF NOT EXISTS idx_rt_fecha ON registros_tiempo (fecha);
    """

    conexion = None
    try:
        conexion = obtener_conexion()
        conexion.executescript(sql_esquema)

        roles_semilla = [
            ("Administrador", "empleados,departamentos,proyectos,horas,consultas_externas,informes,usuarios"),
            ("Gerente", "empleados,departamentos,proyectos,horas,consultas_externas,informes"),
            ("Empleado", "horas,proyectos"),
        ]
        conexion.executemany(
            "INSERT OR IGNORE INTO roles (nombre, permisos) VALUES (?, ?);",
            roles_semilla,
        )

        departamentos_semilla = [
            ("I+D",),
            ("Ventas",),
            ("RRHH",),
            ("Desarrollo Sostenible",),
        ]
        conexion.executemany(
            "INSERT OR IGNORE INTO departamentos (nombre) VALUES (?);",
            departamentos_semilla,
        )

        cursor = conexion.cursor()
        cursor.execute("SELECT 1 FROM usuarios WHERE username = ?;", ("admin",))
        if cursor.fetchone() is None:
            cursor.execute(
                """
                INSERT INTO empleados (
                    nombre, direccion_cifrada, telefono_cifrado, email_cifrado,
                    fecha_inicio_contrato, salario, es_gerente, bono_gerencial
                )
                VALUES (?, ?, ?, ?, strftime('%d-%m-%Y', 'now', 'localtime'), 0, 0, 0);
                """,
                ("Administrador", "N/A", "N/A", "admin@ecotech.local"),
            )
            empleado_admin_id = cursor.lastrowid
            hash_admin = _generar_hash_semilla("trabajo2poo")

            cursor.execute(
                """
                INSERT INTO usuarios (username, password_hash, empleado_id, rol_id)
                VALUES (
                    ?, ?, ?,
                    (SELECT id FROM roles WHERE nombre = ?)
                );
                """,
                ("admin", hash_admin, empleado_admin_id, "Administrador"),
            )

        conexion.commit()
        return True

    except sqlite3.IntegrityError:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No se cumplieron las restricciones de integridad o longitud en la base de datos.")
        return False
    except sqlite3.Error:
        if conexion is not None:
            conexion.rollback()
        print("[Error] No fue posible inicializar la base de datos.")
        return False
    finally:
        if conexion is not None:
            conexion.close()


if __name__ == "__main__":
    if inicializar_bd():
        print(f"Base de datos inicializada con restricciones en: {RUTA_BD}")