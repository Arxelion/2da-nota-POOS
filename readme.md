# EcoTech Solutions — Sistema de Gestión

**Asignatura:** TI3V21 – Programación Orientada a Objeto Seguro  
**Docente:** César Gutiérrez  
**Evaluación:** Sumativa Unidad 2 y Unidad 3  

### Equipo de trabajo y distribución de módulos
* **[Nombre Integrante 1]** *(Jefe de Grupo / Líder de Proyecto)*: Integración general en `main.py`, flujo de autenticación/menús por rol y consumo de servicios externos (`Serv/api_clima.py` y `Serv/api_divisas.py`).
* **[Nombre Integrante 2]**: Diseño e implementación de la base de datos SQLite (`Base_Datos/conexion.py`) y operaciones CRUD con validaciones (`Base_Datos/crud_*.py`).
* **[Nombre Integrante 3]**: Modelado e implementación de clases del dominio (`Clases/`), principios POO, cifrado/hashing (`servicio_cifrado.py`) y generación de informes (`informeExcel.py`, `informePDF.py`).

---

## 1. Descripción del proyecto

Este proyecto implementa el sistema de gestión interna para **EcoTech Solutions** en Python. Permite administrar empleados, gerentes, departamentos, proyectos, registros de horas trabajadas y cuentas de usuario, integrando persistencia local en **SQLite**, seguridad en el manejo de datos sensibles y consumo de **APIs externas** en tiempo real (clima para planificación de proyectos y tipo de cambio para conversión salarial).

Todo el sistema trabaja con el formato de fecha chileno **`DD-MM-YYYY`** tanto en consola como en la base de datos y en los reportes exportados.

---

## 2. Estructura del repositorio

```text
EcoTech_Solutions/
├── Base_Datos/
│   ├── __init__.py
│   ├── conexion.py           # Conexión SQLite, esquema con CHECK/FK y datos semilla
│   ├── crud_departamentos.py # CRUD de departamentos y asignación de gerentes/personal
│   ├── crud_empleados.py     # CRUD de empleados y gerentes
│   ├── crud_proyectos.py     # CRUD de proyectos y relación N:M empleado_proyecto
│   ├── crud_registros.py     # Registro, listado cronológico y aprobación de horas
│   └── crud_usuarios.py      # Gestión de usuarios, roles y consulta para login
├── Clases/
│   ├── __init__.py
│   ├── persona.py            # Clase base abstracta Persona(ABC)
│   ├── empleado.py           # Subclase de Persona
│   ├── gerente.py            # Subclase de Empleado con bono y aprobación de horas
│   ├── departamento.py       # Relación bidireccional con empleados y gerente
│   ├── proyecto.py           # Relación N:M con empleados y ciudad de ubicación
│   ├── registro_tiempo.py    # Horas trabajadas con validación y estado de aprobación
│   ├── rol.py                # Permisos por módulo
│   ├── usuario.py            # Cuenta vinculada a Empleado y Rol
│   ├── servicio_cifrado.py   # Cifrado Fernet y hashing PBKDF2-HMAC-SHA256
│   ├── informe.py            # Clase base abstracta Informe(ABC)
│   ├── informeExcel.py       # Exportación a .xlsx (openpyxl)
│   └── informePDF.py         # Exportación a .pdf (fpdf2)
├── Serv/
│   ├── __init__.py
│   ├── api_clima.py          # Consumo de OpenWeatherMap
│   └── api_divisas.py        # Consumo de Open ER API (CLP a USD/EUR/GBP)
├── main.py                   # Punto de entrada, login y menús dinámicos por rol
├── requirements.txt          # Dependencias externas del proyecto
├── .env.example              # Plantilla de variables de entorno (sin claves reales)
└── .gitignore                # Exclusión de .env, .venv, __pycache__ y archivos .db
```

---

## 3. Decisiones técnicas y arquitectura

### 3.1 Programación Orientada a Objetos (`Clases/`)
Tradujimos el diagrama UML de la Unidad 1 aplicando los cuatro pilares de la POO:
* **Abstracción:** Definimos `Persona(ABC)` e `Informe(ABC)` con `@abstractmethod` para impedir instanciar clases incompletas y obligar a las subclases a implementar `validarDatos()`, `generar()` y `exportar()`.
* **Herencia:** `Gerente` hereda de `Empleado` (y este de `Persona`), mientras que `InformeExcel` e `InformePDF` heredan de `Informe`, reutilizando la construcción base de filas (`_construir_filas_base()`).
* **Polimorfismo:** `Gerente` sobrescribe `obtenerSalario()` sumando su bono gerencial al salario base, y cada subclase de `Informe` implementa su propia exportación (`.xlsx` o `.pdf`). Además, todas las entidades implementan `__str__()` para presentarse de forma limpia en consola y reportes.
* **Encapsulamiento:** Los atributos se manejan como privados (`__atributo`) expuestos mediante `@property`, y las colecciones internas (`__empleados`, `__permisos`) se devuelven como copias defensivas (`list(...)`) para evitar modificaciones externas sin validación.

### 3.2 Base de datos y operaciones CRUD (`Base_Datos/`)
* **Motor SQLite (`sqlite3`):** Elegimos la librería oficial de Python por su portabilidad local y soporte de transacciones. La ruta a `conexion.db` se calcula con `Path(__file__).resolve().parent` para que la base de datos se cree siempre dentro de `Base_Datos/`.
* **Configuración segura de conexión:** Cada conexión activa `PRAGMA foreign_keys = ON` (obligatorio en SQLite para hacer cumplir las llaves foráneas), modo `WAL`, `busy_timeout = 5000` y `row_factory = sqlite3.Row`.
* **Restricciones reales en SQLite:** Como SQLite no limita el largo en columnas `VARCHAR(N)`, agregamos restricciones `CHECK` con `typeof()`, `length(trim())` y `GLOB '[0-3][0-9]-[0-1][0-9]-[0-9][0-9][0-9][0-9]'` para exigir fechas en formato `DD-MM-YYYY`.
* **Integridad referencial:** Aplicamos `ON DELETE SET NULL` en departamentos/gerentes (borrar un departamento no borra a sus empleados), `ON DELETE CASCADE` en usuarios y asignaciones, y `ON DELETE RESTRICT` en roles y proyectos con horas registradas para proteger el historial.
* **Prevención de inyección SQL y manejo de errores:** Todas las consultas usan marcadores `?`, las actualizaciones dinámicas en `actualizar_empleado()` pasan por una lista blanca de columnas permitidas, y cada operación utiliza `try / except / finally` con `rollback()` y cierre garantizado de conexión.

### 3.3 Seguridad, cifrado y control de acceso
* **Separación de criptografía (`ServicioCifrado`):**
  * **Fernet (cifrado simétrico reversible):** Se usa para dirección, teléfono y email, ya que deben almacenarse protegidos en SQLite pero recuperarse en texto plano para usuarios autorizados.
  * **PBKDF2-HMAC-SHA256 (hashing irreversible con salt):** Se usa para las contraseñas en `usuarios`, con 16 bytes de *salt* aleatorio por cuenta (`os.urandom(16)`), 100.000 iteraciones y comparación en tiempo constante con `hmac.compare_digest()`.
* **Protección de secretos:** Las claves (`CLAVE_CIFRADO` y `OPENWEATHER_API_KEY`) se cargan desde `.env` usando `python-dotenv` y nunca se incluyen en el código fuente ni en la entrega.
* **Roles y permisos:** El menú principal de `main.py` se construye dinámicamente consultando `usuario.tienePermiso(modulo)`:
  * **Administrador:** Acceso total, incluyendo gestión de usuarios y roles.
  * **Gerente:** Gestión de empleados, departamentos, proyectos, aprobación de horas, APIs e informes.
  * **Empleado:** Consulta de proyectos y registro/visualización únicamente de sus propias horas.

### 3.4 Consumo de APIs externas (`Serv/`)
* **`api_clima.py`:** Consulta OpenWeatherMap en español y unidades métricas usando `requests` con `timeout=5`. Valida entradas vacías, maneja códigos HTTP (`200`, `401`, `404`) y captura errores de red o JSON sin exponer la API key ni trazas técnicas.
* **`api_divisas.py`:** Consulta `open.er-api.com` (base `CLP`) validando contra una lista blanca (`dolar`, `euro`, `libra`), calcula el valor unitario en pesos chilenos y permite convertir el salario total de un empleado (salario base + bono) a divisa extranjera.

---

## 4. Instalación y ejecución

### Requisitos previos
* Python 3.10 o superior (`python --version`).

### Pasos de configuración
1. **Descomprimir el proyecto y abrir la carpeta raíz** (donde está `main.py`).
2. **Crear y activar el entorno virtual (`.venv`):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   *(Si PowerShell bloquea scripts, ejecutar una sola vez: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`.)*
3. **Instalar dependencias:**
   ```powershell
   pip install -r requirements.txt
   ```
4. **Crear el archivo `.env` en la raíz del proyecto** (guiándose por `.env.example`):
   Para generar una clave Fernet válida:
   ```powershell
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
   Contenido del archivo `.env`:
   ```env
   OPENWEATHER_API_KEY=tu_api_key_de_openweathermap
   CLAVE_CIFRADO=tu_clave_fernet_generada=
   ```
5. **Ejecutar la aplicación:**
   ```powershell
   python main.py
   ```

Al iniciar por primera vez se crea automáticamente `Base_Datos/conexion.db` con los roles, departamentos iniciales y la cuenta administradora:
* **Usuario:** `admin`
* **Contraseña:** `trabajo2poo`

Los informes exportados en `.xlsx` y `.pdf` se guardan automáticamente en la carpeta `reportes/`.

---

## 5. Registro de uso crítico de Inteligencia Artificial

Durante el desarrollo utilizamos herramientas de IA como apoyo técnico para validar decisiones de diseño, seguridad y depuración. A continuación se documentan las principales consultas de guía realizadas y cómo aplicamos ese criterio en el proyecto:

1. **Consulta:** En nuestro diagrama UML tenemos `Persona` (padre de `Empleado`) e `Informe` (padre de `InformeExcel` e `InformePDF`). ¿Conviene hacerlas clases abstractas en Python o dejarlas como clases normales?  
   **Orientación recibida y decisión:** Se recomendó usar `ABC` y `@abstractmethod` para evitar instanciar clases genéricas incompletas y obligar a las subclases a implementar `validarDatos`, `generar` y `exportar`. Adoptamos este enfoque en `persona.py` e `informe.py`.

2. **Consulta:** Si en `Departamento` y `Proyecto` tengo un getter que devuelve la lista privada `__empleados`, ¿puede otra parte del código modificarla con `.append()` saltándose mis validaciones?  
   **Orientación recibida y decisión:** En Python las listas se pasan por referencia, por lo que devolver la lista original rompe el encapsulamiento. Aplicamos copias defensivas (`list(self.__empleados)`) en los getters.

3. **Consulta:** Un departamento tiene empleados y cada empleado conoce su departamento. ¿Cómo actualizo ambos lados al asignar a alguien sin caer en un bucle infinito?  
   **Orientación recibida y decisión:** Centralizar la coordinación en `Departamento.agregarEmpleado()` y usar un setter interno `_setDepartamento()` en `Empleado` que solo asigne la referencia sin volver a invocar al departamento.

4. **Consulta:** `Gerente` hereda de `Empleado`, pero suma un bono gerencial. ¿Conviene crear un método aparte o sobrescribir `obtenerSalario()`?  
   **Orientación recibida y decisión:** Sobrescribir `obtenerSalario()` usando `super().obtenerSalario() + self.__bonoGerencial` para mantener polimorfismo real al calcular sueldos en reportes y conversiones de divisas.

5. **Consulta:** Definimos columnas `VARCHAR(100)` en SQLite, pero al probar igual nos dejó guardar textos mucho más largos. ¿Por qué ocurre y cómo limitamos el largo en la BD?  
   **Orientación recibida y decisión:** SQLite ignora el límite numérico de `VARCHAR(N)`. Reemplazamos ese supuesto por restricciones `CHECK (typeof(col) = 'text' AND length(trim(col)) BETWEEN min AND max)` en `conexion.py`.

6. **Consulta:** Configuramos llaves foráneas en las tablas de SQLite, pero al insertar un `departamento_id` inexistente no lanzó error. ¿Qué falta activar?  
   **Orientación recibida y decisión:** SQLite desactiva las llaves foráneas por defecto en cada conexión. Agregamos `PRAGMA foreign_keys = ON;` en `obtener_conexion()`.

7. **Consulta:** Al eliminar departamentos, empleados o proyectos, ¿qué regla `ON DELETE` conviene usar para no perder historial ni dejar datos huérfanos?  
   **Orientación recibida y decisión:** Configuramos `ON DELETE SET NULL` en `empleados.departamento_id` y `departamentos.gerente_id`, `ON DELETE CASCADE` en `usuarios` y `empleado_proyecto`, y `ON DELETE RESTRICT` en `registros_tiempo.proyecto_id` y `usuarios.rol_id`.

8. **Consulta:** Para actualizar campos dinámicos en `empleados` con `**campos`, ¿basta con usar marcadores `?` en los valores para evitar inyección SQL?  
   **Orientación recibida y decisión:** Los marcadores `?` protegen los valores, pero los nombres de columnas dinámicas también deben validarse. Implementamos una lista blanca (`columnas_permitidas`) en `actualizar_empleado()`.

9. **Consulta:** Al validar IDs, horas y salarios con `isinstance(valor, (int, float))`, Python acepta `True` y `False`. ¿Por qué pasa esto y cómo lo evitamos?  
   **Orientación recibida y decisión:** En Python `bool` hereda de `int`. Agregamos la verificación explícita `isinstance(valor, bool)` en todos los módulos CRUD para rechazar booleanos.

10. **Consulta:** Para proteger los datos en SQLite, ¿conviene cifrar dirección, teléfono, email y contraseñas todo con Fernet o separar los mecanismos?  
    **Orientación recibida y decisión:** Separar ambos casos: Fernet (reversible) para datos de contacto que deben mostrarse a roles autorizados, y PBKDF2-HMAC-SHA256 (irreversible) para contraseñas.

11. **Consulta:** Inicialmente validábamos contraseñas con `hashlib.sha256` simple y comparación `==`. ¿Qué riesgos tiene y cómo mejorarlo?  
    **Orientación recibida y decisión:** SHA-256 sin *salt* es vulnerable a fuerza bruta y tablas arcoíris. Migramos `usuario.py` y `conexion.py` a `pbkdf2_hmac` con salt aleatorio de 16 bytes, 100.000 iteraciones y verificación en tiempo constante con `hmac.compare_digest()`.

12. **Consulta:** ¿Cómo debemos manejar la clave Fernet y la API key de OpenWeatherMap para no exponerlas al subir o comprimir el proyecto?  
    **Orientación recibida y decisión:** Usar `.env` con `python-dotenv`, excluir `.env` en `.gitignore` y entregar únicamente `.env.example` como plantilla sin secretos reales.

13. **Consulta:** Al consumir APIs externas de clima y divisas con `requests`, ¿qué errores debemos controlar para que el sistema no se detenga ni filtre información sensible?  
    **Orientación recibida y decisión:** Validar entradas antes de la petición, fijar `timeout=5`, revisar códigos HTTP (`200`, `401`, `404`), capturar `Timeout`, `RequestException` y errores de JSON, y mostrar solo avisos genéricos al usuario.

14. **Consulta:** Al cambiar las fechas al formato chileno `DD-MM-YYYY`, `ORDER BY fecha DESC` en SQLite ordenaba por día en vez de por año. ¿Cómo ordenar cronológicamente sin cambiar el formato guardado?  
    **Orientación recibida y decisión:** Usar `substr(fecha, 7, 4) DESC, substr(fecha, 4, 2) DESC, substr(fecha, 1, 2) DESC` en `crud_registros.py` y validar fechas reales de calendario con `datetime.strptime(texto, "%d-%m-%Y")`.

15. **Consulta:** Al exportar informes a PDF con `fpdf2` usando `pdf.multi_cell(0, 7, texto)`, el programa lanzaba `Not enough horizontal space to render a single character` en la segunda línea. ¿Por qué ocurre y cómo solucionarlo?  
    **Orientación recibida y decisión:** El cursor horizontal quedaba pegado al margen derecho tras la primera celda. Lo corregimos en `informePDF.py` activando `set_auto_page_break`, posicionando `pdf.set_x(pdf.l_margin)` antes de cada línea, usando `pdf.epw` con `new_x="LMARGIN", new_y="NEXT"` y limpiando caracteres fuera de `latin-1`.