import hashlib
import os 
import sqlite3
from pathlib import Path

RUTA_BD = Path(__file__).resolve().parent / "conexion.db"

def _generar_hash_semilla(password: str) -> str:
    """Genera un hash PBKDF2-HMAC-SHA256 con salt aleatorio.
    
        El formato resultante es 'salt_hex:hash_hex', compatible con
        ServicioCifrado.verificar_password() para que el usuario 'admin'
        pueda iniciar sesión con su contraseña inicial.
        """
    salt = os.unrandom(16)
    hash_bytes = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{hash_bytes.hex()}"

def obtener_conexion() -> sqlite3.Connection:
    """Crea y configura una conexión hacia la base de datos SQLite."""

    conexion = sqlite3.connect(RUTA_BD)
    conexion.execute("PRAGMA foreign_keys = ON;")
    conexion.row_factory = sqlite3.Row
    return conexion

def inicializar_bd() -> bool:
    """Crea las 7 tablas del esquema relacional, sus índices y los datos semilla."""
    sql_esquema= """
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS roles (
    id       INTEGER PRIMARY KEY,
    nombre   TEXT NOT NULL UNIQUE COLLATE NOCASE CHECK (length(trim(nombre)) BETWEEN 2 AND 50),
    permisos TEXT NOT NULL CHECK (length(permisos) <= 1000)
    );


    
    """
#-----------------------------------------------------------
#Esto explica el cambio que se hizo es la tabla roles y define el como se haran las tablas en adelanta
#este comentario es exclusivo para dejar registrado el cambio, borrar antes de entregar 
#¿Qué mejora cada cambio?

# Menor carga (INTEGER PRIMARY KEY sin AUTOINCREMENT): Sigue generando IDs automáticos (1, 2, 3...), pero evita que SQLite cree y actualice la tabla interna sqlite_sequence en cada inserción.
# UNIQUE COLLATE NOCASE: Evita duplicados reales en los roles (impide registrar 'Admin' si ya existe 'admin') y crea un índice rápido para búsquedas.
# CHECK (length(trim(nombre)) BETWEEN 2 AND 50): Asegura que el nombre no esté vacío ni tenga solo espacios, y limita su largo máximo a 50 caracteres.
# CHECK (length(permisos) <= 1000): Evita que se guarden textos gigantes por error (puedes subir o bajar ese 1000 según cuántos permisos manejes).
