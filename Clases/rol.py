class Rol:
    """Define un rol del sistema y los módulos a los que tiene acceso."""

    def __init__(
        self,
        nombre: str,
        permisos: list[str] | str | None = None,
        id: int | None = None,
    ):
        if not isinstance(nombre, str) or not (2 <= len(nombre.strip()) <= 40):
            raise ValueError("El nombre del rol debe tener entre 2 y 40 caracteres.")
        self.__id = id
        self.__nombre = nombre.strip()

        # Permite inicializar desde una lista o desde el texto separado por comas de SQLite
        if isinstance(permisos, str):
            self.__permisos = [p.strip() for p in permisos.split(",") if p.strip()]
        elif isinstance(permisos, list):
            self.__permisos = [str(p).strip() for p in permisos if str(p).strip()]
        else:
            self.__permisos = []

    @property
    def id(self) -> int | None:
        return self.__id

    @property
    def nombre(self) -> str:
        return self.__nombre

    @property
    def permisos(self) -> list[str]:
        return list(self.__permisos)

    def permisosModulos(self) -> list[str]:
        return list(self.__permisos)

    def tienePermiso(self, modulo: str) -> bool:
        """Verifica si el rol tiene acceso al módulo indicado."""
        return isinstance(modulo, str) and modulo.strip() in self.__permisos

    def __str__(self) -> str:
        return f"Rol {self.__nombre} ({', '.join(self.__permisos)})"