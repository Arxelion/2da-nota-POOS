import re
from Clases.empleado import Empleado
from Clases.rol import Rol
from Clases.servicio_cifrado import ServicioCifrado

# Patrón y límites alineados con Base_Datos/conexion.py y Base_Datos/crud_usuarios.py
PATRON_USERNAME = re.compile(r"^[A-Za-z0-9._-]+$")
MIN_USERNAME = 3
MAX_USERNAME = 30
MIN_HASH = 10
MAX_HASH = 256


class Usuario:
    """Representa una cuenta de acceso vinculada a un Empleado y un Rol."""

    def __init__(
        self,
        username: str,
        passwordHash: str,
        empleado: Empleado,
        rol: Rol,
        id: int | None = None,
    ):
        # Validación de username (mismas reglas que la tabla usuarios)
        if not isinstance(username, str):
            raise TypeError("El username debe ser un texto.")
        username_limpio = username.strip()
        if not (MIN_USERNAME <= len(username_limpio) <= MAX_USERNAME):
            raise ValueError(f"El username debe tener entre {MIN_USERNAME} y {MAX_USERNAME} caracteres.")
        if not PATRON_USERNAME.match(username_limpio):
            raise ValueError("El username solo puede contener letras, números, '.', '_' o '-'.")

        # Validación básica del hash almacenado (formato salt_hex:hash_hex)
        if not isinstance(passwordHash, str) or ":" not in passwordHash or not (MIN_HASH <= len(passwordHash) <= MAX_HASH):
            raise ValueError("El passwordHash no tiene un formato válido (esperado: salt_hex:hash_hex).")

        # Validación de tipos para mantener integridad del modelo
        if not isinstance(empleado, Empleado):
            raise TypeError("El atributo empleado debe ser una instancia de Empleado.")
        if not isinstance(rol, Rol):
            raise TypeError("El atributo rol debe ser una instancia de Rol.")

        self.__id = id
        self.__username = username_limpio
        self.__passwordHash = passwordHash
        self.__empleado = empleado
        self.__rol = rol

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def username(self) -> str:
        return self.__username

    @property
    def passwordHash(self) -> str:
        return self.__passwordHash

    @property
    def empleado(self) -> Empleado:
        return self.__empleado

    @property
    def rol(self) -> Rol:
        return self.__rol

    def autenticarContrasena(self, password: str) -> bool:
        """Verifica la contraseña usando PBKDF2-HMAC-SHA256 con comparación segura."""
        return ServicioCifrado.verificar_password(password, self.__passwordHash)

    def actualizarPasswordHash(self, nuevo_hash: str) -> None:
        """Actualiza el hash de contraseña validando su formato antes de guardarlo."""
        if not isinstance(nuevo_hash, str) or ":" not in nuevo_hash or not (MIN_HASH <= len(nuevo_hash) <= MAX_HASH):
            raise ValueError("El nuevo passwordHash no tiene un formato válido.")
        self.__passwordHash = nuevo_hash

    def tienePermiso(self, modulo: str) -> bool:
        """Consulta si el rol asignado al usuario permite acceder al módulo."""
        return self.__rol.tienePermiso(modulo)

    def __str__(self) -> str:
        # Nunca exponemos passwordHash en la representación de texto
        return f"Usuario '{self.__username}' | Empleado: {self.__empleado.obtenerNombre()} | Rol: {self.__rol.nombre}"