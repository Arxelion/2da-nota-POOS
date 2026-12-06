from datetime import date


class RegistroTiempo:
    """Representa un bloque de horas trabajadas por un empleado en un proyecto."""

    def __init__(
        self,
        fecha: date,
        horas: float,
        descripcion: str,
        empleado=None,
        proyecto=None,
        id: int | None = None,
        aprobado: bool = False,
    ):
        self.__id = id
        self.__fecha = fecha
        self.__horas = float(horas)
        self.__descripcion = descripcion
        self.__empleado = empleado
        self.__proyecto = proyecto
        self.__aprobado = bool(aprobado)

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def fecha(self) -> date:
        return self.__fecha

    @property
    def horas(self) -> float:
        return self.__horas

    @property
    def descripcion(self) -> str:
        return self.__descripcion

    @property
    def empleado(self):
        return self.__empleado

    @property
    def proyecto(self):
        return self.__proyecto

    @property
    def aprobado(self) -> bool:
        return self.__aprobado

    def aprobar(self) -> None:
        """Marca el registro de tiempo como aprobado."""
        self.__aprobado = True

    def validar(self) -> bool:
        """Valida reglas alineadas con la tabla registros_tiempo en SQLite."""
        horas_validas = not isinstance(self.__horas, bool) and 0.5 <= float(self.__horas) <= 24.0
        descripcion_valida = isinstance(self.__descripcion, str) and (3 <= len(self.__descripcion.strip()) <= 400)
        fecha_ok = isinstance(self.__fecha, date)
        return horas_validas and descripcion_valida and fecha_ok

    def __str__(self) -> str:
        emp = self.__empleado.obtenerNombre() if self.__empleado else "Sin empleado"
        proy = self.__proyecto.nombre if self.__proyecto else "Sin proyecto"
        estado = "Aprobado" if self.__aprobado else "Pendiente"
        return f"{self.__fecha.strftime('%d-%m-%Y')} | {emp} | {proy} | {self.__horas}h | {estado} | {self.__descripcion}"