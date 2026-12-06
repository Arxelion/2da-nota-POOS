from __future__ import annotations
from datetime import date
from Clases.empleado import Empleado


class Proyecto:
    """Representa un proyecto de EcoTech Solutions y sus empleados asignados."""

    def __init__(
        self,
        id: int,
        nombre: str,
        descripcion: str | None,
        fechaInicio: date,
        ciudadUbicacion: str | None = None,
    ):
        if not isinstance(nombre, str) or not (2 <= len(nombre.strip()) <= 100):
            raise ValueError("El nombre del proyecto debe tener entre 2 y 100 caracteres.")
        if descripcion is not None and len(descripcion) > 500:
            raise ValueError("La descripción no puede superar los 500 caracteres.")
        if ciudadUbicacion is not None and len(ciudadUbicacion.strip()) > 80:
            raise ValueError("La ciudad de ubicación no puede superar los 80 caracteres.")
        if not isinstance(fechaInicio, date):
            raise TypeError("fechaInicio debe ser una instancia de datetime.date.")

        self.__id = id
        self.__nombre = nombre.strip()
        self.__descripcion = descripcion.strip() if isinstance(descripcion, str) and descripcion.strip() else None
        self.__fechaInicio = fechaInicio
        self.__ciudadUbicacion = ciudadUbicacion.strip() if isinstance(ciudadUbicacion, str) and ciudadUbicacion.strip() else None
        self.__empleados: list[Empleado] = []

    @property
    def id(self) -> int:
        return self.__id

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def descripcion(self) -> str | None:
        return self.__descripcion

    @property
    def fechaInicio(self) -> date:
        return self.__fechaInicio

    @property
    def ciudadUbicacion(self) -> str | None:
        return self.__ciudadUbicacion

    @property
    def empleados(self) -> list[Empleado]:
        return list(self.__empleados)

    def asignarEmpleado(self, emp: Empleado) -> None:
        """Asigna un empleado al proyecto manteniendo la relación bidireccional."""
        if not isinstance(emp, Empleado):
            raise TypeError("Debe proporcionar una instancia de Empleado.")
        if emp not in self.__empleados:
            self.__empleados.append(emp)
            if self not in emp.proyectos:
                emp.proyectos.append(self)

    def desasignarEmpleado(self, emp: Empleado) -> None:
        """Quita la asignación de un empleado al proyecto."""
        if emp in self.__empleados:
            self.__empleados.remove(emp)
            if self in emp.proyectos:
                emp.proyectos.remove(self)

    def __str__(self) -> str:
        ciudad = self.__ciudadUbicacion or "Sin ubicación"
        return (
            f"Proyecto {self.__id} - {self.__nombre} | Inicio: {self.__fechaInicio.strftime('%d-%m-%Y')} "
            f"| Ciudad: {ciudad} | Empleados: {len(self.__empleados)}"
        )