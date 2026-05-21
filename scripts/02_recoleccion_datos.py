"""
============================================================
SIAQ: Sistema Inteligente de Análisis Predictivo de la
      Calidad del Aire en Quito
============================================================
Script  : 02_recoleccion_datos.py
Propósito: Recolección y carga de datos de calidad del aire
           y variables meteorológicas. Detecta automáticamente
           si existen datos reales en data/raw/ o usa los
           datasets de ejemplo en data/sample/.
           NUNCA modifica los archivos en data/raw/.
Autor   : SIAQ Project — data-engineer
Fecha   : 2026-05-05
============================================================
FLUJO:
  1. Buscar datos reales en data/raw/
  2. Si no existen → verificar data/sample/
  3. Si tampoco existen → generar dataset simulado automáticamente
  4. Retornar DataFrames para el siguiente script (03_limpieza)
============================================================
EJECUCIÓN:
    python scripts/02_recoleccion_datos.py
    python scripts/02_recoleccion_datos.py --solo-ejemplo
    python scripts/02_recoleccion_datos.py --generar-muestra
============================================================
"""

import sys
import argparse
import os
import re
import warnings
from pathlib import Path
from datetime import date, timedelta

import numpy as np
import pandas as pd
import requests

# ── Importar configuración central del proyecto
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.configuracion import (
    CONFIG, logger, crear_directorios,
    COLUMNAS_AIRE, COLUMNAS_CLIMA, clasificar_calidad_aire,
)

warnings.filterwarnings("ignore")

# Evita errores de impresion en consolas Windows configuradas con cp1252.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 1: GENERADOR DE DATOS DE EJEMPLO (DATOS SIMULADOS)
#   Usa numpy con semilla fija para reproducibilidad.
#   NOTA: Estos datos son SIMULADOS para demostración del sistema.
#   Reemplazar con datos reales de REMMAQ y NASA POWER.
# ═══════════════════════════════════════════════════════════════

# Estaciones de monitoreo REMMAQ representativas de Quito
ESTACIONES_QUITO = [
    {"nombre": "Cotocollao",  "ciudad": "Quito", "zona": "Norte",    "lat": -0.1064, "lon": -78.5058, "factor": 1.35},
    {"nombre": "Belisario",   "ciudad": "Quito", "zona": "Centro",   "lat": -0.1834, "lon": -78.4923, "factor": 1.00},
    {"nombre": "El Camal",    "ciudad": "Quito", "zona": "Sur",      "lat": -0.2705, "lon": -78.5146, "factor": 1.85},
    {"nombre": "Tumbaco",     "ciudad": "Quito", "zona": "Valle",    "lat": -0.2079, "lon": -78.3997, "factor": 0.65},
    {"nombre": "Guamani",     "ciudad": "Quito", "zona": "Sur",      "lat": -0.3442, "lon": -78.5521, "factor": 1.55},
    {"nombre": "Carapungo",   "ciudad": "Quito", "zona": "Norte",    "lat": -0.0798, "lon": -78.4506, "factor": 1.20},
    {"nombre": "Los Chillos", "ciudad": "Quito", "zona": "Valle",    "lat": -0.2939, "lon": -78.4361, "factor": 0.70},
]

API_TIMEOUT = 20
QUITO_LAT = -0.1807
QUITO_LON = -78.4678

OPENAQ_PARAM_MAP = {
    "pm25": "pm25",
    "pm2.5": "pm25",
    "pm10": "pm10",
    "co": "co",
    "no2": "no2",
    "o3": "o3",
    "so2": "so2",
}


def _env_bool(nombre: str, default: bool = False) -> bool:
    """Interpreta variables de entorno booleanas sin exponer credenciales."""
    valor = os.getenv(nombre)
    if valor is None:
        return default
    return valor.strip().lower() in {"1", "true", "yes", "si", "sí", "on"}


def _api_activada(usar_api: bool | None = None) -> bool:
    """Define si se debe intentar consulta por API antes del fallback local."""
    if usar_api is not None:
        return usar_api
    modo = os.getenv("SIAQ_DATA_SOURCE", "").strip().lower()
    return modo in {"api", "apis", "live", "online"} or _env_bool("SIAQ_USE_API")


def _rango_fechas_api(dias: int = 7) -> tuple[str, str]:
    """Obtiene un rango corto para APIs en formato YYYY-MM-DD."""
    fecha_fin = os.getenv("SIAQ_API_FECHA_FIN")
    fecha_inicio = os.getenv("SIAQ_API_FECHA_INICIO")
    if fecha_fin:
        fin = pd.to_datetime(fecha_fin).date()
    else:
        fin = date.today() - timedelta(days=1)
    if fecha_inicio:
        inicio = pd.to_datetime(fecha_inicio).date()
    else:
        inicio = fin - timedelta(days=dias - 1)
    return inicio.isoformat(), fin.isoformat()


def _request_json(url: str, *, params: dict | None = None, headers: dict | None = None) -> dict:
    """Ejecuta una peticion GET y retorna JSON validado."""
    try:
        respuesta = requests.get(url, params=params, headers=headers, timeout=API_TIMEOUT)
        respuesta.raise_for_status()
        return respuesta.json()
    except requests.RequestException as exc:
        raise RuntimeError(_sanitizar_error(exc)) from exc


def _sanitizar_error(error: Exception) -> str:
    """Oculta tokens o llaves API antes de escribir mensajes en consola/UI."""
    texto = str(error)
    texto = re.sub(
        r"([?&](?:token|api_key|apikey|key)=)[^&\s]+",
        r"\1***",
        texto,
        flags=re.IGNORECASE,
    )
    for secreto in (os.getenv("WAQI_TOKEN"), os.getenv("OPENAQ_API_KEY")):
        if secreto:
            texto = texto.replace(secreto, "***")
    return texto


def _generar_pm25_base_diario(fechas: list, rng: np.random.Generator) -> np.ndarray:
    """
    Genera valores base diarios de PM2.5 para la estación de referencia (Belisario).
    Modela el patrón estacional de Quito:
      - Temporada seca (Jun-Sep): PM2.5 mayor por menor precipitación
      - Temporada lluviosa (Oct-May): PM2.5 menor por lavado atmosférico
    """
    n = len(fechas)
    valores = np.zeros(n)

    for i, fecha in enumerate(fechas):
        mes = fecha.month
        # Patrón estacional base para Quito (µg/m³)
        base_mensual = {
            1: 21.5, 2: 23.8, 3: 18.5, 4: 13.2, 5: 11.0,
            6: 15.5, 7: 20.8, 8: 23.2, 9: 20.5, 10: 15.8,
            11: 12.5, 12: 19.0,
        }
        base = base_mensual[mes]
        # Variabilidad aleatoria ±20% del valor base
        ruido = rng.normal(0, base * 0.18)
        valores[i] = max(1.5, base + ruido)

    return valores


def generar_datos_ejemplo(
    fecha_inicio: str = "2021-01-04",
    fecha_fin: str = "2023-06-26",
    frecuencia: str = "W-MON",   # Semanal los lunes
    semilla: int = 42,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Genera datasets simulados de calidad del aire y clima para Quito.

    NOTA: Estos datos son SIMULADOS para demostración del sistema SIAQ.
    No representan mediciones reales. Reemplazar con datos de REMMAQ
    y NASA POWER para el proyecto académico formal.

    Args:
        fecha_inicio: Fecha de inicio de los datos (YYYY-MM-DD).
        fecha_fin: Fecha de fin de los datos (YYYY-MM-DD).
        frecuencia: Frecuencia de datos ('D'=diaria, 'W-MON'=semanal lunes).
        semilla: Semilla de numpy para reproducibilidad.

    Returns:
        Tuple (df_aire, df_clima) con DataFrames crudos de ejemplo.
    """
    rng = np.random.default_rng(semilla)

    # Generar rango de fechas
    fechas = pd.date_range(start=fecha_inicio, end=fecha_fin, freq=frecuencia)
    fechas_list = [f.date() for f in fechas]
    n_fechas = len(fechas_list)

    logger.info(
        f"Generando datos simulados: {n_fechas} fechas × "
        f"{len(ESTACIONES_QUITO)} estaciones | "
        f"Período: {fecha_inicio} → {fecha_fin}"
    )

    # ── Generar datos de calidad del aire
    filas_aire = []

    # PM2.5 base para la estación de referencia (Belisario)
    pm25_base = _generar_pm25_base_diario(fechas_list, rng)

    for estacion in ESTACIONES_QUITO:
        factor = estacion["factor"]
        for i, fecha in enumerate(fechas_list):
            pm25 = round(max(0.5, pm25_base[i] * factor * rng.normal(1.0, 0.08)), 2)
            pm10 = round(max(pm25, pm25 * rng.uniform(1.65, 1.90)), 2)
            co   = round(max(0.1, pm25 * rng.uniform(0.038, 0.048)), 2)
            no2  = round(max(5.0, pm25 * rng.uniform(1.40, 1.70)), 2)
            # O3 es inversamente correlacionado con NOx y temperatura
            o3   = round(max(10.0, rng.uniform(35, 75) - pm25 * rng.uniform(0.6, 1.0)), 2)
            so2  = round(max(0.5, pm25 * rng.uniform(0.18, 0.26)), 2)

            filas_aire.append({
                "fecha":    fecha.isoformat(),
                "estacion": estacion["nombre"],
                "ciudad":   estacion["ciudad"],
                "pm25":     pm25,
                "pm10":     pm10,
                "co":       co,
                "no2":      no2,
                "o3":       o3,
                "so2":      so2,
            })

    df_aire = pd.DataFrame(filas_aire)

    # ── Generar datos meteorológicos (uno por fecha para Quito)
    filas_clima = []

    for i, fecha in enumerate(fechas_list):
        mes = fecha.month
        # Temperatura: Quito ~2800 msnm, rango 10-22°C, sin estaciones marcadas
        base_temp = {
            1: 13.8, 2: 14.1, 3: 14.3, 4: 14.5, 5: 14.2,
            6: 13.6, 7: 13.2, 8: 13.5, 9: 13.9, 10: 14.3,
            11: 14.2, 12: 13.7,
        }
        temp_media = round(base_temp[mes] + rng.normal(0, 0.8), 1)
        temp_max   = round(temp_media + rng.uniform(4.5, 6.5), 1)
        temp_min   = round(temp_media - rng.uniform(4.0, 5.5), 1)

        # Humedad: mayor en temporada lluviosa (Oct-May)
        base_hum = {
            1: 72, 2: 70, 3: 78, 4: 83, 5: 85,
            6: 81, 7: 76, 8: 73, 9: 76, 10: 81,
            11: 84, 12: 78,
        }
        humedad = round(min(100, max(30, base_hum[mes] + rng.normal(0, 4))), 1)

        # Velocidad del viento: mayor en temporada seca
        base_viento = {
            1: 3.2, 2: 3.5, 3: 2.8, 4: 2.5, 5: 2.3,
            6: 2.8, 7: 3.9, 8: 4.2, 9: 3.6, 10: 2.9,
            11: 2.6, 12: 3.1,
        }
        viento = round(max(0.3, base_viento[mes] + rng.normal(0, 0.6)), 1)

        # Precipitación: mayor en temporada lluviosa
        base_precip = {
            1: 1.2, 2: 0.8, 3: 4.5, 4: 7.2, 5: 8.5,
            6: 5.6, 7: 2.1, 8: 1.4, 9: 3.2, 10: 6.1,
            11: 7.8, 12: 4.2,
        }
        # Precipitación: distribución gamma (asimétrica positiva)
        precip = round(
            max(0.0, rng.gamma(shape=1.2, scale=base_precip[mes] / 1.2)),
        1)

        # Radiación solar: mayor en temporada seca
        base_rad = {
            1: 280, 2: 295, 3: 255, 4: 230, 5: 215,
            6: 235, 7: 265, 8: 278, 9: 268, 10: 242,
            11: 225, 12: 258,
        }
        rad = round(max(80, base_rad[mes] + rng.normal(0, 25)), 1)

        filas_clima.append({
            "fecha":             fecha.isoformat(),
            "ciudad":            "Quito",
            "temperatura":       temp_media,
            "temperatura_max":   temp_max,
            "temperatura_min":   temp_min,
            "humedad":           humedad,
            "velocidad_viento":  viento,
            "precipitacion":     precip,
            "radiacion_solar":   rad,
        })

    df_clima = pd.DataFrame(filas_clima)

    logger.info(
        f"Datos simulados generados: "
        f"Aire={len(df_aire)} filas | Clima={len(df_clima)} filas"
    )
    return df_aire, df_clima


def guardar_datos_ejemplo() -> tuple[Path, Path]:
    """
    Genera y guarda los datasets de ejemplo en data/sample/.
    Se llama automáticamente si los archivos no existen.

    Returns:
        Tuple con las rutas de los archivos guardados.
    """
    crear_directorios()

    ruta_aire  = CONFIG["data_sample"] / CONFIG["archivo_sample_aire"]
    ruta_clima = CONFIG["data_sample"] / CONFIG["archivo_sample_clima"]

    df_aire, df_clima = generar_datos_ejemplo()

    df_aire.to_csv(ruta_aire,  index=False, encoding="utf-8")
    df_clima.to_csv(ruta_clima, index=False, encoding="utf-8")

    logger.info(f"Dataset de ejemplo guardado: {ruta_aire}")
    logger.info(f"Dataset de clima guardado  : {ruta_clima}")
    return ruta_aire, ruta_clima


def recolectar_clima_nasa_power(
    fecha_inicio: str | None = None,
    fecha_fin: str | None = None,
) -> pd.DataFrame:
    """
    Consulta NASA POWER para obtener variables meteorologicas de Quito.

    NASA POWER no requiere token para este uso puntual. Se usa un rango corto
    para evitar cargas grandes y respetar el servicio publico.
    """
    if not fecha_inicio or not fecha_fin:
        fecha_inicio, fecha_fin = _rango_fechas_api()

    params = {
        "parameters": "T2M,T2M_MAX,T2M_MIN,RH2M,WS10M,PRECTOTCORR,ALLSKY_SFC_SW_DWN",
        "community": os.getenv("NASA_POWER_COMMUNITY", "RE"),
        "longitude": float(os.getenv("SIAQ_QUITO_LON", QUITO_LON)),
        "latitude": float(os.getenv("SIAQ_QUITO_LAT", QUITO_LAT)),
        "start": fecha_inicio.replace("-", ""),
        "end": fecha_fin.replace("-", ""),
        "format": "JSON",
        "time-standard": "UTC",
    }
    payload = _request_json(
        "https://power.larc.nasa.gov/api/temporal/daily/point",
        params=params,
    )
    parametros = payload.get("properties", {}).get("parameter", {})
    fechas = sorted({f for serie in parametros.values() for f in serie.keys()})

    filas = []
    for fecha_api in fechas:
        filas.append({
            "fecha": pd.to_datetime(fecha_api, format="%Y%m%d").date().isoformat(),
            "ciudad": "Quito",
            "temperatura": parametros.get("T2M", {}).get(fecha_api),
            "temperatura_max": parametros.get("T2M_MAX", {}).get(fecha_api),
            "temperatura_min": parametros.get("T2M_MIN", {}).get(fecha_api),
            "humedad": parametros.get("RH2M", {}).get(fecha_api),
            "velocidad_viento": parametros.get("WS10M", {}).get(fecha_api),
            "precipitacion": parametros.get("PRECTOTCORR", {}).get(fecha_api),
            "radiacion_solar": parametros.get("ALLSKY_SFC_SW_DWN", {}).get(fecha_api),
        })

    df = pd.DataFrame(filas, columns=COLUMNAS_CLIMA)
    df.attrs["fuente_api"] = "NASA POWER"
    logger.info(f"API NASA POWER: {len(df)} filas meteorologicas obtenidas.")
    return df


def _openaq_headers() -> dict | None:
    """Construye headers de OpenAQ si existe API key gratuita configurada."""
    api_key = os.getenv("OPENAQ_API_KEY", "").strip()
    if not api_key:
        logger.info("OpenAQ omitido: falta OPENAQ_API_KEY en el entorno.")
        return None
    return {"X-API-Key": api_key}


def _descubrir_openaq_locations(headers: dict) -> list[dict]:
    """Busca estaciones cercanas a Quito en OpenAQ v3."""
    ids_configurados = [
        item.strip()
        for item in os.getenv("OPENAQ_LOCATION_IDS", "").split(",")
        if item.strip()
    ]
    if ids_configurados:
        return [
            {
                "id": int(item),
                "name": f"OpenAQ {item}",
                "sensors": _obtener_sensores_openaq(int(item), headers),
            }
            for item in ids_configurados
        ]

    params = {
        "coordinates": f"{os.getenv('SIAQ_QUITO_LAT', QUITO_LAT)},{os.getenv('SIAQ_QUITO_LON', QUITO_LON)}",
        "radius": int(os.getenv("OPENAQ_RADIUS_METERS", "25000")),
        "iso": os.getenv("OPENAQ_COUNTRY_ISO", "EC"),
        "limit": int(os.getenv("OPENAQ_LOCATION_LIMIT", "5")),
    }
    payload = _request_json("https://api.openaq.org/v3/locations", params=params, headers=headers)
    return payload.get("results", [])


def _obtener_sensores_openaq(location_id: int, headers: dict) -> list[dict]:
    """Obtiene sensores de una estacion OpenAQ para mapear contaminantes."""
    try:
        payload = _request_json(
            f"https://api.openaq.org/v3/locations/{location_id}/sensors",
            params={"limit": 100},
            headers=headers,
        )
        return payload.get("results", [])
    except Exception as exc:
        logger.warning(f"OpenAQ no pudo obtener sensores de location {location_id}: {_sanitizar_error(exc)}")
        return []


def recolectar_aire_openaq() -> pd.DataFrame | None:
    """
    Consulta OpenAQ v3 para datos recientes de calidad del aire en Quito.

    Requiere OPENAQ_API_KEY. Si la cobertura local no entrega PM2.5, se deja
    que el flujo use el siguiente origen disponible.
    """
    headers = _openaq_headers()
    if headers is None:
        return None

    try:
        locations = _descubrir_openaq_locations(headers)
    except Exception as exc:
        logger.warning(f"OpenAQ no pudo listar estaciones cercanas: {_sanitizar_error(exc)}")
        return None

    filas = []
    for location in locations:
        location_id = location.get("id")
        if location_id is None:
            continue
        sensores_raw = location.get("sensors") or _obtener_sensores_openaq(int(location_id), headers)
        sensores = {
            sensor.get("id"): sensor.get("parameter", {}).get("name", "").lower()
            for sensor in sensores_raw
        }
        try:
            payload = _request_json(
                f"https://api.openaq.org/v3/locations/{location_id}/latest",
                params={"limit": 100},
                headers=headers,
            )
        except Exception as exc:
            logger.warning(f"OpenAQ omitio location {location_id}: {_sanitizar_error(exc)}")
            continue

        fila = {
            "fecha": date.today().isoformat(),
            "estacion": location.get("name") or f"OpenAQ {location_id}",
            "ciudad": "Quito",
        }
        for medicion in payload.get("results", []):
            sensor_id = medicion.get("sensorsId")
            nombre_parametro = sensores.get(sensor_id, "")
            parametro = OPENAQ_PARAM_MAP.get(nombre_parametro)
            if not parametro:
                continue
            fecha_local = medicion.get("datetime", {}).get("local")
            if fecha_local:
                fila["fecha"] = pd.to_datetime(fecha_local).date().isoformat()
            fila[parametro] = medicion.get("value")

        if "pm25" in fila:
            for col in COLUMNAS_AIRE:
                fila.setdefault(col, np.nan)
            filas.append(fila)

    if not filas:
        logger.warning("OpenAQ no devolvio mediciones con PM2.5 para Quito.")
        return None

    df = pd.DataFrame(filas, columns=COLUMNAS_AIRE)
    df.attrs["fuente_api"] = "OpenAQ"
    logger.info(f"API OpenAQ: {len(df)} filas de aire obtenidas.")
    return df


def recolectar_aire_waqi() -> pd.DataFrame | None:
    """
    Consulta WAQI/AQICN como fuente alternativa de calidad del aire.

    Requiere WAQI_TOKEN. El resultado puede depender de la estacion disponible
    para Quito y de las variables que publique el proveedor.
    """
    token = os.getenv("WAQI_TOKEN", "").strip()
    if not token:
        logger.info("WAQI omitido: falta WAQI_TOKEN en el entorno.")
        return None

    feed = os.getenv("WAQI_FEED", "quito")
    try:
        payload = _request_json(f"https://api.waqi.info/feed/{feed}/", params={"token": token})
    except Exception as exc:
        logger.warning(f"WAQI no respondio correctamente: {_sanitizar_error(exc)}")
        return None

    if payload.get("status") != "ok":
        logger.warning(f"WAQI devolvio estado no valido: {payload.get('data')}")
        return None

    data = payload.get("data", {})
    iaqi = data.get("iaqi", {})
    fila = {
        "fecha": data.get("time", {}).get("s", date.today().isoformat())[:10],
        "estacion": data.get("city", {}).get("name", "WAQI Quito"),
        "ciudad": "Quito",
        "pm25": iaqi.get("pm25", {}).get("v"),
        "pm10": iaqi.get("pm10", {}).get("v"),
        "co": iaqi.get("co", {}).get("v"),
        "no2": iaqi.get("no2", {}).get("v"),
        "o3": iaqi.get("o3", {}).get("v"),
        "so2": iaqi.get("so2", {}).get("v"),
    }
    if pd.isna(fila["pm25"]):
        logger.warning("WAQI no devolvio PM2.5; se omite como fuente primaria.")
        return None

    df = pd.DataFrame([fila], columns=COLUMNAS_AIRE)
    df.attrs["fuente_api"] = "WAQI"
    logger.info("API WAQI: 1 fila de aire obtenida.")
    return df


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 2: LECTURA DE ARCHIVOS REALES (data/raw/)
# ═══════════════════════════════════════════════════════════════

def _detectar_encoding(ruta: Path) -> str:
    """
    Detecta el encoding de un archivo CSV probando los más comunes.
    Retorna el primer encoding que funcione.
    """
    for enc in ["utf-8", "utf-8-sig", "latin-1", "iso-8859-1", "cp1252"]:
        try:
            with open(ruta, "r", encoding=enc) as f:
                f.read(1024)
            return enc
        except UnicodeDecodeError:
            continue
    return "utf-8"  # Fallback


def _leer_csv_o_excel(ruta: Path) -> pd.DataFrame | None:
    """
    Lee un archivo CSV o Excel de forma robusta, probando encodings.

    Args:
        ruta: Ruta al archivo de datos.

    Returns:
        DataFrame con los datos, o None si la lectura falla.
    """
    if not ruta.exists():
        return None

    sufijo = ruta.suffix.lower()

    try:
        if sufijo in [".xlsx", ".xls"]:
            df = pd.read_excel(ruta, sheet_name=0)
            logger.info(f"Excel leído: {ruta.name} | {len(df)} filas")
        else:
            # CSV: detectar encoding automáticamente
            enc = _detectar_encoding(ruta)
            # Intentar detectar separador (coma o punto y coma)
            with open(ruta, "r", encoding=enc) as f:
                primera_linea = f.readline()
            sep = ";" if primera_linea.count(";") > primera_linea.count(",") else ","
            df = pd.read_csv(ruta, encoding=enc, sep=sep, low_memory=False)
            logger.info(
                f"CSV leído: {ruta.name} | enc={enc} | sep='{sep}' | {len(df)} filas"
            )
        return df

    except Exception as e:
        logger.error(f"Error al leer {ruta.name}: {e}")
        return None


def _normalizar_nombres_columnas(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normaliza nombres de columnas: minúsculas, sin espacios ni tildes.
    Mapea nombres alternativos comunes de archivos REMMAQ/NASA POWER.
    """
    import re

    # Tabla de reemplazos para tildes y caracteres especiales
    reemplazos = str.maketrans(
        "áéíóúÁÉÍÓÚàèìòùÀÈÌÒÙäëïöüÄËÏÖÜñÑ",
        "aeiouAEIOUaeiouAEIOUaeiouAEIOUnn",
    )

    nuevos = []
    for col in df.columns:
        nuevo = str(col).lower().strip()
        nuevo = nuevo.translate(reemplazos)
        nuevo = nuevo.replace(" ", "_").replace("-", "_")
        nuevo = re.sub(r"[^a-z0-9_]", "", nuevo)
        nuevos.append(nuevo)

    df.columns = nuevos

    # ── Mapeo de nombres alternativos a nombres estándar del sistema
    MAPA_COLUMNAS = {
        # Fecha
        "date": "fecha", "datetime": "fecha", "time": "fecha",
        "fecha_hora": "fecha", "timestamp": "fecha",
        # Estación
        "station": "estacion", "nombre_estacion": "estacion",
        "estacion_monitoreo": "estacion", "id_estacion": "estacion",
        # Ciudad
        "city": "ciudad", "municipio": "ciudad",
        # Contaminantes (formatos alternativos)
        "pm2_5": "pm25", "pm2.5": "pm25", "pm_25": "pm25", "pm2_5_ug_m3": "pm25",
        "pm_10": "pm10", "pm10_ug_m3": "pm10",
        "co_ppm": "co", "monoxide": "co",
        "no2_ug_m3": "no2", "nitrogendioxide": "no2",
        "o3_ug_m3": "o3", "ozone": "o3",
        "so2_ug_m3": "so2", "sulfurdioxide": "so2",
        # Meteorología (formatos NASA POWER)
        "t2m": "temperatura", "t2m_max": "temperatura_max", "t2m_min": "temperatura_min",
        "rh2m": "humedad", "humidity": "humedad",
        "ws10m": "velocidad_viento", "wind_speed": "velocidad_viento",
        "prectotcorr": "precipitacion", "precipitation": "precipitacion",
        "allsky_sfc_sw_dwn": "radiacion_solar", "solar_radiation": "radiacion_solar",
    }

    df = df.rename(columns={k: v for k, v in MAPA_COLUMNAS.items() if k in df.columns})
    return df


def leer_datos_aire(
    solo_ejemplo: bool = False,
    usar_api: bool | None = None,
) -> pd.DataFrame:
    """
    Carga datos de calidad del aire desde la fuente disponible.
    Prioridad: data/raw/ → data/sample/ → generar automáticamente.

    Args:
        solo_ejemplo: Si True, usa directamente el dataset de ejemplo.

    Returns:
        DataFrame con datos crudos de calidad del aire.
    """
    # ── Opción 1: Usar datos reales de data/raw/
    if not solo_ejemplo and _api_activada(usar_api):
        for recolector in (recolectar_aire_openaq, recolectar_aire_waqi):
            df_api = recolector()
            if df_api is not None and not df_api.empty:
                logger.info(f"Fuente: API externa | {df_api.attrs.get('fuente_api', 'desconocida')}")
                fuente_api = df_api.attrs.get("fuente_api", "desconocida")
                df_api = _normalizar_nombres_columnas(df_api)
                df_api.attrs["fuente_api"] = fuente_api
                return df_api
        logger.warning("No hubo datos de aire por API. Se usara fallback local.")

    if not solo_ejemplo:
        for nombre in ["calidad_aire_original.csv", "calidad_aire_original.xlsx",
                       "calidad_aire.csv", "air_quality.csv", "remmaq.csv"]:
            ruta = CONFIG["data_raw"] / nombre
            df = _leer_csv_o_excel(ruta)
            if df is not None and not df.empty:
                logger.info(f"Fuente: datos reales | {ruta.name}")
                df = _normalizar_nombres_columnas(df)
                return df

    # ── Opción 2: Usar dataset de ejemplo de data/sample/
    ruta_sample = CONFIG["data_sample"] / CONFIG["archivo_sample_aire"]
    if not ruta_sample.exists():
        logger.info("Dataset de ejemplo no encontrado. Generando automáticamente...")
        guardar_datos_ejemplo()

    df = _leer_csv_o_excel(ruta_sample)
    if df is not None and not df.empty:
        logger.info(
            f"Fuente: dataset de ejemplo (DATOS SIMULADOS) | "
            f"{ruta_sample.name} | {len(df)} filas"
        )
        return df

    raise FileNotFoundError(
        "No se encontraron datos de calidad del aire. "
        "Coloca archivos en data/raw/ o ejecuta con --generar-muestra."
    )


def leer_datos_clima(
    solo_ejemplo: bool = False,
    usar_api: bool | None = None,
) -> pd.DataFrame:
    """
    Carga datos meteorológicos desde la fuente disponible.
    Prioridad: data/raw/ → data/sample/ → generar automáticamente.

    Args:
        solo_ejemplo: Si True, usa directamente el dataset de ejemplo.

    Returns:
        DataFrame con datos crudos meteorológicos.
    """
    if not solo_ejemplo and _api_activada(usar_api):
        try:
            df_api = recolectar_clima_nasa_power()
            if df_api is not None and not df_api.empty:
                logger.info("Fuente: API externa | NASA POWER")
                df_api = _normalizar_nombres_columnas(df_api)
                df_api.attrs["fuente_api"] = "NASA POWER"
                return df_api
        except Exception as exc:
            logger.warning(f"NASA POWER no respondio correctamente: {_sanitizar_error(exc)}")
            logger.warning("No hubo datos climaticos por API. Se usara fallback local.")

    if not solo_ejemplo:
        for nombre in ["clima_original.csv", "clima_original.xlsx",
                       "meteorologia.csv", "nasa_power.csv", "climate.csv"]:
            ruta = CONFIG["data_raw"] / nombre
            df = _leer_csv_o_excel(ruta)
            if df is not None and not df.empty:
                logger.info(f"Fuente: datos reales | {ruta.name}")
                df = _normalizar_nombres_columnas(df)
                return df

    ruta_sample = CONFIG["data_sample"] / CONFIG["archivo_sample_clima"]
    if not ruta_sample.exists():
        logger.info("Dataset de clima no encontrado. Generando automáticamente...")
        guardar_datos_ejemplo()

    df = _leer_csv_o_excel(ruta_sample)
    if df is not None and not df.empty:
        logger.info(
            f"Fuente: dataset de ejemplo (DATOS SIMULADOS) | "
            f"{ruta_sample.name} | {len(df)} filas"
        )
        return df

    raise FileNotFoundError(
        "No se encontraron datos meteorológicos. "
        "Coloca archivos en data/raw/ o ejecuta con --generar-muestra."
    )


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 3: REPORTE DE CARGA
# ═══════════════════════════════════════════════════════════════

def mostrar_reporte_carga(df_aire: pd.DataFrame, df_clima: pd.DataFrame) -> None:
    """Muestra un resumen de los datos cargados."""
    sep = "─" * 55

    print(f"\n{sep}")
    print(f"  REPORTE DE CARGA — SIAQ")
    print(sep)

    print(f"\n  CALIDAD DEL AIRE ({len(df_aire)} filas × {len(df_aire.columns)} cols)")
    print(f"  Columnas: {list(df_aire.columns)}")
    if "fecha" in df_aire.columns:
        try:
            fechas = pd.to_datetime(df_aire["fecha"], errors="coerce")
            print(f"  Período: {fechas.min().date()} → {fechas.max().date()}")
        except Exception:
            pass
    if "estacion" in df_aire.columns:
        print(f"  Estaciones: {sorted(df_aire['estacion'].dropna().unique())}")
    print(f"  Valores nulos:\n{df_aire.isnull().sum().to_string()}")

    print(f"\n  VARIABLES METEOROLÓGICAS ({len(df_clima)} filas × {len(df_clima.columns)} cols)")
    print(f"  Columnas: {list(df_clima.columns)}")
    if "fecha" in df_clima.columns:
        try:
            fechas = pd.to_datetime(df_clima["fecha"], errors="coerce")
            print(f"  Período: {fechas.min().date()} → {fechas.max().date()}")
        except Exception:
            pass
    print(f"  Valores nulos:\n{df_clima.isnull().sum().to_string()}")

    print(f"\n{sep}\n")


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 4: EJECUCIÓN DIRECTA
# ═══════════════════════════════════════════════════════════════

def main(args: argparse.Namespace) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Función principal del script de recolección."""
    crear_directorios()

    if args.generar_muestra:
        logger.info("Forzando regeneración de datasets de ejemplo...")
        guardar_datos_ejemplo()

    df_aire = leer_datos_aire(
        solo_ejemplo=args.solo_ejemplo,
        usar_api=args.usar_api,
    )
    df_clima = leer_datos_clima(
        solo_ejemplo=args.solo_ejemplo,
        usar_api=args.usar_api,
    )
    mostrar_reporte_carga(df_aire, df_clima)

    return df_aire, df_clima


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="SIAQ — Recolección de datos de calidad del aire"
    )
    parser.add_argument(
        "--solo-ejemplo",
        action="store_true",
        help="Ignorar data/raw/ y usar directamente el dataset de ejemplo",
    )
    parser.add_argument(
        "--generar-muestra",
        action="store_true",
        help="Regenerar los archivos de ejemplo en data/sample/ (sobrescribe)",
    )
    parser.add_argument(
        "--usar-api",
        action="store_true",
        help="Intentar recoleccion desde OpenAQ/WAQI/NASA POWER antes del fallback local",
    )
    args = parser.parse_args()
    main(args)
