from datetime import date
from Clases.empleado import Empleado
from Clases.registro_tiempo import RegistroTiempo


class Gerente(Empleado):
    """Subclase de Empleado con bono gerencial y capacidad de aprobar registros."""

    def __init__(
        self,
        id: int,
        nombre: str,
        direccion: str,
        telefono: str,
        email: str,
        fechaInicioContrato: date,
        salario: float,
        bonoGerencial: float = 0.0,
    ):
        super().__init__(id, nombre, direccion, telefono, email, fechaInicioContrato, salario)
        self.__bonoGerencial = float(bonoGerencial)

    @property
    def bonoGerencial(self) -> float:
        return self.__bonoGerencial

    def validarDatos(self) -> bool:
        if not super().validarDatos():
            return False
        if not (0 <= self.__bonoGerencial <= 1_000_000_000):
            return False
        return True

    def obtenerSalario(self) -> float:
        """Retorna el salario base más el bono gerencial."""
        return super().obtenerSalario() + self.__bonoGerencial

    def aprobarRegistro(self, registro: RegistroTiempo) -> bool:
        """Aprueba un registro de tiempo si es una instancia válida."""
        if not isinstance(registro, RegistroTiempo):
            raise TypeError("Debe proporcionar una instancia de RegistroTiempo.")
        if not registro.validar():
            return False
        registro.aprobar()
        return True

    def __str__(self) -> str:
        dep = self.getDepartamento().getNombre() if self.getDepartamento() else "Sin departamento"
        return (
            f"Gerente {self.id} - {self.obtenerNombre()} | Depto: {dep} "
            f"| Salario Total: ${self.obtenerSalario():,.0f} (Bono: ${self.__bonoGerencial:,.0f})"
        )