from abc import ABC, abstractmethod

class Persona (ABC):

    def __init__(self, id: int , nombre: str, direccion: str, telefono: str, email: str):
        self.__id = id
        self.__nombre = nombre
        self.__direccion = direccion
        self.__telefono = telefono
        self.__email = email

    #getters: mantienen el encapsulamiento y permiten lecturas desde subclases
    @property
    def id(self) -> int:
        return self.__id
    @property
    def direccion(self) -> str:
        return self.__direccion
    @property
    def telefono(self) -> str:
        return self.__telefono
    @property
    def email(self) -> str:
        return self.__email
    @property
    def obtenerNombte(self) -> str:
        return self.__nombre

    @abstractmethod
    def validarDatos(self) -> bool:
        """Valida los datos personales basicos."""
        if not self.__nombre or not self.__nombre.strip():
            return False
        if "@" not in self.__email:
            return False
        if len(self.__telefono.strip()) < 12:
            return False
        return True