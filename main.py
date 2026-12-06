from datetime import date, datetime
from getpass import getpass
from pathlib import Path

from Base_Datos.conexion import inicializar_bd
from Base_Datos import (
    crud_departamentos,
    crud_empleados,
    crud_proyectos,
    crud_registros,
    crud_usuarios,
)
from Clases.departamento import Departamento
from Clases.empleado import Empleado
from Clases.gerente import Gerente
from Clases.informeExcel import InformeExcel
from Clases.informePDF import InformePDF
from Clases.proyecto import Proyecto
from Clases.registro_tiempo import RegistroTiempo
from Clases.rol import Rol
from Clases.servicio_cifrado import ServicioCifrado
from Clases.usuario import Usuario
from Serv.api_clima import obtener_clima_ciudad
from Serv.api_divisas import convertir_salario, obtener_valor_moneda


# ---------------------------------------------------------------------------
# Utilidades de entrada y seguridad
# ---------------------------------------------------------------------------

def _descifrar_seguro(cifrado: ServicioCifrado, texto: str) -> str:
    """Descifra un token Fernet; si el dato semilla no estaba cifrado, lo devuelve tal cual."""
    try:
        return cifrado.descifrar(texto)
    except ValueError:
        return texto


def _parsear_fecha_cl(fecha_str: str) -> date:
    """Convierte una fecha DD-MM-YYYY desde SQLite a datetime.date."""
    return datetime.strptime(fecha_str, "%d-%m-%Y").date()


def _leer_entero(mensaje: str, permitir_vacio: bool = False) -> int | None:
    while True:
        valor = input(mensaje).strip()
        if not valor and permitir_vacio:
            return None
        try:
            numero = int(valor)
            if numero <= 0:
                print("[Aviso] Ingresa un número entero mayor a 0.")
                continue
            return numero
        except ValueError:
            print("[Aviso] Debes ingresar un número entero válido.")


def _leer_flotante(mensaje: str, minimo: float = 0.0, permitir_vacio: bool = False) -> float | None:
    while True:
        valor = input(mensaje).strip()
        if not valor and permitir_vacio:
            return None
        try:
            numero = float(valor)
            if numero < minimo:
                print(f"[Aviso] El valor debe ser mayor o igual a {minimo}.")
                continue
            return numero
        except ValueError:
            print("[Aviso] Debes ingresar un número válido.")


def _leer_fecha_cl(mensaje: str) -> str:
    """Solicita una fecha válida en formato chileno DD-MM-YYYY."""
    while True:
        valor = input(mensaje).strip()
        try:
            fecha_obj = datetime.strptime(valor, "%d-%m-%Y")
            return fecha_obj.strftime("%d-%m-%Y")
        except ValueError:
            print("[Aviso] Formato inválido. Usa DD-MM-YYYY (ejemplo: 06-12-2026).")


def _pausa() -> None:
    input("\nPresiona Enter para continuar...")


# ---------------------------------------------------------------------------
# Autenticación
# ---------------------------------------------------------------------------

def iniciar_sesion(cifrado: ServicioCifrado) -> Usuario | None:
    """Solicita credenciales, verifica el hash PBKDF2 y devuelve la instancia Usuario."""
    print("\n" + "=" * 50)
    print("       ECOTECH SOLUTIONS - INICIO DE SESIÓN")
    print("=" * 50)

    for intento in range(1, 4):
        username = input("Usuario (o 'salir'): ").strip()
        if username.lower() == "salir":
            return None
        password = getpass("Contraseña: ")

        datos_usr = crud_usuarios.obtener_usuario_por_username(username)
        if not datos_usr:
            print(f"[Error] Credenciales inválidas (intento {intento}/3).")
            continue

        datos_emp = crud_empleados.obtener_empleado_por_id(datos_usr["empleado_id"])
        if not datos_emp:
            print("[Error] El empleado vinculado a esta cuenta no existe.")
            continue

        rol = Rol(
            nombre=datos_usr["rol_nombre"],
            permisos=datos_usr["rol_permisos"],
            id=datos_usr["rol_id"],
        )

        fecha_contrato = _parsear_fecha_cl(datos_emp["fecha_inicio_contrato"])
        direccion = _descifrar_seguro(cifrado, datos_emp["direccion_cifrada"])
        telefono = _descifrar_seguro(cifrado, datos_emp["telefono_cifrado"])
        email = _descifrar_seguro(cifrado, datos_emp["email_cifrado"])

        if datos_emp["es_gerente"] == 1:
            empleado_obj: Empleado = Gerente(
                id=datos_emp["id"],
                nombre=datos_emp["nombre"],
                direccion=direccion,
                telefono=telefono,
                email=email,
                fechaInicioContrato=fecha_contrato,
                salario=datos_emp["salario"],
                bonoGerencial=datos_emp["bono_gerencial"],
            )
        else:
            empleado_obj = Empleado(
                id=datos_emp["id"],
                nombre=datos_emp["nombre"],
                direccion=direccion,
                telefono=telefono,
                email=email,
                fechaInicioContrato=fecha_contrato,
                salario=datos_emp["salario"],
            )

        usuario_obj = Usuario(
            username=datos_usr["username"],
            passwordHash=datos_usr["password_hash"],
            empleado=empleado_obj,
            rol=rol,
            id=datos_usr["id"],
        )

        if usuario_obj.autenticarContrasena(password):
            print(f"\nBienvenido/a, {empleado_obj.obtenerNombre()} ({rol.nombre}).")
            return usuario_obj

        print(f"[Error] Credenciales inválidas (intento {intento}/3).")

    print("\nDemasiados intentos fallidos. Cerrando sistema.")
    return None


# ---------------------------------------------------------------------------
# Módulo 1: Empleados y Gerentes
# ---------------------------------------------------------------------------

def menu_empleados(cifrado: ServicioCifrado) -> None:
    while True:
        print("\n--- GESTIÓN DE EMPLEADOS ---")
        print("1. Listar empleados")
        print("2. Crear empleado / gerente")
        print("3. Actualizar salario o departamento")
        print("4. Eliminar empleado")
        print("0. Volver")
        op = input("Opción: ").strip()

        if op == "1":
            empleados = crud_empleados.listar_empleados()
            if not empleados:
                print("No hay empleados registrados.")
            for e in empleados:
                tipo = "Gerente" if e["es_gerente"] == 1 else "Empleado"
                depto = e["departamento_nombre"] or "Sin departamento"
                email = _descifrar_seguro(cifrado, e["email_cifrado"])
                tel = _descifrar_seguro(cifrado, e["telefono_cifrado"])
                print(
                    f"[{e['id']}] {e['nombre']} ({tipo}) | Depto: {depto} "
                    f"| Contrato: {e['fecha_inicio_contrato']} "
                    f"| Salario: ${e['salario']:,.0f} | Bono: ${e['bono_gerencial']:,.0f} "
                    f"| Tel: {tel} | Email: {email}"
                )
            _pausa()

        elif op == "2":
            nombre = input("Nombre completo: ").strip()
            direccion = input("Dirección: ").strip()
            telefono = input("Teléfono: ").strip()
            email = input("Email: ").strip()
            fecha_str = _leer_fecha_cl("Fecha inicio contrato (DD-MM-YYYY): ")
            salario = _leer_flotante("Salario base (CLP): ", minimo=0.0)
            es_ger_txt = input("¿Es gerente? (s/n): ").strip().lower()
            es_gerente = 1 if es_ger_txt == "s" else 0
            bono = _leer_flotante("Bono gerencial (CLP): ", minimo=0.0) if es_gerente == 1 else 0.0

            deptos = crud_departamentos.listar_departamentos()
            if deptos:
                print("Departamentos disponibles:", ", ".join(f"[{d['id']}] {d['nombre']}" for d in deptos))
            depto_id = _leer_entero("ID departamento (Enter para dejar sin asignar): ", permitir_vacio=True)

            try:
                dir_cif = cifrado.cifrar(direccion)
                tel_cif = cifrado.cifrar(telefono)
                email_cif = cifrado.cifrar(email)
            except ValueError as err:
                print(f"[Aviso] {err}")
                continue

            nuevo_id = crud_empleados.crear_empleado(
                nombre=nombre,
                direccion_cifrada=dir_cif,
                telefono_cifrado=tel_cif,
                email_cifrado=email_cif,
                fecha_inicio_contrato=fecha_str,
                salario=salario or 0.0,
                es_gerente=es_gerente,
                bono_gerencial=bono or 0.0,
                departamento_id=depto_id,
            )
            if nuevo_id:
                print(f"Empleado creado con ID {nuevo_id}.")

        elif op == "3":
            emp_id = _leer_entero("ID del empleado a actualizar: ")
            nuevo_sal = _leer_flotante("Nuevo salario (Enter para omitir): ", minimo=0.0, permitir_vacio=True)
            nuevo_dep = _leer_entero("Nuevo ID departamento (Enter para omitir): ", permitir_vacio=True)

            cambios = {}
            if nuevo_sal is not None:
                cambios["salario"] = nuevo_sal
            if nuevo_dep is not None:
                cambios["departamento_id"] = nuevo_dep

            if cambios and crud_empleados.actualizar_empleado(emp_id, **cambios):
                print("Empleado actualizado correctamente.")
            else:
                print("[Aviso] No se aplicaron cambios.")

        elif op == "4":
            emp_id = _leer_entero("ID del empleado a eliminar: ")
            if crud_empleados.eliminar_empleado(emp_id):
                print("Empleado eliminado.")
            else:
                print("[Aviso] No se encontró o no se pudo eliminar el empleado.")

        elif op == "0":
            break


# ---------------------------------------------------------------------------
# Módulo 2: Departamentos
# ---------------------------------------------------------------------------

def menu_departamentos() -> None:
    while True:
        print("\n--- GESTIÓN DE DEPARTAMENTOS ---")
        print("1. Listar departamentos")
        print("2. Crear departamento")
        print("3. Asignar gerente a departamento")
        print("4. Asignar empleado a departamento")
        print("5. Eliminar departamento")
        print("0. Volver")
        op = input("Opción: ").strip()

        if op == "1":
            deptos = crud_departamentos.listar_departamentos()
            for d in deptos:
                gerente = d["gerente_nombre"] or "Sin gerente"
                print(f"[{d['id']}] {d['nombre']} | Gerente: {gerente} | Empleados: {d['total_empleados']}")
            _pausa()

        elif op == "2":
            nombre = input("Nombre del departamento: ").strip()
            gerente_id = _leer_entero("ID gerente (Enter para ninguno): ", permitir_vacio=True)
            nuevo_id = crud_departamentos.crear_departamento(nombre, gerente_id)
            if nuevo_id:
                print(f"Departamento creado con ID {nuevo_id}.")

        elif op == "3":
            dep_id = _leer_entero("ID del departamento: ")
            gerentes = crud_empleados.listar_empleados(solo_gerentes=True)
            if gerentes:
                print("Gerentes disponibles:", ", ".join(f"[{g['id']}] {g['nombre']}" for g in gerentes))
            ger_id = _leer_entero("ID del gerente (Enter para quitar gerente): ", permitir_vacio=True)
            if crud_departamentos.asignar_gerente_departamento(dep_id, ger_id):
                print("Gerente actualizado en el departamento.")

        elif op == "4":
            emp_id = _leer_entero("ID del empleado: ")
            dep_id = _leer_entero("ID del departamento (Enter para desasignar): ", permitir_vacio=True)
            if crud_departamentos.asignar_empleado_departamento(emp_id, dep_id):
                print("Departamento del empleado actualizado.")

        elif op == "5":
            dep_id = _leer_entero("ID del departamento a eliminar: ")
            if crud_departamentos.eliminar_departamento(dep_id):
                print("Departamento eliminado.")

        elif op == "0":
            break


# ---------------------------------------------------------------------------
# Módulo 3: Proyectos
# ---------------------------------------------------------------------------

def menu_proyectos(usuario: Usuario) -> None:
    es_gestion = usuario.rol.nombre in ("Administrador", "Gerente")
    while True:
        print("\n--- GESTIÓN DE PROYECTOS ---")
        print("1. Listar proyectos")
        print("2. Ver empleados asignados a un proyecto")
        if es_gestion:
            print("3. Crear proyecto")
            print("4. Asignar empleado a proyecto")
            print("5. Desasignar empleado de proyecto")
            print("6. Eliminar proyecto")
        print("0. Volver")
        op = input("Opción: ").strip()

        if op == "1":
            proyectos = crud_proyectos.listar_proyectos()
            if not proyectos:
                print("No hay proyectos registrados.")
            for p in proyectos:
                ciudad = p["ciudad_ubicacion"] or "Sin ubicación"
                print(
                    f"[{p['id']}] {p['nombre']} | Inicio: {p['fecha_inicio']} "
                    f"| Ciudad: {ciudad} | Equipo: {p['empleados_asignados']}"
                )
            _pausa()

        elif op == "2":
            proy_id = _leer_entero("ID del proyecto: ")
            equipo = crud_proyectos.listar_empleados_de_proyecto(proy_id)
            if not equipo:
                print("No hay empleados asignados a este proyecto.")
            for e in equipo:
                print(f"- [{e['id']}] {e['nombre']}")
            _pausa()

        elif op == "3" and es_gestion:
            nombre = input("Nombre del proyecto: ").strip()
            fecha_ini = _leer_fecha_cl("Fecha de inicio (DD-MM-YYYY): ")
            desc = input("Descripción (Enter para omitir): ").strip() or None
            ciudad = input("Ciudad de ubicación (Enter para omitir): ").strip() or None
            nuevo_id = crud_proyectos.crear_proyecto(nombre, fecha_ini, desc, ciudad)
            if nuevo_id:
                print(f"Proyecto creado con ID {nuevo_id}.")

        elif op == "4" and es_gestion:
            emp_id = _leer_entero("ID del empleado: ")
            proy_id = _leer_entero("ID del proyecto: ")
            if crud_proyectos.asignar_empleado_a_proyecto(emp_id, proy_id):
                print("Empleado asignado al proyecto.")

        elif op == "5" and es_gestion:
            emp_id = _leer_entero("ID del empleado: ")
            proy_id = _leer_entero("ID del proyecto: ")
            if crud_proyectos.desasignar_empleado_de_proyecto(emp_id, proy_id):
                print("Empleado desasignado del proyecto.")

        elif op == "6" and es_gestion:
            proy_id = _leer_entero("ID del proyecto a eliminar: ")
            if crud_proyectos.eliminar_proyecto(proy_id):
                print("Proyecto eliminado.")

        elif op == "0":
            break


# ---------------------------------------------------------------------------
# Módulo 4: Registros de Tiempo
# ---------------------------------------------------------------------------

def menu_registros(usuario: Usuario) -> None:
    puede_aprobar = usuario.rol.nombre in ("Administrador", "Gerente")
    while True:
        print("\n--- REGISTROS DE TIEMPO ---")
        print("1. Registrar horas trabajadas")
        print("2. Listar registros de tiempo")
        if puede_aprobar:
            print("3. Aprobar / dejar pendiente un registro")
            print("4. Eliminar registro")
        print("0. Volver")
        op = input("Opción: ").strip()

        if op == "1":
            emp_id = usuario.empleado.id
            if puede_aprobar:
                otro_id = _leer_entero(
                    f"ID empleado (Enter para usar el tuyo [{emp_id}]): ",
                    permitir_vacio=True,
                )
                if otro_id:
                    emp_id = otro_id

            proy_id = _leer_entero("ID del proyecto: ")
            fecha = _leer_fecha_cl("Fecha (DD-MM-YYYY): ")
            horas = _leer_flotante("Horas trabajadas (0.5 a 24): ", minimo=0.5)
            desc = input("Descripción de tareas: ").strip()
            reg_id = crud_registros.registrar_horas(emp_id, proy_id, fecha, horas or 0.5, desc)
            if reg_id:
                print(f"Registro guardado con ID {reg_id}.")

        elif op == "2":
            filtro_emp = None if puede_aprobar else usuario.empleado.id
            registros = crud_registros.listar_registros_tiempo(empleado_id=filtro_emp)
            if not registros:
                print("No hay registros de tiempo.")
            for r in registros:
                estado = "Aprobado" if r["aprobado"] == 1 else "Pendiente"
                print(
                    f"[{r['id']}] {r['fecha']} | {r['empleado_nombre']} | "
                    f"{r['proyecto_nombre']} | {r['horas']}h | {estado} | {r['descripcion']}"
                )
            _pausa()

        elif op == "3" and puede_aprobar:
            reg_id = _leer_entero("ID del registro: ")
            estado_txt = input("¿Aprobar? (1 = Aprobado, 0 = Pendiente): ").strip()
            if estado_txt in ("0", "1"):
                if crud_registros.aprobar_registro_tiempo(reg_id, int(estado_txt)):
                    print("Estado de aprobación actualizado.")
            else:
                print("[Aviso] Ingresa 1 o 0.")

        elif op == "4" and puede_aprobar:
            reg_id = _leer_entero("ID del registro a eliminar: ")
            if crud_registros.eliminar_registro_tiempo(reg_id):
                print("Registro eliminado.")

        elif op == "0":
            break


# ---------------------------------------------------------------------------
# Módulo 5: Consultas Externas (APIs Clima y Divisas)
# ---------------------------------------------------------------------------

def menu_consultas_externas() -> None:
    while True:
        print("\n--- CONSULTAS EXTERNAS (APIs) ---")
        print("1. Consultar clima por ciudad")
        print("2. Consultar clima según proyecto")
        print("3. Consultar valor de divisa (dolar / euro / libra)")
        print("4. Convertir salario de empleado a divisa extranjera")
        print("0. Volver")
        op = input("Opción: ").strip()

        if op == "1":
            ciudad = input("Nombre de la ciudad: ").strip()
            clima = obtener_clima_ciudad(ciudad)
            if clima:
                print(
                    f"Clima en {clima['ciudad']}: {clima['temperatura_c']}°C, "
                    f"humedad {clima['humedad_pct']}%, estado: {clima['estado']}"
                )
            _pausa()

        elif op == "2":
            proy_id = _leer_entero("ID del proyecto: ")
            proy = crud_proyectos.obtener_proyecto_por_id(proy_id)
            if not proy:
                print("[Aviso] Proyecto no encontrado.")
            elif not proy["ciudad_ubicacion"]:
                print("[Aviso] Ese proyecto no tiene ciudad de ubicación registrada.")
            else:
                clima = obtener_clima_ciudad(proy["ciudad_ubicacion"])
                if clima:
                    print(
                        f"Proyecto '{proy['nombre']}' ({clima['ciudad']}): "
                        f"{clima['temperatura_c']}°C, humedad {clima['humedad_pct']}%, {clima['estado']}"
                    )
            _pausa()

        elif op == "3":
            moneda = input("Moneda (dolar / euro / libra): ").strip()
            valor = obtener_valor_moneda(moneda)
            if valor is not None:
                print(f"1 {moneda.lower()} = ${valor:,.2f} CLP")
            _pausa()

        elif op == "4":
            emp_id = _leer_entero("ID del empleado: ")
            emp = crud_empleados.obtener_empleado_por_id(emp_id)
            if not emp:
                print("[Aviso] Empleado no encontrado.")
            else:
                salario_total = float(emp["salario"]) + float(emp["bono_gerencial"])
                moneda = input("Convertir a (dolar / euro / libra): ").strip()
                convertido = convertir_salario(salario_total, moneda)
                if convertido is not None:
                    print(
                        f"{emp['nombre']} | Salario total: ${salario_total:,.0f} CLP "
                        f"-> {convertido:,.2f} ({moneda.lower()})"
                    )
            _pausa()

        elif op == "0":
            break


# ---------------------------------------------------------------------------
# Módulo 6: Informes (Excel / PDF)
# ---------------------------------------------------------------------------

def _construir_objetos_dominio(cifrado: ServicioCifrado):
    """Instancia objetos del dominio desde SQLite para generar reportes consistentes."""
    deptos_map: dict[int, Departamento] = {}
    for d in crud_departamentos.listar_departamentos():
        deptos_map[d["id"]] = Departamento(id=d["id"], nombre=d["nombre"])

    emps_map: dict[int, Empleado] = {}
    for e in crud_empleados.listar_empleados():
        fecha_c = _parsear_fecha_cl(e["fecha_inicio_contrato"])
        dir_txt = _descifrar_seguro(cifrado, e["direccion_cifrada"])
        tel_txt = _descifrar_seguro(cifrado, e["telefono_cifrado"])
        mail_txt = _descifrar_seguro(cifrado, e["email_cifrado"])

        if e["es_gerente"] == 1:
            emp_obj: Empleado = Gerente(
                e["id"], e["nombre"], dir_txt, tel_txt, mail_txt,
                fecha_c, e["salario"], e["bono_gerencial"],
            )
        else:
            emp_obj = Empleado(
                e["id"], e["nombre"], dir_txt, tel_txt, mail_txt,
                fecha_c, e["salario"],
            )

        emps_map[e["id"]] = emp_obj
        dep_id = e["departamento_id"]
        if dep_id in deptos_map:
            deptos_map[dep_id].agregarEmpleado(emp_obj)

    for d in crud_departamentos.listar_departamentos():
        ger_id = d["gerente_id"]
        if ger_id in emps_map and isinstance(emps_map[ger_id], Gerente):
            deptos_map[d["id"]].asignarGerente(emps_map[ger_id])

    proys_map: dict[int, Proyecto] = {}
    for p in crud_proyectos.listar_proyectos():
        proy_obj = Proyecto(
            id=p["id"],
            nombre=p["nombre"],
            descripcion=p["descripcion"],
            fechaInicio=_parsear_fecha_cl(p["fecha_inicio"]),
            ciudadUbicacion=p["ciudad_ubicacion"],
        )
        proys_map[p["id"]] = proy_obj
        for eq in crud_proyectos.listar_empleados_de_proyecto(p["id"]):
            if eq["id"] in emps_map:
                proy_obj.asignarEmpleado(emps_map[eq["id"]])

    registros_objs: list[RegistroTiempo] = []
    for r in crud_registros.listar_registros_tiempo():
        registros_objs.append(
            RegistroTiempo(
                fecha=_parsear_fecha_cl(r["fecha"]),
                horas=r["horas"],
                descripcion=r["descripcion"],
                empleado=emps_map.get(r["empleado_id"]),
                proyecto=proys_map.get(r["proyecto_id"]),
                id=r["id"],
                aprobado=bool(r["aprobado"]),
            )
        )

    return list(emps_map.values()), list(deptos_map.values()), list(proys_map.values()), registros_objs


def menu_informes(cifrado: ServicioCifrado) -> None:
    carpeta_reportes = Path(__file__).resolve().parent / "reportes"
    carpeta_reportes.mkdir(exist_ok=True)

    while True:
        print("\n--- GENERACIÓN DE INFORMES ---")
        print("1. Exportar informe general a Excel (.xlsx)")
        print("2. Exportar informe general a PDF (.pdf)")
        print("0. Volver")
        op = input("Opción: ").strip()

        if op in ("1", "2"):
            fecha_hoy = date.today().strftime("%d-%m-%Y")
            titulo = input("Título del informe (Enter para título por defecto): ").strip()
            titulo = titulo or f"Informe General EcoTech Solutions ({fecha_hoy})"
            emps, deptos, proys, regs = _construir_objetos_dominio(cifrado)

            if op == "1":
                ruta = carpeta_reportes / f"informe_ecotech_{fecha_hoy}.xlsx"
                informe = InformeExcel(titulo, emps, deptos, proys, regs)
                informe.generar()
                informe.exportar(str(ruta))
                print(f"Informe Excel generado en: {ruta}")
            else:
                ruta = carpeta_reportes / f"informe_ecotech_{fecha_hoy}.pdf"
                informe = InformePDF(titulo, emps, deptos, proys, regs)
                informe.generar()
                informe.exportar(str(ruta))
                print(f"Informe PDF generado en: {ruta}")
            _pausa()

        elif op == "0":
            break


# ---------------------------------------------------------------------------
# Módulo 7: Usuarios y Roles (solo Administrador)
# ---------------------------------------------------------------------------

def menu_usuarios() -> None:
    while True:
        print("\n--- GESTIÓN DE USUARIOS Y ROLES ---")
        print("1. Listar usuarios")
        print("2. Crear usuario")
        print("3. Cambiar contraseña de usuario")
        print("4. Listar roles")
        print("0. Volver")
        op = input("Opción: ").strip()

        if op == "1":
            for u in crud_usuarios.listar_usuarios():
                print(
                    f"[{u['id']}] {u['username']} | Empleado: {u['empleado_nombre']} "
                    f"(ID {u['empleado_id']}) | Rol: {u['rol_nombre']}"
                )
            _pausa()

        elif op == "2":
            username = input("Nuevo username (3-30 caracteres): ").strip()
            password = getpass("Contraseña (mínimo 4 caracteres): ")
            emp_id = _leer_entero("ID del empleado asociado: ")
            roles = crud_usuarios.listar_roles()
            print("Roles:", ", ".join(f"[{r['id']}] {r['nombre']}" for r in roles))
            rol_id = _leer_entero("ID del rol: ")
            try:
                pwd_hash = ServicioCifrado.hashear_password(password)
            except ValueError as err:
                print(f"[Aviso] {err}")
                continue
            nuevo_id = crud_usuarios.crear_usuario(username, pwd_hash, emp_id, rol_id)
            if nuevo_id:
                print(f"Usuario creado con ID {nuevo_id}.")

        elif op == "3":
            usr_id = _leer_entero("ID del usuario: ")
            nueva_pwd = getpass("Nueva contraseña (mínimo 4 caracteres): ")
            try:
                nuevo_hash = ServicioCifrado.hashear_password(nueva_pwd)
            except ValueError as err:
                print(f"[Aviso] {err}")
                continue
            if crud_usuarios.actualizar_password_usuario(usr_id, nuevo_hash):
                print("Contraseña actualizada correctamente.")

        elif op == "4":
            for r in crud_usuarios.listar_roles():
                print(f"[{r['id']}] {r['nombre']} -> {r['permisos']}")
            _pausa()

        elif op == "0":
            break


# ---------------------------------------------------------------------------
# Punto de entrada principal
# ---------------------------------------------------------------------------

def main() -> None:
    if not inicializar_bd():
        print("[Error] No se pudo inicializar la base de datos. Revisa los permisos de carpeta.")
        return

    try:
        cifrado = ServicioCifrado()
    except ValueError as err:
        print(f"[Error de configuración] {err}")
        print("Verifica que el archivo .env exista en la raíz con CLAVE_CIFRADO válida.")
        return

    while True:
        usuario = iniciar_sesion(cifrado)
        if usuario is None:
            print("Hasta luego.")
            break

        while True:
            print("\n" + "=" * 50)
            print(f" MENÚ PRINCIPAL | Usuario: {usuario.username} ({usuario.rol.nombre})")
            print("=" * 50)

            opciones = {}
            idx = 1

            modulos = [
                ("empleados", "Gestión de Empleados y Gerentes", lambda: menu_empleados(cifrado)),
                ("departamentos", "Gestión de Departamentos", menu_departamentos),
                ("proyectos", "Gestión de Proyectos", lambda: menu_proyectos(usuario)),
                ("horas", "Registros de Tiempo", lambda: menu_registros(usuario)),
                ("consultas_externas", "Consultas Externas (Clima y Divisas)", menu_consultas_externas),
                ("informes", "Generación de Informes (Excel / PDF)", lambda: menu_informes(cifrado)),
                ("usuarios", "Gestión de Usuarios y Roles", menu_usuarios),
            ]

            for permiso, etiqueta, accion in modulos:
                if usuario.tienePermiso(permiso):
                    print(f"{idx}. {etiqueta}")
                    opciones[str(idx)] = accion
                    idx += 1

            print("0. Cerrar sesión")
            eleccion = input("Selecciona una opción: ").strip()

            if eleccion == "0":
                print("Sesión cerrada.")
                break
            elif eleccion in opciones:
                opciones[eleccion]()
            else:
                print("[Aviso] Opción no válida.")


if __name__ == "__main__":
    main()