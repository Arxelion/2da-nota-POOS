import os
import hashlib
import hmac
from cryptography.fernet import Fernet, InvalidToken
from dotenv import load_dotenv

load_dotenv()


class ServicioCifrado:
    """Gestiona el cifrado reversible de datos personales y el hashing de contraseñas."""

    def __init__(self):
        clave = os.getenv("CLAVE_CIFRADO")
        if not clave:
            raise ValueError("Falta la variable CLAVE_CIFRADO en el archivo .env.")
        try:
            self.__fernet = Fernet(clave.encode("utf-8"))
        except Exception as e:
            raise ValueError("La CLAVE_CIFRADO en .env no tiene un formato Fernet válido.") from e

    def cifrar(self, dato: str) -> str:
        """Cifra un texto sensible (dirección, teléfono, email) y devuelve el token en texto."""
        if not isinstance(dato, str) or not dato.strip():
            raise ValueError("El dato a cifrar debe ser un texto no vacío.")
        return self.__fernet.encrypt(dato.strip().encode("utf-8")).decode("utf-8")

    def descifrar(self, dato_cifrado: str) -> str:
        """Descifra un token previamente cifrado por este servicio."""
        if not isinstance(dato_cifrado, str) or not dato_cifrado.strip():
            raise ValueError("El dato a descifrar debe ser un texto no vacío.")
        try:
            return self.__fernet.decrypt(dato_cifrado.encode("utf-8")).decode("utf-8")
        except InvalidToken:
            raise ValueError("No fue posible descifrar el dato (token inválido o clave incorrecta).")

    @staticmethod
    def hashear_password(password: str) -> str:
        """Genera un hash seguro con salt aleatorio (formato: salt_hex:hash_hex)."""
        if not isinstance(password, str) or len(password) < 4:
            raise ValueError("La contraseña debe ser un texto de al menos 4 caracteres.")
        salt = os.urandom(16)
        hash_bytes = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
        return f"{salt.hex()}:{hash_bytes.hex()}"

    @staticmethod
    def verificar_password(password: str, password_hash: str) -> bool:
        """Verifica si una contraseña en texto plano coincide con su hash almacenado."""
        if not isinstance(password, str) or not isinstance(password_hash, str):
            return False
        try:
            salt_hex, hash_esperado = password_hash.split(":")
            salt = bytes.fromhex(salt_hex)
            hash_actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000).hex()
            return hmac.compare_digest(hash_actual, hash_esperado)
        except ValueError:
            return False


if __name__ == "__main__":
    servicio = ServicioCifrado()

    # Prueba de cifrado reversible (datos personales)
    correo = "empleado@ecotech.cl"
    correo_cifrado = servicio.cifrar(correo)
    print("Cifrado:", correo_cifrado)
    print("Descifrado:", servicio.descifrar(correo_cifrado))

    # Prueba de hashing irreversible (contraseñas)
    clave_hash = servicio.hashear_password("EcoTech2026!")
    print("Hash guardado:", clave_hash)
    print("Clave correcta:", servicio.verificar_password("EcoTech2026!", clave_hash))
    print("Clave incorrecta:", servicio.verificar_password("OtraClave", clave_hash))