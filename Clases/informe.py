from abc import ABC, abstractmethod


class Informe(ABC):
    """Clase base abstracta para la generación y exportación de informes."""

    def __init__(
        self,
        titulo: str,
        empleados: list | None = None,
        departamentos: list | None = None,
        proyectos: list | None = None,
        registros_tiempo: list | None = None,
    ):
        if not isinstance(titulo, str) or not titulo.strip():
            raise ValueError("El informe debe tener un título válido.")
        self._titulo = titulo.strip()
        self._empleados = empleados or []
        self._departamentos = departamentos or []
        self._proyectos = proyectos or []
        self._registros_tiempo = registros_tiempo or []
        self._filas: list[list[str]] = []

    @property
    def titulo(self) -> str:
        return self._titulo

    def _construir_filas_base(self) -> list[list[str]]:
        """Construye la tabla unificada [Categoría, Detalle] a partir de las entidades."""
        filas: list[list[str]] = []
        for dep in self._departamentos:
            filas.append(["Departamento", str(dep)])
        for emp in self._empleados:
            filas.append(["Empleado", str(emp)])
        for proy in self._proyectos:
            filas.append(["Proyecto", str(proy)])
        for reg in self._registros_tiempo:
            filas.append(["RegistroTiempo", str(reg)])
        return filas

    @abstractmethod
    def generar(self) -> None:
        pass

    @abstractmethod
    def exportar(self, ruta: str) -> None:
        pass