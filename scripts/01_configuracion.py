"""
============================================================
SIAQ: Sistema Inteligente de Análisis Predictivo de la
      Calidad del Aire en Quito
============================================================
Script  : 01_configuracion.py
Propósito: Configuración central del proyecto. Carga variables
           de entorno, define rutas, configura logging y provee
           la función de conexión a SQL Server.
           Importado por todos los demás scripts del sistema.
Autor   : SIAQ Project — data-engineer
Fecha   : 2026-05-05
============================================================
USO:
    from scripts.configuracion import CONFIG, crear_engine, logger
    O ejecutar directamente para verificar la configuración:
    python scripts/01_configuracion.py
============================================================
"""

import os
import sys
import logging
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# ─────────────────────────────────────────────────────────────
# 1. RAÍZ DEL PROYECTO
#    Detecta automáticamente la raíz del proyecto buscando
#    el archivo .env.example como marcador de posición.
# ─────────────────────────────────────────────────────────────

def _encontrar_raiz_proyecto() -> Path:
    """Busca la raíz del proyecto subiendo desde el directorio actual."""
    directorio = Path(__file__).resolve().parent
    # Subir hasta encontrar .env.example o .git
    for _ in range(5):
        if (directorio / ".env.example").exists() or (directorio / ".git").exists():
            return directorio
        directorio = directorio.parent
    # Si no encuentra el marcador, usar directorio del script
    return Path(__file__).resolve().parent.parent


ROOT_DIR = _encontrar_raiz_proyecto()

# Asegurar que el directorio raíz esté en el path de importaciones
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# ─────────────────────────────────────────────────────────────
# 2. CARGA DE VARIABLES DE ENTORNO
#    Carga .env desde la raíz del proyecto. Si no existe,
#    usa los valores por defecto definidos más abajo.
# ─────────────────────────────────────────────────────────────

_env_path = ROOT_DIR / ".env"
if _env_path.exists():
    load_dotenv(_env_path)
else:
    # Cargar desde .env.example como fallback (sin credenciales reales)
    _env_example = ROOT_DIR / ".env.example"
    if _env_example.exists():
        load_dotenv(_env_example)

# ─────────────────────────────────────────────────────────────
# 3. CONFIGURACIÓN DE RUTAS
#    Todas las rutas son relativas a ROOT_DIR para garantizar
#    portabilidad entre sistemas operativos.
# ─────────────────────────────────────────────────────────────

CONFIG = {
    # ── Metadatos del proyecto
    "proyecto":         os.getenv("PROJECT_NAME", "SIAQ"),
    "entorno":          os.getenv("APP_ENV", "development"),
    "version":          "1.0.0",

    # ── Rutas de datos
    "data_raw":         ROOT_DIR / os.getenv("DATA_RAW_PATH", "data/raw"),
    "data_processed":   ROOT_DIR / os.getenv("DATA_PROCESSED_PATH", "data/processed"),
    "data_sample":      ROOT_DIR / os.getenv("DATA_SAMPLE_PATH", "data/sample"),

    # ── Rutas de salidas
    "models":           ROOT_DIR / os.getenv("MODELS_PATH", "models"),
    "reports_img":      ROOT_DIR / os.getenv("REPORTS_IMG_PATH", "reports/img"),
    "reports":          ROOT_DIR / "reports",

    # ── Nombres de archivos de datos
    "archivo_aire_raw":         "calidad_aire_original.csv",
    "archivo_clima_raw":        "clima_original.csv",
    "archivo_aire_limpio":      "calidad_aire_limpio.csv",
    "archivo_dataset_modelo":   "dataset_modelo.csv",
    "archivo_sample_aire":      "dataset_calidad_aire_ejemplo.csv",
    "archivo_sample_clima":     "dataset_clima_ejemplo.csv",
    "archivo_modelo":           "modelo_calidad_aire.pkl",

    # ── Conexión SQL Server
    "sql_server":       os.getenv("SQL_SERVER", "localhost"),
    "sql_database":     os.getenv("SQL_DATABASE", "SIAQ_CalidadAire"),
    "sql_user":         os.getenv("SQL_USER", ""),
    "sql_password":     os.getenv("SQL_PASSWORD", ""),
    "sql_driver":       os.getenv("SQL_DRIVER", "ODBC Driver 17 for SQL Server"),
    "sql_trust_cert":   os.getenv("SQL_TRUST_SERVER_CERTIFICATE", "yes"),
    "sql_encrypt":      os.getenv("SQL_ENCRYPT", "no"),
}

# ─────────────────────────────────────────────────────────────
# 4. CONSTANTES DEL DOMINIO
#    Umbrales, nombres de columnas y categorías definidas una
#    sola vez para que todos los scripts los importen.
# ─────────────────────────────────────────────────────────────

# Umbrales de PM2.5 para categorización (µg/m³) — fuente: EPA
UMBRALES_PM25 = {
    "Buena":     (0.0,   12.0),
    "Moderada":  (12.01, 35.4),
    "Mala":      (35.41, 55.4),
    "Muy mala":  (55.41, 150.4),
    "Peligrosa": (150.41, float("inf")),
}

# Orden lógico de categorías (de mejor a peor)
ORDEN_CATEGORIAS = ["Buena", "Moderada", "Mala", "Muy mala", "Peligrosa"]

# Columnas del dataset de calidad del aire (raw → esperadas)
COLUMNAS_AIRE = ["fecha", "estacion", "ciudad", "pm25", "pm10", "co", "no2", "o3", "so2"]

# Columnas del dataset meteorológico (raw → esperadas)
COLUMNAS_CLIMA = [
    "fecha", "ciudad", "temperatura", "temperatura_max", "temperatura_min",
    "humedad", "velocidad_viento", "precipitacion", "radiacion_solar",
]

# Columnas numéricas de contaminantes (para validación y limpieza)
CONTAMINANTES = ["pm25", "pm10", "co", "no2", "o3", "so2"]

# Columnas meteorológicas (para validación y limpieza)
VARIABLES_CLIMA = [
    "temperatura", "temperatura_max", "temperatura_min",
    "humedad", "velocidad_viento", "precipitacion", "radiacion_solar",
]

# Features para el modelo predictivo (SIN pm25 para evitar data leakage)
FEATURES_MODELO = [
    "pm10", "co", "no2", "o3", "so2",
    "temperatura", "humedad", "velocidad_viento",
    "precipitacion", "radiacion_solar",
]

TARGET_MODELO = "categoria_calidad"

# ─────────────────────────────────────────────────────────────
# 5. CONFIGURACIÓN DE LOGGING
#    Formato consistente para todos los scripts del proyecto.
# ─────────────────────────────────────────────────────────────

def _configurar_logging(nombre: str = "siaq") -> logging.Logger:
    """Configura y retorna un logger estándar del proyecto."""
    _logger = logging.getLogger(nombre)

    if _logger.handlers:
        return _logger  # Ya configurado, evitar duplicar handlers

    _logger.setLevel(logging.INFO)

    # Handler de consola
    handler_consola = logging.StreamHandler(sys.stdout)
    handler_consola.setLevel(logging.INFO)
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler_consola.setFormatter(formatter)
    _logger.addHandler(handler_consola)

    return _logger


logger = _configurar_logging("siaq")

# ─────────────────────────────────────────────────────────────
# 6. GESTIÓN DE DIRECTORIOS
#    Crea las carpetas necesarias si no existen.
# ─────────────────────────────────────────────────────────────

def crear_directorios() -> None:
    """Crea todos los directorios del proyecto si no existen."""
    directorios = [
        CONFIG["data_raw"],
        CONFIG["data_processed"],
        CONFIG["data_sample"],
        CONFIG["models"],
        CONFIG["reports_img"],
        CONFIG["reports"],
    ]
    for directorio in directorios:
        Path(directorio).mkdir(parents=True, exist_ok=True)

    logger.info("Directorios del proyecto verificados.")


# ─────────────────────────────────────────────────────────────
# 7. CONEXIÓN A SQL SERVER
# ─────────────────────────────────────────────────────────────

def crear_engine(validar: bool = False):
    """
    Crea un engine de SQLAlchemy para SQL Server.

    Args:
        validar: Si True, prueba la conexión inmediatamente
                 y lanza excepción si falla.

    Returns:
        sqlalchemy.engine.Engine listo para usar.

    Raises:
        ImportError: Si sqlalchemy o pyodbc no están instalados.
        Exception: Si validar=True y la conexión falla.
    """
    try:
        from sqlalchemy import create_engine as _create_engine, text
        from urllib.parse import quote_plus
    except ImportError as e:
        raise ImportError(
            "Instalar dependencias: pip install sqlalchemy pyodbc"
        ) from e

    conn_str = (
        f"DRIVER={{{CONFIG['sql_driver']}}};"
        f"SERVER={CONFIG['sql_server']};"
        f"DATABASE={CONFIG['sql_database']};"
        f"UID={CONFIG['sql_user']};"
        f"PWD={CONFIG['sql_password']};"
        f"TrustServerCertificate={CONFIG['sql_trust_cert']};"
        f"Encrypt={CONFIG['sql_encrypt']};"
    )
    params = quote_plus(conn_str)
    engine = _create_engine(
        f"mssql+pyodbc:///?odbc_connect={params}",
        fast_executemany=True,   # Mejora rendimiento en inserciones masivas
        pool_pre_ping=True,      # Verifica conexión antes de usarla
    )

    if validar:
        with engine.connect() as conn:
            resultado = conn.execute(text("SELECT DB_NAME() AS BaseDatos")).fetchone()
            logger.info(f"Conexión exitosa a SQL Server | Base de datos: {resultado[0]}")

    return engine


def verificar_conexion_sql() -> bool:
    """Verifica la conexión a SQL Server. Retorna True si exitosa, False si falla."""
    try:
        engine = crear_engine(validar=True)
        engine.dispose()
        return True
    except Exception as e:
        logger.warning(f"No se pudo conectar a SQL Server: {e}")
        return False


# ─────────────────────────────────────────────────────────────
# 8. FUNCIÓN DE CATEGORIZACIÓN DE CALIDAD DEL AIRE
#    Definida aquí para que sea importada por todos los scripts
#    y no se duplique la lógica.
# ─────────────────────────────────────────────────────────────

def clasificar_calidad_aire(pm25: float) -> str | None:
    """
    Clasifica la calidad del aire según el valor de PM2.5 (µg/m³).
    Umbrales basados en el índice EPA / AQI adaptado.

    Args:
        pm25: Valor de PM2.5 en µg/m³.

    Returns:
        Categoría como string, o None si el valor es inválido.
    """
    if pm25 is None:
        return None
    try:
        pm25 = float(pm25)
    except (TypeError, ValueError):
        return None

    if pm25 < 0:
        return None  # Valor físicamente imposible
    elif pm25 <= 12.0:
        return "Buena"
    elif pm25 <= 35.4:
        return "Moderada"
    elif pm25 <= 55.4:
        return "Mala"
    elif pm25 <= 150.4:
        return "Muy mala"
    else:
        return "Peligrosa"


# ─────────────────────────────────────────────────────────────
# 9. VERIFICACIÓN DE CONFIGURACIÓN (al ejecutar directamente)
# ─────────────────────────────────────────────────────────────

def _mostrar_configuracion() -> None:
    """Muestra un resumen de la configuración activa."""
    separador = "=" * 60
    print(separador)
    print(f"  SIAQ — Configuración del entorno")
    print(separador)
    print(f"  Proyecto     : {CONFIG['proyecto']}")
    print(f"  Entorno      : {CONFIG['entorno']}")
    print(f"  Versión      : {CONFIG['version']}")
    print(f"  Raíz         : {ROOT_DIR}")
    print(f"  Timestamp    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    print(f"  Rutas de datos:")
    print(f"    data/raw       : {CONFIG['data_raw']}")
    print(f"    data/processed : {CONFIG['data_processed']}")
    print(f"    data/sample    : {CONFIG['data_sample']}")
    print(f"    models         : {CONFIG['models']}")
    print(f"    reports/img    : {CONFIG['reports_img']}")
    print()
    print(f"  SQL Server:")
    print(f"    Servidor   : {CONFIG['sql_server']}")
    print(f"    Base datos : {CONFIG['sql_database']}")
    print(f"    Usuario    : {CONFIG['sql_user'] or '(no configurado)'}")
    print(f"    Driver     : {CONFIG['sql_driver']}")
    print()

    # Verificar que los directorios existen
    for clave in ["data_raw", "data_processed", "data_sample", "models", "reports_img"]:
        ruta = CONFIG[clave]
        estado = "✓" if Path(ruta).exists() else "✗ (no existe)"
        print(f"  {clave:<20}: {estado}")

    print()
    print(f"  Probando conexión SQL Server...")
    if verificar_conexion_sql():
        print(f"  Conexión SQL Server: ✓ EXITOSA")
    else:
        print(f"  Conexión SQL Server: ✗ FALLÓ (verificar .env y SQL Server)")

    print(separador)


if __name__ == "__main__":
    crear_directorios()
    _mostrar_configuracion()
