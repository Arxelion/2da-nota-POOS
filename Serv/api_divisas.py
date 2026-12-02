import requests

MONEDAS_VALIDAS = {
    "dolar": "USD",
    "euro": "EUR",
    "libra": "GBP"
}

TIMEOUT_SEGUNDOS = 5
URL_DIVISAS = "https://open.er-api.com/v6/latest/CLP"

def obtener_valor_moneda(moneda: str) -> float | None:
    """Consulta cuántos pesos chilenos (CLP) equivale 1 unidad de la moneda indicada."""
    if not isinstance(moneda, str):
        print("[Aviso] El tipo de moneda ingresado no es valido.")
        return None

    moneda_limpia = moneda.strip().lower()
    if moneda_limpia not in MONEDAS_VALIDAS:
        print(f"[Aviso] Moneda no soportada. Usa: {', '.join(MONEDAS_VALIDAS.keys())}")
        return None

    codigo_iso = MONEDAS_VALIDAS[moneda_limpia]

    try:
        respuesta= requests.get(URL_DIVISAS, timeout=TIMEOUT_SEGUNDOS)

        if respuesta.status_code != 200:
            print("[Error] No fue posible consultar el servicio de divisas en este momento.")
            return None

        datos = respuesta.json()
        tasas = datos.get("rates", {})

        if codigo_iso not in tasas or tasas[codigo_iso] <= 0:
            print("[Error] La respuesta del servicio no contiene el valor esperado.")
            return None

        valor_en_clp = 1 / float(tasas[codigo_iso])
        return round(valor_en_clp, 2)
    
    except requests.exceptions.Timeout:
        print("[Error] Tiempo de espera agotado al consultar el servicio de divisas.")
        return None
    except requests.exceptions.RequestException:
        print("[Error] Sin conexión al servicio externo de divisas,")
        return None
    except (ValueError, KeyError, TypeError, ZeroDivisionError):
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

    return round(salario_clp/valor_moneda, 2)

if __name__ == "__main__":
    valor_dolar = obtener_valor_moneda("dolar")
    if valor_dolar is not None:
        print (f"Valor actual del dólar: ${valor_dolar} CLP")

    sueldo_usd = convertir_salario(1000000, "dolar")
    if sueldo_usd is not None:
        print(f"$1.000.000 CLP equivalen a USD {sueldo_usd}")