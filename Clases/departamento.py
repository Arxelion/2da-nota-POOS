from __future__ import annotations
from Clases.empleado import Empleado
from Clases.gerente import Gerente


class Departamento:
    """Agrupa empleados y un gerente opcional dentro de la empresa."""

    def __init__(self, id: int, nombre: str):
        if not isinstance(nombre, str) or not (2 <= len(nombre.strip()) <= 60):
            raise ValueError("El nombre del departamento debe tener entre 2 y 60 caracteres.")
        self.__id = id
        self.__nombre = nombre.strip()
        self.__empleados: list[Empleado] = []
        self.__gerente: Gerente | None = None

    def getId(self) -> int:
        return self.__id

    def getNombre(self) -> str:
        return self.__nombre

    def getEmpleados(self) -> list[Empleado]:
        return list(self.__empleados)

    def getGerente(self) -> Gerente | None:
        return self.__gerente

    def agregarEmpleado(self, emp: Empleado) -> None:
        """Agrega un empleado; si ya pertenecía a otro departamento, lo reasigna."""
        if not isinstance(emp, Empleado):
            raise TypeError("Solo se pueden agregar instancias de Empleado.")
        if emp in self.__empleados:
            raise ValueError(f"{emp.obtenerNombre()} ya pertenece a {self.__nombre}.")
        anterior = emp.getDepartamento()
        if anterior is not None:
            anterior.quitarEmpleado(emp)
        self.__empleados.append(emp)
        emp._setDepartamento(self)

    def quitarEmpleado(self, emp: Empleado) -> None:
        """Quita un empleado; si era el gerente, el departamento queda sin gerente."""
        if emp not in self.__empleados:
            raise ValueError(f"{emp.obtenerNombre()} no pertenece a {self.__nombre}.")
        self.__empleados.remove(emp)
        emp._setDepartamento(None)
        if emp is self.__gerente:
            self.__gerente = None

    def asignarGerente(self, emp: Gerente) -> None:
        """Designa al gerente del departamento; si no pertenece aún, lo agrega."""
        if not isinstance(emp, Gerente):
            raise TypeError("El gerente del departamento debe ser una instancia de Gerente.")
        if emp not in self.__empleados:
            self.agregarEmpleado(emp)
        self.__gerente = emp

    def __str__(self) -> str:
        gerente = self.__gerente.obtenerNombre() if self.__gerente else "sin gerente"
        return f"Departamento {self.__id} - {self.__nombre} ({len(self.__empleados)} empleados, gerente: {gerente})"