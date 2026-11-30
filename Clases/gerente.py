from Clases.empleado import Empleado
from datetime import date

class Gerente(Empleado):

    def __init__(self, id: int, nombre: str, direccion: str, telefono: str, email: str, fechaInicioContrato: date, salario: float, bonoGerencial: float):
        super().__init__(id, nombre, direccion, telefono, email, fechaInicioContrato, salario)
        self.__bonoGerencial =  bonoGerencial

    def obtenerSalario(self) -> float:
        return super().obtenerSalario() + self.__bonoGerencial

    def aprobarRegistro(self) -> None:
        pass