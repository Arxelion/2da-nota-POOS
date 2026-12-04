import hashlib
import os 
import sqlite3
from pathlib import Path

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
    """Crea y configura una conexion segura hacia SQLite"""

    conexion = sqlite3.connect(RUTA_BD, timeout=10.0)
    conexion.execute("PRAGMA foreign_keys = ON;")
    conexion.execute("PRAGMA journal_mode = WAL;")
    conexion.execute("PRAGMA synchronous = NORMAL;")
    conexion.execute("PRAGMA busy_timeout = 5000;")
    conexion.execute("PRAGMA recursive_triggers = OFF;")
    conexion.row_factory = sqlite3.Row
    return conexion

def inicializar_bd() -> bool:
    """Crea las tablas del sistema con restricciones de longituda/seguridad y datos semilla"""

    sql_esquema = """
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS roles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL UNIQUE
            CHECK (typeof(nombre) = 'text' AND length(trim(nombre)) BETWEEN 1 AND 300)
    );

    CREATE TABLE IF NOT EXISTS departamentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL UNIQUE
            CHECK (typeof(nombre) = 'text' AND length(trim(nombre)) BETWEEN 2 AND 60),
        gerente_id INTEGER NULL,
        FOREIGN KEY (gerente_id) REFERENCES empleados (id)
        ON UPDATE CASCADE
        ON DELETE SET NULL
    );

    CREATE TABLE IF NOT EXISTS empleados(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre                TEXT NOT NULL
            CHECK (typeof(nombre) = 'text' AND length(trim(nombre)) BETWEEN 2 AND 100),
        direccion_cifrada     TEXT NOT NULL
            CHECK (typeof(direccion_cifrada) = 'text' AND length(direccion_cifrada) BETWEEN 1 AND 500),
        telefono_cifrado      TEXT NOT NULL
            CHECK (typeof(telefono_cifrado) = 'text' AND length(telefono_cifrado) BETWEEN 1 AND 500),
        email_cifrado         TEXT NOT NULL
            CHECK (typeof(email_cifrado) = 'text' AND length(email_cifrado) BETWEEN 1 AND 500),
        fecha_inicio_contrato TEXT NOT NULL
            CHECK (typeof(fecha_inicio_contrato) = 'text' AND fecha_inicio_contrato GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]-[0-3][0-9]'),
        salario REAL NOT NULL CHECH (typeof(salario) IN ('integer', 'real') AND salario >= 0 AND salario <= 1000000000),
        es_gerente INTEGER NOT NULL DEFAULT 0 CHECK (es_gerente IN(0, 1)),
        bono_gerencial REAL NOT NULL DEFAULT 0 CHECK (typeof(bono_gerencial) IN ('integer', 'real') AND bono_gerencial >= 0 AND bono_gerencial <= 1000000000),
        departamento_id INTEGER NULL,
        FOREIGN KEY (departamento_id) REFERENCES departamentos (id)
            ON UPDATE CASCADE
            ON DELETE SET NULL
    );

    CREATE INDEX IF NOT EXISTS idx_empleados_nombre ON empleados (nombre);
    CREATE INDEX IF NOT EXISTS idx_empleados_departamento ON empleados (departamento_id);

    CREATE TABLE  IF NOT EXISTS usuarios (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE
            CHECK (typeof(username) = 'text' AND length(trim(username)) BETWEEN 3 AND 30),
        password_hash TEXT NOT NULL
            CHECK (typeof(password_hash) = 'text' AND length(password_hash) BETWEEN 10 AND 256),
        empleado_id INTEGER NOT NULL UNIQUE,
        rol_id INTEGER NOT NULL,
        FOREIGN KEY (empleado_id) REFERENCES empleados (id)
            ON UPDATE CASCADE
            ON DELETE CASCADE,
        FOREIGN KEY (rol_id) REFERENCES roles (id)
            ON UPDATE CASCADE
            ON UPDATE RESTRICT
    );

    

    """