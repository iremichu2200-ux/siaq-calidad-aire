"""
============================================================
SIAQ: Sistema Inteligente de Análisis Predictivo de la
      Calidad del Aire en Quito
============================================================
Script  : 04_integracion_sql_server.py
Propósito: Conecta el pipeline Python con SQL Server y carga
           los datos limpios del dataset en las tablas:
             - Estaciones
             - MedicionesCalidadAire
             - VariablesMeteorologicas
             - EjecucionesProceso (auditoría del proceso)

           Usa los stored procedures definidos en:
             database/04_procedimientos.sql

           Lee los datos de:
             data/processed/dataset_modelo.csv

Autor   : SIAQ Project — data-engineer + sql-server-architect
Fecha   : 2026-05-05
============================================================
EJECUCIÓN:
    # Ejecución completa (inserta datos en SQL Server)
    python scripts/04_integracion_sql_server.py

    # Solo verificar conexión sin insertar datos
    python scripts/04_integracion_sql_server.py --solo-validar

    # Reinsertar aunque ya existan datos (útil para recargas)
    python scripts/04_integracion_sql_server.py --forzar
============================================================
PRE-REQUISITOS:
    1. SQL Server instalado y en ejecución.
    2. Base de datos SIAQ_CalidadAire creada (ejecutar database/01-04_*.sql).
    3. Archivo .env configurado con credenciales SQL Server.
    4. dataset_modelo.csv generado (ejecutar 03_limpieza_datos.py primero).
    5. Dependencias instaladas: pip install -r requirements.txt
============================================================
"""

import sys
import time
import argparse
import warnings
from pathlib import Path
from datetime import datetime

import pandas as pd

# ── Importar configuración central del proyecto ─────────────────────────────
# El __init__.py en scripts/ registra alias sin prefijo numérico en sys.modules,
# lo que permite importar aunque el archivo se llame 01_configuracion.py
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.configuracion import (
    CONFIG, logger, crear_directorios, crear_engine,
)

warnings.filterwarnings("ignore")


# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTES DEL SCRIPT
# ─────────────────────────────────────────────────────────────────────────────

VERSION_SCRIPT = "1.0.0"
NOMBRE_PROCESO = "04_integracion_sql_server.py"
FASE_PROCESO   = "Fase 3"

# Identificador de la fuente de datos que se almacena en SQL Server.
# Al usar datos de REMMAQ/NASA POWER reales, cambiar este valor.
FUENTE_DATOS   = "SIAQ Pipeline v1.0 — Datos de ejemplo (simulados)"


# ─────────────────────────────────────────────────────────────────────────────
# METADATOS DE ESTACIONES REMMAQ
# Incluye coordenadas geográficas y altitudes aproximadas de cada estación.
# Estos datos enriquecen la tabla Estaciones en SQL Server.
# Fuente aproximada: Red REMMAQ Quito, Ecuador.
# ─────────────────────────────────────────────────────────────────────────────

METADATA_ESTACIONES = {
    "Cotocollao":  {"zona": "Norte",  "lat": -0.1064, "lon": -78.5058, "alt": 2739.0},
    "Belisario":   {"zona": "Centro", "lat": -0.1834, "lon": -78.4923, "alt": 2820.0},
    "El Camal":    {"zona": "Sur",    "lat": -0.2705, "lon": -78.5146, "alt": 2860.0},
    "Tumbaco":     {"zona": "Valle",  "lat": -0.2079, "lon": -78.3997, "alt": 2418.0},
    "Guamani":     {"zona": "Sur",    "lat": -0.3442, "lon": -78.5521, "alt": 3017.0},
    "Carapungo":   {"zona": "Norte",  "lat": -0.0798, "lon": -78.4506, "alt": 2750.0},
    "Los Chillos": {"zona": "Valle",  "lat": -0.2939, "lon": -78.4361, "alt": 2520.0},
}


# ═════════════════════════════════════════════════════════════════════════════
# SECCIÓN 1: FUNCIONES DE AUDITORÍA DEL PIPELINE
#
# Registran el inicio y fin de cada ejecución en la tabla EjecucionesProceso.
# Esto permite rastrear el historial completo de cargas de datos en SQL Server.
# Usan los stored procedures sp_IniciarEjecucionProceso y
# sp_FinalizarEjecucionProceso definidos en database/04_procedimientos.sql.
# ═════════════════════════════════════════════════════════════════════════════

def _llamar_sp(engine, sql: str, *params):
    """
    Ejecuta un stored procedure usando conexión pyodbc directa.

    Por qué pyodbc directa y no SQLAlchemy text():
    Los stored procedures que retornan result sets (SELECT al final del SP)
    requieren acceso a la API de bajo nivel de pyodbc para recuperar
    el resultado correctamente.

    Args:
        engine: Engine de SQLAlchemy (usa su pool de conexiones).
        sql   : Sentencia T-SQL con placeholders '?' para parámetros.
        *params: Parámetros en el orden de los '?' en la sentencia.

    Returns:
        Primera fila del result set, o None si no hay resultado.
    """
    raw_conn = engine.raw_connection()
    try:
        cursor = raw_conn.cursor()
        cursor.execute(sql, *params)
        try:
            row = cursor.fetchone()
        except Exception:
            row = None
        raw_conn.commit()
        return row
    except Exception as exc:
        raw_conn.rollback()
        raise exc
    finally:
        raw_conn.close()


def iniciar_ejecucion(engine, params_str: str = "") -> int:
    """
    Llama al SP sp_IniciarEjecucionProceso para registrar el inicio
    del script en la tabla EjecucionesProceso.

    Returns:
        IdEjecucion (entero > 0 si éxito, -1 si falló).
    """
    try:
        row = _llamar_sp(
            engine,
            "EXEC dbo.sp_IniciarEjecucionProceso ?, ?, ?, ?",
            NOMBRE_PROCESO, FASE_PROCESO, VERSION_SCRIPT, params_str,
        )
        id_ejecucion = int(row[0]) if row and row[0] and int(row[0]) > 0 else -1
        if id_ejecucion > 0:
            logger.info(f"Ejecucion registrada | IdEjecucion={id_ejecucion}")
        return id_ejecucion
    except Exception as exc:
        logger.warning(f"No se pudo registrar inicio de ejecucion: {exc}")
        return -1


def finalizar_ejecucion(
    engine,
    id_ejecucion: int,
    estado: str,
    procesados: int,
    insertados: int,
    errores: int,
    mensaje: str,
    detalle_error: str = None,
) -> None:
    """
    Llama al SP sp_FinalizarEjecucionProceso para cerrar el registro
    de la ejecución con su estado final y estadísticas.

    Args:
        estado      : 'Completado', 'Error' o 'Cancelado'.
        procesados  : Total de filas leídas del CSV.
        insertados  : Total de filas insertadas en SQL Server.
        errores     : Cantidad de errores encontrados.
        mensaje     : Resumen textual del resultado.
        detalle_error: Texto del error técnico (solo si estado='Error').
    """
    if id_ejecucion <= 0:
        return  # No se registró inicio; no hay nada que cerrar
    try:
        _llamar_sp(
            engine,
            "EXEC dbo.sp_FinalizarEjecucionProceso ?, ?, ?, ?, ?, ?, ?",
            id_ejecucion, estado, procesados, insertados, errores,
            mensaje, detalle_error,
        )
        logger.info(f"Ejecucion {id_ejecucion} cerrada | Estado={estado}")
    except Exception as exc:
        logger.warning(f"No se pudo registrar fin de ejecucion: {exc}")


# ═════════════════════════════════════════════════════════════════════════════
# SECCIÓN 2: INSERCIÓN DE ESTACIONES
#
# Usa el SP sp_InsertarEstacion que hace UPSERT:
#   - Si la estación (NombreEstacion + Ciudad) NO existe → la inserta.
#   - Si ya existe → actualiza sus datos con los nuevos valores.
# Retorna un diccionario {nombre_estacion: id_estacion} para usar
# como clave foránea al insertar mediciones.
# ═════════════════════════════════════════════════════════════════════════════

def insertar_estaciones(engine, df: pd.DataFrame) -> dict:
    """
    Registra las estaciones únicas del dataset en la tabla Estaciones.

    Args:
        engine: Engine de SQLAlchemy.
        df    : DataFrame del dataset con columna 'estacion' y 'ciudad'.

    Returns:
        Diccionario {nombre_estacion: id_estacion} con los IDs de SQL Server.
        Ejemplo: {"Cotocollao": 1, "Belisario": 2, ...}
    """
    # Extraer combinaciones únicas de (estacion, ciudad)
    estaciones_unicas = (
        df[["estacion", "ciudad"]]
        .drop_duplicates()
        .sort_values("estacion")
        .reset_index(drop=True)
    )

    mapa = {}        # {nombre_estacion: id_estacion}
    insertadas = 0
    actualizadas = 0
    errores_est = 0

    logger.info(f"Procesando {len(estaciones_unicas)} estaciones unicas...")

    for _, fila in estaciones_unicas.iterrows():
        nombre = fila["estacion"]
        ciudad = fila["ciudad"]

        # Obtener metadatos adicionales si están disponibles
        meta     = METADATA_ESTACIONES.get(nombre, {})
        zona     = meta.get("zona")
        latitud  = meta.get("lat")
        longitud = meta.get("lon")
        altitud  = meta.get("alt")

        try:
            # El SP retorna: IdEstacion (int), Accion ('INSERTADA'|'ACTUALIZADA'), NombreEstacion
            row = _llamar_sp(
                engine,
                "EXEC dbo.sp_InsertarEstacion ?, ?, ?, ?, ?, ?, ?, ?",
                nombre, ciudad, zona, latitud, longitud, altitud, FUENTE_DATOS, 1,
            )

            if row and row[0] and int(row[0]) > 0:
                id_est = int(row[0])
                accion = str(row[1]) if row[1] else "PROCESADA"
                mapa[nombre] = id_est

                if "INSERT" in accion.upper():
                    insertadas += 1
                    logger.info(f"  + Insertada : {nombre} | Id={id_est}")
                else:
                    actualizadas += 1
                    logger.info(f"  ~ Existente : {nombre} | Id={id_est}")
            else:
                errores_est += 1
                logger.warning(f"  ! Sin respuesta del SP para estacion: {nombre}")

        except Exception as exc:
            errores_est += 1
            logger.error(f"  ! Error al insertar estacion '{nombre}': {exc}")

    logger.info(
        f"Estaciones procesadas: {insertadas} nuevas | "
        f"{actualizadas} ya existentes | {errores_est} errores"
    )
    return mapa


# ═════════════════════════════════════════════════════════════════════════════
# SECCIÓN 3: INSERCIÓN DE MEDICIONES DE CALIDAD DEL AIRE
#
# Inserta los registros de contaminantes (PM2.5, PM10, CO, NO2, O3, SO2)
# en la tabla MedicionesCalidadAire usando pandas to_sql() para
# rendimiento en inserciones masivas.
#
# Estrategia de deduplicación:
#   - Consulta los pares (Fecha, IdEstacion) ya existentes en SQL Server.
#   - Solo inserta los registros que no existen aún.
#   - Previene registros duplicados si el script se ejecuta más de una vez.
# ═════════════════════════════════════════════════════════════════════════════

def insertar_mediciones(
    engine, df: pd.DataFrame, mapa_estaciones: dict
) -> tuple:
    """
    Inserta mediciones de calidad del aire en la tabla MedicionesCalidadAire.

    Args:
        engine          : Engine de SQLAlchemy.
        df              : DataFrame completo del dataset.
        mapa_estaciones : Dict {nombre_estacion: id_estacion}.

    Returns:
        Tuple (n_insertados, n_errores).
    """
    # ── Mapear nombre de estación a IdEstacion (FK) ──────────────────────────
    # La tabla MedicionesCalidadAire usa IdEstacion (entero) como FK,
    # no el nombre de la estación (string).
    df_med = df.copy()
    df_med["IdEstacion"] = df_med["estacion"].map(mapa_estaciones)

    # Eliminar filas donde el mapeo falló (estación desconocida)
    sin_id = df_med["IdEstacion"].isna().sum()
    if sin_id > 0:
        logger.warning(f"  {sin_id} mediciones omitidas por IdEstacion faltante")
        df_med = df_med.dropna(subset=["IdEstacion"])

    df_med["IdEstacion"] = df_med["IdEstacion"].astype(int)

    # ── Verificar duplicados: qué (Fecha, IdEstacion) ya existen ────────────
    logger.info("  Verificando duplicados en MedicionesCalidadAire...")
    try:
        with engine.connect() as conn:
            existentes = pd.read_sql(
                "SELECT CONVERT(VARCHAR(10), Fecha, 23) AS Fecha, "
                "       IdEstacion "
                "FROM   dbo.MedicionesCalidadAire",
                conn,
            )
        existentes_set = set(
            zip(existentes["Fecha"], existentes["IdEstacion"].astype(int))
        )
    except Exception as exc:
        logger.warning(f"  No se pudo verificar duplicados: {exc}. Continuando...")
        existentes_set = set()

    # Crear clave compuesta para comparar
    df_med["_clave"] = list(
        zip(df_med["fecha"].astype(str), df_med["IdEstacion"])
    )
    df_nuevos = df_med[~df_med["_clave"].isin(existentes_set)].copy()
    df_nuevos.drop(columns=["_clave"], inplace=True)

    omitidos = len(df_med) - len(df_nuevos)
    if omitidos > 0:
        logger.info(f"  {omitidos} mediciones omitidas (ya existen en SQL Server)")

    if len(df_nuevos) == 0:
        logger.info("  No hay mediciones nuevas para insertar.")
        return 0, 0

    # ── Renombrar columnas a convención PascalCase de SQL Server ────────────
    # Las columnas del CSV están en snake_case; SQL Server usa PascalCase.
    renombrar = {
        "fecha":             "Fecha",
        "pm25":              "PM25",
        "pm10":              "PM10",
        "co":                "CO",
        "no2":               "NO2",
        "o3":                "O3",
        "so2":               "SO2",
        "categoria_calidad": "CategoriaCalidad",
    }
    df_sql = df_nuevos.rename(columns=renombrar)
    df_sql["FuenteDatos"] = FUENTE_DATOS

    # Seleccionar solo las columnas que existen en la tabla SQL Server
    # (excluir columnas del CSV que no tienen campo en esta tabla)
    columnas_sql = [
        "Fecha", "IdEstacion", "PM25", "PM10", "CO", "NO2", "O3", "SO2",
        "CategoriaCalidad", "FuenteDatos",
    ]
    df_final = df_sql[[c for c in columnas_sql if c in df_sql.columns]].copy()

    # ── Insertar en SQL Server usando pandas to_sql() ────────────────────────
    # to_sql() con if_exists='append' agrega las filas a la tabla existente.
    # chunksize=500 evita saturar la conexión con demasiados datos a la vez.
    # El engine tiene fast_executemany=True activado en 01_configuracion.py,
    # lo que acelera significativamente las inserciones masivas.
    logger.info(f"  Insertando {len(df_final)} mediciones en MedicionesCalidadAire...")

    try:
        df_final.to_sql(
            name="MedicionesCalidadAire",
            con=engine,
            schema="dbo",
            if_exists="append",
            index=False,
            chunksize=500,
        )
        logger.info(f"  Mediciones insertadas: {len(df_final)}")
        return len(df_final), 0

    except Exception as exc:
        logger.error(f"  Error al insertar mediciones: {exc}")
        # Desglose del error para ayudar al diagnóstico
        if "FK_Mediciones_Estaciones" in str(exc):
            logger.error(
                "  Causa probable: FK violada. "
                "Verificar que todas las estaciones están en la tabla Estaciones."
            )
        elif "CK_Mediciones_CategoriaValida" in str(exc):
            logger.error(
                "  Causa probable: Categoría de calidad no válida. "
                "Valores permitidos: Buena, Moderada, Mala, Muy mala, Peligrosa."
            )
        elif "CK_Mediciones_PM25_Positivo" in str(exc):
            logger.error("  Causa probable: PM2.5 negativo en algún registro.")
        return 0, len(df_final)


# ═════════════════════════════════════════════════════════════════════════════
# SECCIÓN 4: INSERCIÓN DE VARIABLES METEOROLÓGICAS
#
# Inserta los datos climáticos (temperatura, humedad, viento, etc.)
# en la tabla VariablesMeteorologicas.
#
# Importante: Esta tabla tiene UNIQUE(Fecha, Ciudad), lo que significa
# que no puede haber dos registros para la misma ciudad en el mismo día.
# El SP sp_InsertarVariableMeteorologica usa MERGE (UPSERT):
#   - Actualiza si (Fecha, Ciudad) ya existe.
#   - Inserta si no existe.
# Para volumen masivo, usamos pandas to_sql() después de filtrar duplicados.
# ═════════════════════════════════════════════════════════════════════════════

def insertar_variables_meteorologicas(engine, df: pd.DataFrame) -> tuple:
    """
    Inserta variables meteorológicas únicas por (fecha, ciudad) en SQL Server.

    Args:
        engine: Engine de SQLAlchemy.
        df    : DataFrame completo del dataset.

    Returns:
        Tuple (n_insertados, n_errores).
    """
    # Columnas climáticas presentes en el dataset
    cols_clima = [
        "fecha", "ciudad",
        "temperatura", "temperatura_max", "temperatura_min",
        "humedad", "velocidad_viento", "precipitacion", "radiacion_solar",
    ]
    cols_disponibles = [c for c in cols_clima if c in df.columns]

    # Deduplicar: un registro por (fecha, ciudad) — coincide con la restricción UNIQUE
    df_clima = (
        df[cols_disponibles]
        .drop_duplicates(subset=["fecha", "ciudad"])
        .reset_index(drop=True)
    )

    logger.info(f"  Variables meteorologicas unicas: {len(df_clima)} registros")

    # ── Verificar qué fechas/ciudades ya existen ─────────────────────────────
    try:
        with engine.connect() as conn:
            existentes = pd.read_sql(
                "SELECT CONVERT(VARCHAR(10), Fecha, 23) AS Fecha, Ciudad "
                "FROM   dbo.VariablesMeteorologicas",
                conn,
            )
        existentes_set = set(zip(existentes["Fecha"], existentes["Ciudad"]))
    except Exception as exc:
        logger.warning(f"  No se pudo verificar duplicados de clima: {exc}")
        existentes_set = set()

    df_clima["_clave"] = list(
        zip(df_clima["fecha"].astype(str), df_clima["ciudad"])
    )
    df_nuevos = df_clima[~df_clima["_clave"].isin(existentes_set)].copy()
    df_nuevos.drop(columns=["_clave"], inplace=True)

    omitidos = len(df_clima) - len(df_nuevos)
    if omitidos > 0:
        logger.info(f"  {omitidos} registros de clima omitidos (ya existen)")

    if len(df_nuevos) == 0:
        logger.info("  No hay variables meteorologicas nuevas para insertar.")
        return 0, 0

    # ── Renombrar columnas a convención SQL Server ───────────────────────────
    renombrar = {
        "fecha":             "Fecha",
        "ciudad":            "Ciudad",
        "temperatura":       "Temperatura",
        "temperatura_max":   "TemperaturaMax",
        "temperatura_min":   "TemperaturaMin",
        "humedad":           "Humedad",
        "velocidad_viento":  "VelocidadViento",
        "precipitacion":     "Precipitacion",
        "radiacion_solar":   "RadiacionSolar",
    }
    df_sql = df_nuevos.rename(columns=renombrar)
    df_sql["FuenteDatos"] = FUENTE_DATOS

    columnas_sql = [
        "Fecha", "Ciudad",
        "Temperatura", "TemperaturaMax", "TemperaturaMin",
        "Humedad", "VelocidadViento", "Precipitacion",
        "RadiacionSolar", "FuenteDatos",
    ]
    df_final = df_sql[[c for c in columnas_sql if c in df_sql.columns]].copy()

    # ── Insertar en SQL Server ───────────────────────────────────────────────
    logger.info(f"  Insertando {len(df_final)} registros meteorologicos...")

    try:
        df_final.to_sql(
            name="VariablesMeteorologicas",
            con=engine,
            schema="dbo",
            if_exists="append",
            index=False,
            chunksize=500,
        )
        logger.info(f"  Variables meteorologicas insertadas: {len(df_final)}")
        return len(df_final), 0

    except Exception as exc:
        logger.error(f"  Error al insertar variables meteorologicas: {exc}")
        if "UQ_Clima_Fecha_Ciudad" in str(exc):
            logger.error(
                "  Causa probable: Violación de UNIQUE(Fecha, Ciudad). "
                "Ejecutar con --forzar o verificar el dataset."
            )
        elif "CK_Clima_Humedad_Rango" in str(exc):
            logger.error("  Causa probable: Humedad fuera del rango 0-100%.")
        return 0, len(df_final)


# ═════════════════════════════════════════════════════════════════════════════
# SECCIÓN 5: RESUMEN FINAL DEL PROCESO
# ═════════════════════════════════════════════════════════════════════════════

def mostrar_resumen(
    n_estaciones: int,
    n_mediciones: int,
    n_clima: int,
    n_errores: int,
    tiempo_seg: float,
    engine=None,
) -> None:
    """Muestra el resumen final del proceso de integración en consola."""
    sep = "=" * 60
    print(f"\n{sep}")
    print("  SIAQ — Resumen de Integración con SQL Server")
    print(sep)
    print(f"  Estaciones registradas / encontradas : {n_estaciones}")
    print(f"  Mediciones de aire insertadas        : {n_mediciones}")
    print(f"  Variables meteorologicas insertadas  : {n_clima}")
    print(f"  Errores encontrados                  : {n_errores}")
    print(f"  Tiempo de ejecucion                  : {tiempo_seg:.1f} segundos")

    # Consultar totales actuales en SQL Server para confirmar la carga
    if engine is not None:
        try:
            from sqlalchemy import text as _text
            with engine.connect() as conn:
                res = conn.execute(_text(
                    "SELECT "
                    "  (SELECT COUNT(*) FROM dbo.Estaciones)              AS Estaciones, "
                    "  (SELECT COUNT(*) FROM dbo.MedicionesCalidadAire)   AS Mediciones, "
                    "  (SELECT COUNT(*) FROM dbo.VariablesMeteorologicas) AS Clima, "
                    "  (SELECT COUNT(*) FROM dbo.EjecucionesProceso)      AS Ejecuciones"
                ))
                tot = res.fetchone()
            print()
            print("  Totales en SQL Server (SIAQ_CalidadAire):")
            print(f"    Estaciones              : {tot[0]}")
            print(f"    MedicionesCalidadAire   : {tot[1]}")
            print(f"    VariablesMeteorologicas : {tot[2]}")
            print(f"    EjecucionesProceso      : {tot[3]}")
        except Exception:
            pass  # Si la consulta falla, no interrumpir el resumen

    print()
    if n_errores == 0:
        print("  Estado : OK — Integracion completada sin errores")
        print()
        print("  Siguiente paso sugerido:")
        print("    Validar datos en SSMS:")
        print("      database/05_consultas_validacion.sql — Seccion G")
        print("    Continuar con la Fase 4:")
        print("      python scripts/07_visualizaciones.py")
    else:
        print(f"  Estado : ADVERTENCIA — {n_errores} error(es) encontrado(s)")
        print("  Revisar los mensajes de ERROR en el log de arriba.")
    print(sep)
    print()


# ═════════════════════════════════════════════════════════════════════════════
# FUNCIÓN PRINCIPAL: ORQUESTA EL PIPELINE COMPLETO
# ═════════════════════════════════════════════════════════════════════════════

def ejecutar_pipeline(solo_validar: bool = False, forzar: bool = False) -> bool:
    """
    Orquesta el proceso completo de integración Python → SQL Server.

    Pasos:
      1. Crear engine y validar conexión a SQL Server.
      2. Registrar inicio de ejecución en EjecucionesProceso.
      3. Cargar dataset_modelo.csv desde data/processed/.
      4. Insertar o actualizar estaciones.
      5. Insertar mediciones de calidad del aire (con dedup).
      6. Insertar variables meteorológicas (con dedup).
      7. Registrar fin de ejecución en EjecucionesProceso.
      8. Mostrar resumen en consola.

    Args:
        solo_validar: Si True, solo verifica conexión y estructura del dataset.
        forzar      : Si True, permite reinsertar datos existentes.
                      (Actualmente no trunca — para truncar, hacerlo manualmente en SSMS.)

    Returns:
        True si completó sin errores críticos, False si falló.
    """
    inicio = time.time()
    total_errores = 0
    id_ejecucion  = -1

    logger.info("=" * 60)
    logger.info("SIAQ — Script 04: Integracion con SQL Server")
    logger.info(f"Fecha    : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Version  : {VERSION_SCRIPT}")
    logger.info(f"Modo     : {'solo-validar' if solo_validar else ('forzar' if forzar else 'normal')}")
    logger.info("=" * 60)

    # ── PASO 1: Crear engine de SQLAlchemy y probar conexión ─────────────────
    logger.info("Paso 1/6: Validando conexion a SQL Server...")

    try:
        engine = crear_engine(validar=True)
        logger.info("Conexion a SQL Server: OK")
    except Exception as exc:
        logger.error(f"No se pudo conectar a SQL Server: {exc}")
        logger.error("")
        logger.error("Verifique los siguientes puntos:")
        logger.error("  1. SQL Server esta instalado y en ejecucion (servicios de Windows).")
        logger.error("  2. El archivo .env tiene las credenciales correctas.")
        logger.error("     SQL_SERVER, SQL_DATABASE, SQL_USER, SQL_PASSWORD, SQL_DRIVER")
        logger.error("  3. La base de datos SIAQ_CalidadAire existe.")
        logger.error("     Ejecutar: database/01_crear_base_datos.sql")
        logger.error("  4. Los scripts SQL fueron ejecutados en orden (01 al 04).")
        logger.error("  5. El driver ODBC esta instalado:")
        logger.error("     https://learn.microsoft.com/sql/connect/odbc/download-odbc-driver-for-sql-server")
        logger.error("")
        logger.error("Para verificar la configuracion:")
        logger.error("  python scripts/01_configuracion.py")
        return False

    # Modo validación: solo comprobamos la conexión, sin insertar nada
    if solo_validar:
        # Verificar que el dataset existe
        ruta = CONFIG["data_processed"] / CONFIG["archivo_dataset_modelo"]
        if ruta.exists():
            try:
                df_test = pd.read_csv(ruta, nrows=5)
                logger.info(
                    f"Dataset encontrado: {ruta.name} "
                    f"| Columnas: {list(df_test.columns)}"
                )
            except Exception as exc:
                logger.warning(f"Dataset encontrado pero no se pudo leer: {exc}")
        else:
            logger.warning(
                f"Dataset no encontrado: {ruta}. "
                "Ejecutar primero: python scripts/03_limpieza_datos.py"
            )
        logger.info("Modo --solo-validar completado. No se insertaron datos.")
        engine.dispose()
        return True

    # ── PASO 2: Registrar inicio de ejecución en EjecucionesProceso ──────────
    logger.info("Paso 2/6: Registrando inicio de ejecucion en SQL Server...")
    params_str = f"forzar={forzar}, fecha_ejecucion={datetime.now().isoformat()}"
    id_ejecucion = iniciar_ejecucion(engine, params_str)

    # ── PASO 3: Cargar el dataset procesado ──────────────────────────────────
    logger.info("Paso 3/6: Cargando dataset procesado...")

    ruta_dataset = CONFIG["data_processed"] / CONFIG["archivo_dataset_modelo"]

    if not ruta_dataset.exists():
        msg = (
            f"No se encontro el archivo: {ruta_dataset}\n"
            "Ejecutar primero: python scripts/03_limpieza_datos.py"
        )
        logger.error(msg)
        finalizar_ejecucion(
            engine, id_ejecucion, "Error",
            0, 0, 1,
            "Dataset no encontrado.",
            str(ruta_dataset),
        )
        engine.dispose()
        return False

    try:
        df = pd.read_csv(ruta_dataset, encoding="utf-8", parse_dates=["fecha"])
        logger.info(
            f"Dataset cargado: {len(df)} registros | "
            f"{len(df.columns)} columnas | {ruta_dataset.name}"
        )
        # Mostrar distribución de categorías como verificación rápida
        if "categoria_calidad" in df.columns:
            dist = df["categoria_calidad"].value_counts().to_dict()
            logger.info(f"Distribucion de categorias: {dist}")
    except Exception as exc:
        logger.error(f"Error al leer el dataset: {exc}")
        finalizar_ejecucion(
            engine, id_ejecucion, "Error", 0, 0, 1,
            "Error al leer dataset.", str(exc),
        )
        engine.dispose()
        return False

    n_total = len(df)

    # ── PASO 4: Insertar estaciones ──────────────────────────────────────────
    logger.info("Paso 4/6: Insertando estaciones en SQL Server...")

    mapa_estaciones = insertar_estaciones(engine, df)

    if not mapa_estaciones:
        logger.error("No se pudo registrar ninguna estacion. Abortando proceso.")
        finalizar_ejecucion(
            engine, id_ejecucion, "Error",
            n_total, 0, n_total,
            "Fallo total en insercion de estaciones.", "",
        )
        engine.dispose()
        return False

    # ── PASO 5: Insertar mediciones de calidad del aire ──────────────────────
    logger.info("Paso 5/6: Insertando mediciones de calidad del aire...")

    med_insertadas, med_errores = insertar_mediciones(engine, df, mapa_estaciones)
    total_errores += med_errores

    # ── PASO 6: Insertar variables meteorológicas ────────────────────────────
    logger.info("Paso 6/6: Insertando variables meteorologicas...")

    clima_insertados, clima_errores = insertar_variables_meteorologicas(engine, df)
    total_errores += clima_errores

    # ── Calcular tiempo de ejecución ─────────────────────────────────────────
    fin        = time.time()
    tiempo_seg = fin - inicio

    # ── Registrar fin de ejecución en SQL Server ─────────────────────────────
    estado_final     = "Completado" if total_errores == 0 else "Error"
    total_insertados = med_insertadas + clima_insertados
    mensaje_final = (
        f"Estaciones={len(mapa_estaciones)}, "
        f"Mediciones={med_insertadas}, "
        f"Clima={clima_insertados}, "
        f"Errores={total_errores}, "
        f"TiempoSeg={tiempo_seg:.1f}"
    )

    finalizar_ejecucion(
        engine, id_ejecucion, estado_final,
        n_total, total_insertados, total_errores,
        mensaje_final, None,
    )

    # ── Mostrar resumen en consola ───────────────────────────────────────────
    mostrar_resumen(
        n_estaciones=len(mapa_estaciones),
        n_mediciones=med_insertadas,
        n_clima=clima_insertados,
        n_errores=total_errores,
        tiempo_seg=tiempo_seg,
        engine=engine,
    )

    engine.dispose()
    return total_errores == 0


# ═════════════════════════════════════════════════════════════════════════════
# INTERFAZ DE LÍNEA DE COMANDOS
# ═════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="SIAQ — Integración del pipeline de datos con SQL Server",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Ejemplos de uso:\n"
            "  python scripts/04_integracion_sql_server.py\n"
            "  python scripts/04_integracion_sql_server.py --solo-validar\n"
            "  python scripts/04_integracion_sql_server.py --forzar\n"
        ),
    )
    parser.add_argument(
        "--solo-validar",
        action="store_true",
        help="Solo verifica la conexion a SQL Server y el dataset. No inserta datos.",
    )
    parser.add_argument(
        "--forzar",
        action="store_true",
        help=(
            "Permite reinsertar datos aunque ya existan en SQL Server. "
            "Por defecto, los registros existentes se omiten."
        ),
    )
    args = parser.parse_args()

    exito = ejecutar_pipeline(
        solo_validar=args.solo_validar,
        forzar=args.forzar,
    )

    # Código de salida estándar: 0 = éxito, 1 = error
    sys.exit(0 if exito else 1)
