import os
import hashlib
import hmac


class ServicioCifrado:
    # Gestiona el hashing SHA-256 de datos personales y PBKDF2-HMAC-SHA256 de contraseñas

    def cifrar(self, dato: str) -> str:
        # Genera un hash SHA-256 irreversible para proteger datos sensibles (dirección, teléfono, email)
        if not isinstance(dato, str) or not dato.strip():
            raise ValueError("El dato a proteger debe ser un texto no vacío.")
        return hashlib.sha256(dato.strip().encode("utf-8")).hexdigest()

    @staticmethod
    def hashear_password(password: str) -> str:
        # Genera un hash seguro con salt aleatorio (formato: salt_hex:hash_hex)
        if not isinstance(password, str) or len(password) < 4:
            raise ValueError("La contraseña debe ser un texto de al menos 4 caracteres.")
        salt = os.urandom(16)
        hash_bytes = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
        return f"{salt.hex()}:{hash_bytes.hex()}"

    @staticmethod
    def verificar_password(password: str, password_hash: str) -> bool:
        # Verifica si una contraseña en texto plano coincide con su hash almacenado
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

    correo = "empleado@ecotech.cl"
    print("Hash SHA-256:", servicio.cifrar(correo))

    clave_hash = servicio.hashear_password("EcoTech2026!")
    print("Hash contraseña:", clave_hash)
    print("Clave correcta:", servicio.verificar_password("EcoTech2026!", clave_hash))
    print("Clave incorrecta:", servicio.verificar_password("OtraClave", clave_hash))