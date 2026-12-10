import hashlib


class ServicioCifrado:
    # Gestiona la protección de datos personales y contraseñas usando SHA-256

    def cifrar(self, dato: str) -> str:
        # Genera un hash SHA-256 para proteger datos sensibles (dirección, teléfono, email)
        if not isinstance(dato, str) or not dato.strip():
            raise ValueError("El dato a proteger debe ser un texto no vacío.")
        return hashlib.sha256(dato.strip().encode("utf-8")).hexdigest()

    @staticmethod
    def hashear_password(password: str) -> str:
        # Genera el hash SHA-256 de la contraseña en formato hexadecimal (64 caracteres)
        if not isinstance(password, str) or len(password) < 4:
            raise ValueError("La contraseña debe ser un texto de al menos 4 caracteres.")
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    @staticmethod
    def verificar_password(password: str, password_hash: str) -> bool:
        # Compara el hash SHA-256 de la contraseña ingresada con el hash guardado
        if not isinstance(password, str) or not isinstance(password_hash, str):
            return False
        hash_actual = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return hash_actual == password_hash


if __name__ == "__main__":
    servicio = ServicioCifrado()

    correo = "empleado@ecotech.cl"
    print("Hash SHA-256:", servicio.cifrar(correo))

    clave_hash = servicio.hashear_password("EcoTech2026!")
    print("Hash contraseña:", clave_hash)
    print("Clave correcta:", servicio.verificar_password("EcoTech2026!", clave_hash))
    print("Clave incorrecta:", servicio.verificar_password("OtraClave", clave_hash))