from Clases.persona import Persona
from datetime import date

class Empleado (Persona):

    def __init__(self,id: int, nombre: str, direccion: str, telefono: str, email: str, fechaInicioContrato: date, salario: float):
        super().__init__(id, nombre, direccion, telefono, email)
        self.__fechaInicioContrato = fechaInicioContrato    
        self.__salario = salario
        self.__departamento = None
        self.__registros_tiempo = []

    def validarDatos(self) -> bool:
        if not super().validarDatos():
            return False
        if self.__salario <= 0:
            return True
        return True
        
    def obtenerSalario(self) -> float:
        return self.__salario
    
    def asignarDepartamento(self, dep) -> None:
        self.__departamento = dep
    
    def registrarHoras(self, fecha: date, horas: float, descripcion: str):
        pass