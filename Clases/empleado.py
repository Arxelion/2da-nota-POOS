from __future__ import annotations
from datetime import date
from Clases.persona import Persona
from Clases.registro_tiempo import RegistroTiempo


class Empleado(Persona):
    """Representa a un empleado contratado en EcoTech Solutions."""

    def __init__(
        self,
        id: int,
        nombre: str,
        direccion: str,
        telefono: str,
        email: str,
        fechaInicioContrato: date,
        salario: float,
    ):
        super().__init__(id, nombre, direccion, telefono, email)
        self.__fechaInicioContrato = fechaInicioContrato
        self.__salario = float(salario)
        self.__departamento = None
        self.__proyectos: list = []
        self.__registros_tiempo: list[RegistroTiempo] = []

    @property
    def fechaInicioContrato(self) -> date:
        return self.__fechaInicioContrato

    @property
    def salario(self) -> float:
        return self.__salario

    @property
    def proyectos(self) -> list:
        """Lista de proyectos asignados (usada por Proyecto.asignarEmpleado)."""
        return self.__proyectos

    @property
    def registrosTiempo(self) -> list[RegistroTiempo]:
        return list(self.__registros_tiempo)

    def validarDatos(self) -> bool:
        """Valida datos heredados, fecha de contrato y rango de salario de la BD."""
        if not super().validarDatos():
            return False
        if not isinstance(self.__fechaInicioContrato, date):
            return False
        if not (0 <= self.__salario <= 1_000_000_000):
            return False
        return True

    def obtenerSalario(self) -> float:
        return self.__salario

    def getDepartamento(self):
        return self.__departamento

    def _setDepartamento(self, dep) -> None:
        """Setter interno invocado por Departamento para mantener consistencia bidireccional."""
        self.__departamento = dep

    def asignarDepartamento(self, dep) -> None:
        """Asigna al empleado a un departamento usando la lógica del departamento si existe."""
        if dep is None:
            if self.__departamento is not None:
                self.__departamento.quitarEmpleado(self)
            self.__departamento = None
        elif hasattr(dep, "agregarEmpleado"):
            dep.agregarEmpleado(self)
        else:
            self.__departamento = dep

    def registrarHoras(
        self,
        fecha: date,
        horas: float,
        descripcion: str,
        proyecto=None,
    ) -> RegistroTiempo:
        """Crea, valida y agrega un registro de tiempo para el empleado."""
        registro = RegistroTiempo(
            fecha=fecha,
            horas=horas,
            descripcion=descripcion,
            empleado=self,
            proyecto=proyecto,
        )
        if not registro.validar():
            raise ValueError("Registro de tiempo inválido (revisa fecha, horas entre 0.5 y 24 y descripción).")
        self.__registros_tiempo.append(registro)
        return registro

    def __str__(self) -> str:
        dep = self.__departamento.getNombre() if self.__departamento else "Sin departamento"
        return f"Empleado {self.id} - {self.obtenerNombre()} | Depto: {dep} | Salario: ${self.obtenerSalario():,.0f}"