import os
import requests
from dotenv import load_dotenv

load_dotenv()

TIMEOUT_SEGUNDOS = 5
URL_CLIMA="https://api.openweathermap.org/data/2.5/weather"

def obtener_clima_ciudad(ciudad: str) -> dict | None:
    """Consulta temperatura, humedad y estado del clima para una ciudad."""

    if not isinstance(ciudad, str) or not ciudad.strip():
        print("[Aviso] Debes ingresar un nombre de ciudad válido.")
        return None

    ciudad_limpia = ciudad.strip()

    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        print("[Error] Servicio de clima no configurado. Falta la clave de acceso.")
        return None

    parametros = {
        "q": ciudad_limpia,
        "appid": api_key,
        "units": "metric",
        "lang": "es"
    }

    try:
        respuesta = requests.get(URL_CLIMA, params=parametros, timeout=TIMEOUT_SEGUNDOS)

        if respuesta.status_code == 404:
            print(f"[Aviso] No se encontró la ciudad '{ciudad_limpia}'.")
            return None
        elif respuesta.status_code == 401:
            print("[Error] No autorizado para consultar con el servicio de clima.")
            return None
        elif respuesta.status_code != 200:
            print("[Error] El servicio de clima no está disponible en este momento.")
            return None

        datos = respuesta.json()

        return{
            "ciudad": datos.get("name", ciudad_limpia),
            "temperatura_c": datos["main"]["temp"],
            "humedad_pct": datos["main"]["humidity"],
            "estado": datos["weather"][0]["description"].capitalize()
        }
    except requests.exceptions.Timeout:
        print("[Error] Tiempo de espera agotado al consultar el servicio de clima.")
        return None
    except requests.exceptions.RequestException:
        print("[Error] Sin conexional servicio externo de clima.")
        return None
    except (ValueError, KeyError, IndexError, TypeError):
        print("[Error] No fue posible interpretar los datos de clima recibidos.")
        return None

    if __name__ == "__main__":
        resultado = obtener_clima_ciudad("Santiago")
        if resultado:
            print(resultado)