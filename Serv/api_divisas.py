import requests

MONEDAS_VALIDAS =("dolar", "euro", "uf")
TIMEOUT_SEGUNDOS = 5

def obtener_valor_moneda(moneda: str) -> float | None:
    """Consulta el valor actual de una moneda en mindicador.cl."""

    #validacion de entrada, que no sea texto
    if not isinstance(moneda, str):
        print("[AVISO] El tipo de moneda ingresado no es válido.")
        return None
    #limpiar espacios y pasa a minuscula (DOLAR -> dolar)
    moneda_limpia = moneda.strip().lower()

    #verificacion tipo de moneda
    if moneda_limpia not in MONEDAS_VALIDAS:
        print(f"[AVISO] Moneda no soportada. Usa: {', '.join(MONEDAS_VALIDAS)}")
        return None

    url = f"https://mindicador.cl/api/{moneda_limpia}"

    #peticion HTTP protegida ante fallos de red o demoras

    try:
        respuesta = requests.get(url, timeout=TIMEOUT_SEGUNDOS)

        # 3. Validación del código de estado HTTP (200 = todo salió bien)
        if respuesta.status_code != 200:
            print("[Error] No fue posible consultar el servicio de divisas en este momento.")
            return None

        # Convertimos el texto JSON que respondió la API a un diccionario de Python
        datos = respuesta.json()

        # En mindicador.cl, el valor más reciente está en la posición [0] de "serie"
        serie = datos.get("serie", [])
        if not serie or "valor" not in serie[0]:
            print("[Error] La respuesta del servicio no contiene el valor esperado.")
            return None

        return float(serie[0]["valor"])

    except requests.exceptions.RequestException:
        # Captura sin internet, DNS caído o timeout, sin mostrar rutas ni detalles internos
        print("[Error] Sin conexión al servicio externo de divisas.")
        return None
    except (ValueError, KeyError, TypeError):
        print("[Error] Hubo un problema al interpretar los datos recibidos.")
        return None

def convertir_salario(salario_clp: float, moneda: str) -> float | None:
    """Convierte un salario en pesos chilenos (CLP) a la moneda indicada."""
    if not isinstance(salario_clp, (int, float)) or salario_clp <= 0:
        print("[Aviso] El salario debe ser un número mayor a 0.")
        return None

    valor_moneda = obtener_valor_moneda(moneda)
    if valor_moneda is None or valor_moneda <= 0:
        return None

    return round (salario_clp / valor_moneda, 2)

if __name__ == "__main__":
    valor_dolar = obtener_valor_moneda("dolar")
    if valor_dolar is not None:
        print(f"Valor actual del dólar: ${valor_dolar}")