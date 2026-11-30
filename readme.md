# EcoTech Solutions — Guía de configuración en PC de casa

Pasos rápidos para clonar el proyecto, levantar el entorno virtual y dejar todo listo para programar en tu computador personal.

---

## 1. Requisitos previos en el PC de casa
* Tener **Git** instalado (`git --version` en terminal).
* Tener **Python 3** instalado (`python --version` en terminal).
* Tener **VS Code** (opcional, pero recomendado para trabajar cómodo).

---

## 2. Clonar el repositorio y entrar a la carpeta
Abre una terminal en la carpeta donde quieras guardar el proyecto y ejecuta:

```powershell
git clone [https://github.com/Arxelion/2da-nota-POOS.git](https://github.com/Arxelion/2da-nota-POOS.git)
cd 2da-nota-POOS
```

*(Si dentro del repositorio la carpeta del código está en `ecotech_solutions`, entra ahí con `cd ecotech_solutions` antes de ejecutar los scripts).*

---

## 3. Crear y activar el entorno virtual (`.venv`)
No se descarga el entorno virtual desde GitHub porque está ignorado por `.gitignore`; créalo limpio en tu casa:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

> **Si PowerShell bloquea la activación por permisos:**
> ```powershell
> Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
> .venv\Scripts\activate
> ```

Verifica que al inicio de la línea de la terminal aparezca **`(.venv)`**.

---

## 4. Instalar librerías externas
Con `(.venv)` activo, instala las librerías que usamos en el proyecto:

```powershell
pip install requests python-dotenv
```

*(Nota: `sqlite3` ya viene incluido en la librería estándar de Python, no hace falta instalarlo).*

---

## 5. Archivo `.env` (si aplica)
El archivo `.env` tampoco se sube a GitHub por seguridad. Si necesitas variables de entorno o claves de API, créalo manualmente en la raíz del proyecto en tu casa.

---

## 6. Probar que todo responde
Ejecuta tu módulo de divisas para comprobar que el entorno y `requests` funcionan bien:

```powershell
python Serv/api_divisas.py
```

---

## 7. Flujo diario entre PC del trabajo y PC de casa
* **Antes de empezar a programar en un PC:**
  ```powershell
  git pull
  ```
* **Al terminar de avanzar y antes de cerrar/irte:**
  ```powershell
  git add .
  git commit -m "Describe tu avance"
  git push
  ```