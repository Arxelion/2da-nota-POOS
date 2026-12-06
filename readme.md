# EcoTech Solutions — Sistema de Gestión (POO Seguro)

Aplicación de consola en Python con base de datos local **SQLite**, cifrado reversible de datos personales (**Fernet**), hashing irreversible de contraseñas (**PBKDF2-HMAC-SHA256**), consumo de APIs externas (clima y divisas) y exportación de informes en **Excel (`.xlsx`)** y **PDF (`.pdf`)**.

---

## 1. Estructura del proyecto

```text
2da-nota-POOS/
├── Base_Datos/
│   ├── __init__.py
│   ├── conexion.py           # Esquema SQLite (CHECK, FK, WAL) y datos semilla
│   ├── crud_departamentos.py
│   ├── crud_empleados.py
│   ├── crud_proyectos.py
│   ├── crud_registros.py
│   └── crud_usuarios.py
├── Clases/
│   ├── __init__.py
│   ├── persona.py
│   ├── empleado.py
│   ├── gerente.py
│   ├── departamento.py
│   ├── proyecto.py
│   ├── registro_tiempo.py
│   ├── rol.py
│   ├── usuario.py
│   ├── servicio_cifrado.py
│   ├── informe.py
│   ├── informeExcel.py
│   └── informePDF.py
├── Serv/
│   ├── __init__.py
│   ├── api_clima.py          # OpenWeatherMap
│   └── api_divisas.py        # Open ER API (CLP a USD/EUR/GBP)
├── main.py                   # Punto de entrada, login y menús por rol
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## 2. Requisitos previos

* **Python 3.10 o superior** (`python --version`).
* **Git** (`git --version`) si clonas el repositorio.

---

## 3. Instalación y configuración

1. **Clonar el repositorio y entrar a la carpeta del proyecto:**
   ```powershell
   git clone https://github.com/Arxelion/2da-nota-POOS.git
   cd 2da-nota-POOS
   ```

2. **Crear y activar el entorno virtual (`.venv`):**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   *(Si PowerShell bloquea la ejecución de scripts, corre una sola vez: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` y vuelve a activar `.venv`.)*

3. **Instalar las dependencias:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Configurar el archivo `.env` en la raíz del proyecto:**
   Genera una clave Fernet válida con:
   ```powershell
   python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
   ```
   Crea un archivo llamado `.env` (no se sube a Git) basándote en `.env.example`:
   ```env
   OPENWEATHER_API_KEY=tu_api_key_de_openweathermap
   CLAVE_CIFRADO=tu_clave_fernet_generada=
   ```

---

## 4. Ejecución del sistema

Con el entorno virtual `(.venv)` activo en la raíz del repositorio:

```powershell
python main.py
```

Al ejecutarse por primera vez, el sistema crea automáticamente `Base_Datos/conexion.db` con las tablas, restricciones en formato de fecha chileno (`DD-MM-YYYY`), roles, departamentos base y el usuario administrador inicial:

* **Usuario:** `admin`
* **Contraseña:** `trabajo2poo`

Los informes exportados en Excel y PDF se guardan automáticamente en la carpeta `reportes/`.

---

## 5. Funcionalidades por rol

* **Administrador:** Acceso completo (empleados/gerentes, departamentos, proyectos, registros de tiempo, APIs externas, informes y gestión de usuarios/roles).
* **Gerente:** Gestión de empleados, departamentos, proyectos, aprobación de horas, consultas a APIs e informes.
* **Empleado:** Consulta de proyectos y registro/visualización de sus propias horas trabajadas.

---

## 6. Flujo diario con Git

* **Antes de comenzar a trabajar:**
  ```powershell
  git pull origin main
  ```
* **Al terminar los cambios:**
  ```powershell
  git status
  git add .
  git commit -m "Describe tu avance"
  git push origin main
  ```