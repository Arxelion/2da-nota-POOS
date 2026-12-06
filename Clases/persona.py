from abc import ABC, abstractmethod


class Persona(ABC):
    """Clase base abstracta para personas del sistema EcoTech Solutions."""

    def __init__(self, id: int, nombre: str, direccion: str, telefono: str, email: str):
        self.__id = id
        self.__nombre = nombre
        self.__direccion = direccion
        self.__telefono = telefono
        self.__email = email

    @property
    def id(self) -> int:
        return self.__id

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def direccion(self) -> str:
        return self.__direccion

    @property
    def telefono(self) -> str:
        return self.__telefono

    @property
    def email(self) -> str:
        return self.__email

    def obtenerNombre(self) -> str:
        """Método compatible con Departamento y otras clases del diagrama."""
        return self.__nombre

    @abstractmethod
    def validarDatos(self) -> bool:
        """Valida los datos personales básicos alineados con la BD."""
        if not isinstance(self.__nombre, str) or not (2 <= len(self.__nombre.strip()) <= 100):
            return False
        if not isinstance(self.__direccion, str) or not self.__direccion.strip():
            return False
        if not isinstance(self.__email, str) or "@" not in self.__email or "." not in self.__email:
            return False
        if not isinstance(self.__telefono, str) or len(self.__telefono.strip()) < 8:
            return False
        return True

    def __str__(self) -> str:
        return f"{self.__id} - {self.__nombre}"