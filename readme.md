# EcoTech Solutions — Sistema de Gestión (POO)

Aplicación de consola en Python con base de datos local **SQLite**, cifrado de datos personales (**Fernet**), hashing de contraseñas (**PBKDF2-HMAC-SHA256**), consumo de APIs externas (clima y divisas) y exportación de informes en **Excel (`.xlsx`)** y **PDF (`.pdf`)**.

---

## 1. Estructura del proyecto

```text
2da-nota-POOS/
├── Base_Datos/
│   ├── conexion.py           # Esquema SQLite con restricciones CHECK y datos semilla
│   ├── crud_departamentos.py
│   ├── crud_empleados.py
│   ├── crud_proyectos.py
│   ├── crud_registros.py
│   └── crud_usuarios.py
├── Clases/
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
│   ├── api_clima.py          # OpenWeatherMap
│   └── api_divisas.py        # Open ER API (CLP a USD/EUR/GBP)
├── main.py                   # Punto de entrada y menús por rol
├── requirements.txt
└── .env.example