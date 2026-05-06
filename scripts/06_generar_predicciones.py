"""
============================================================
SIAQ: Sistema Inteligente de Análisis Predictivo de la
      Calidad del Aire en Quito
============================================================
Script  : 06_generar_predicciones.py
Propósito: Carga el modelo entrenado, genera predicciones de
           calidad del aire sobre el dataset histórico y
           almacena los resultados en SQL Server.
Agente  : ml-engineer
Fase    : Fase 6 — Predicciones y almacenamiento
Autor   : SIAQ Project — ml-engineer
Fecha   : 2026-05-06
============================================================
FLUJO:
    1. Validar modelo (.pkl) y metadata (.json).
    2. Cargar dataset procesado (data/processed/dataset_modelo.csv).
    3. Preparar features según las variables del metadata.
    4. Generar predicciones y confianza (predict_proba si disponible).
    5. Construir DataFrame de resultados con columnas estandarizadas.
    6. Guardar CSV local: data/processed/predicciones_generadas.csv.
    7. Conectar a SQL Server y obtener IdEstacion e IdMetrica.
    8. Deduplicar y registrar en dbo.Predicciones.
    9. Registrar ejecución en dbo.EjecucionesProceso.
   10. Mostrar resumen final en consola.
============================================================
PRE-REQUISITOS:
    1. models/modelo_calidad_aire.pkl generado por script 05.
    2. models/metadata_modelo_calidad_aire.json generado por script 05.
    3. data/processed/dataset_modelo.csv generado por script 03.
    4. SQL Server disponible (opcional — el script funciona sin BD).
============================================================
EJECUCIÓN:
    python scripts/06_generar_predicciones.py
============================================================
"""

import sys
import json
import warnings
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import joblib

# ──────────────────────────────────────────────────────────────
# 0. IMPORTAR CONFIGURACIÓN CENTRAL DEL PROYECTO
# ──────────────────────────────────────────────────────────────

_raiz = Path(__file__).resolve().parent.parent
if str(_raiz) not in sys.path:
    sys.path.insert(0, str(_raiz))

from scripts.configuracion import (
    CONFIG, logger, ORDEN_CATEGORIAS
)

# ──────────────────────────────────────────────────────────────
# 1. CONSTANTES DEL SCRIPT
# ──────────────────────────────────────────────────────────────

warnings.filterwarnings("ignore")

VERSION_SCRIPT  = "1.0.0"
NOMBRE_PROCESO  = "06_generar_predicciones.py"
FASE_PROCESO    = "Fase 6"

# Rutas de archivos del modelo entrenado
RUTA_MODELO   = Path(CONFIG["models"]) / CONFIG["archivo_modelo"]
RUTA_METADATA = Path(CONFIG["models"]) / "metadata_modelo_calidad_aire.json"

# Ruta de salida del CSV de predicciones
RUTA_CSV_PRED = Path(CONFIG["data_processed"]) / "predicciones_generadas.csv"

# Tipo de predicción registrado en SQL Server
TIPO_PREDICCION = "batch"


# ──────────────────────────────────────────────────────────────
# 2. AUDITORÍA EN SQL SERVER (EjecucionesProceso)
#    Mismo patrón que los scripts 04 y 05.
# ──────────────────────────────────────────────────────────────

def _llamar_sp(engine, sql: str, *params):
    """Ejecuta un stored procedure y retorna la primera fila del resultado."""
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
    """Registra el inicio del proceso en EjecucionesProceso."""
    try:
        row = _llamar_sp(
            engine,
            "EXEC dbo.sp_IniciarEjecucionProceso ?, ?, ?, ?",
            NOMBRE_PROCESO, FASE_PROCESO, VERSION_SCRIPT, params_str
        )
        return int(row[0]) if row and row[0] and int(row[0]) > 0 else -1
    except Exception as exc:
        logger.warning(f"No se pudo registrar inicio en EjecucionesProceso: {exc}")
        return -1


def finalizar_ejecucion(engine, id_ejec: int, estado: str,
                        procesados: int, insertados: int,
                        errores: int, mensaje: str, detalle_error=None) -> None:
    """Actualiza el estado final del proceso en EjecucionesProceso."""
    if id_ejec <= 0:
        return
    try:
        _llamar_sp(
            engine,
            "EXEC dbo.sp_FinalizarEjecucionProceso ?, ?, ?, ?, ?, ?, ?",
            id_ejec, estado, procesados, insertados, errores, mensaje, detalle_error
        )
    except Exception as exc:
        logger.warning(f"No se pudo finalizar EjecucionesProceso: {exc}")


# ──────────────────────────────────────────────────────────────
# 3. CARGA DEL MODELO Y METADATA
# ──────────────────────────────────────────────────────────────

def cargar_artefacto_modelo() -> tuple:
    """
    Carga el modelo entrenado (.pkl) y el archivo de metadatos (.json).

    Returns:
        (modelo, imputer, metadata_dict)

    Raises:
        FileNotFoundError: Si el modelo o la metadata no existen.
        ValueError: Si el .pkl no contiene un modelo válido.
    """
    if not RUTA_MODELO.exists():
        raise FileNotFoundError(
            f"Modelo no encontrado: {RUTA_MODELO}\n"
            "Ejecutar primero: python scripts/05_entrenamiento_modelo.py"
        )

    if not RUTA_METADATA.exists():
        raise FileNotFoundError(
            f"Metadata no encontrada: {RUTA_METADATA}\n"
            "Ejecutar primero: python scripts/05_entrenamiento_modelo.py"
        )

    logger.info(f"Cargando modelo: {RUTA_MODELO.name}")
    artefacto = joblib.load(str(RUTA_MODELO))

    # El modelo fue guardado como dict {"modelo": ..., "imputer": ...}
    if isinstance(artefacto, dict):
        modelo  = artefacto.get("modelo")
        imputer = artefacto.get("imputer")
    else:
        # Retrocompatibilidad: el modelo fue guardado directamente (sin dict)
        modelo  = artefacto
        imputer = None

    if modelo is None:
        raise ValueError(
            "El archivo .pkl no contiene un modelo válido. "
            "Regenerar con: python scripts/05_entrenamiento_modelo.py"
        )

    logger.info(f"Cargando metadata: {RUTA_METADATA.name}")
    with open(RUTA_METADATA, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    nombre_modelo = metadata.get("nombre_modelo", "Desconocido")
    accuracy      = metadata.get("accuracy", 0)
    f1            = metadata.get("f1_macro", 0)

    logger.info(f"Modelo cargado    : {nombre_modelo}")
    logger.info(f"Accuracy (test)   : {accuracy:.4f}")
    logger.info(f"F1-score macro    : {f1:.4f}")
    logger.info(f"Variables usadas  : {metadata.get('variables_utilizadas', [])}")

    return modelo, imputer, metadata


# ──────────────────────────────────────────────────────────────
# 4. CARGA DEL DATASET
# ──────────────────────────────────────────────────────────────

def cargar_datos() -> pd.DataFrame:
    """
    Carga el dataset limpio desde data/processed/dataset_modelo.csv.

    Returns:
        DataFrame con los datos del proyecto.

    Raises:
        FileNotFoundError: Si el dataset no existe.
    """
    ruta = Path(CONFIG["data_processed"]) / CONFIG["archivo_dataset_modelo"]

    if not ruta.exists():
        raise FileNotFoundError(
            f"Dataset no encontrado: {ruta}\n"
            "Ejecutar primero: python scripts/03_limpieza_datos.py"
        )

    logger.info(f"Cargando dataset: {ruta.name}")
    df = pd.read_csv(ruta, parse_dates=["fecha"])
    logger.info(f"Dataset cargado: {len(df):,} registros | {df.shape[1]} columnas")

    # Normalizar nombre de columna objetivo si tiene nombre alternativo
    if "categoria_calidad_aire" in df.columns and "categoria_calidad" not in df.columns:
        df = df.rename(columns={"categoria_calidad_aire": "categoria_calidad"})

    return df


# ──────────────────────────────────────────────────────────────
# 5. PREPARACIÓN DE FEATURES PARA PREDICCIÓN
# ──────────────────────────────────────────────────────────────

def preparar_features(df: pd.DataFrame, features_requeridas: list) -> tuple:
    """
    Prepara las features del dataset según las variables usadas por el modelo.
    Deriva 'mes' y 'anio' desde la columna 'fecha' si son requeridas.

    Args:
        df: Dataset completo.
        features_requeridas: Lista de variables del metadata del modelo.

    Returns:
        (X_valido, indices_validos): DataFrame de features y sus índices en df.

    Raises:
        ValueError: Si ninguna feature requerida está disponible en el dataset.
    """
    df = df.copy()

    # Derivar variables temporales si son necesarias
    if "mes" in features_requeridas and "fecha" in df.columns:
        df["mes"]  = df["fecha"].dt.month
    if "anio" in features_requeridas and "fecha" in df.columns:
        df["anio"] = df["fecha"].dt.year

    # Separar features disponibles de las faltantes
    features_disponibles = [f for f in features_requeridas if f in df.columns]
    features_faltantes   = [f for f in features_requeridas if f not in df.columns]

    if features_faltantes:
        logger.warning(f"Features faltantes en el dataset (ignoradas): {features_faltantes}")

    if not features_disponibles:
        raise ValueError(
            "Ninguna feature requerida por el modelo está disponible en el dataset.\n"
            f"Requeridas : {features_requeridas}\n"
            f"Disponibles: {list(df.columns)}"
        )

    logger.info(f"Features preparadas ({len(features_disponibles)}): {features_disponibles}")

    X = df[features_disponibles].copy()

    # Omitir filas completamente nulas (no pueden predicirse)
    mascara_validos = ~X.isnull().all(axis=1)
    n_invalidos     = (~mascara_validos).sum()

    if n_invalidos > 0:
        logger.warning(f"Se omiten {n_invalidos} registros con todas las features nulas.")

    X_valido       = X[mascara_validos]
    indices_validos = X_valido.index

    logger.info(f"Registros válidos para predicción: {len(X_valido):,}")

    return X_valido, indices_validos


# ──────────────────────────────────────────────────────────────
# 6. GENERACIÓN DE PREDICCIONES
# ──────────────────────────────────────────────────────────────

def generar_predicciones(modelo, imputer, X: pd.DataFrame) -> tuple:
    """
    Genera predicciones de categoría y probabilidades de confianza.

    Args:
        modelo  : Modelo scikit-learn (puede ser Pipeline).
        imputer : SimpleImputer entrenado, o None.
        X       : DataFrame con las features.

    Returns:
        (categorias_predichas, confianzas, clases_del_modelo)
        confianzas es None si predict_proba no está disponible.
    """
    # Aplicar imputación con el mismo imputador del entrenamiento
    if imputer is not None:
        logger.info("Aplicando imputación de valores nulos...")
        X_imp = pd.DataFrame(
            imputer.transform(X),
            columns=X.columns,
            index=X.index
        )
    else:
        X_imp = X.copy()

    logger.info(f"Generando predicciones para {len(X_imp):,} registros...")
    categorias_predichas = modelo.predict(X_imp)

    # Intentar obtener probabilidades por clase (confianza de la predicción)
    confianzas = None
    clases     = []

    if hasattr(modelo, "predict_proba"):
        try:
            probas     = modelo.predict_proba(X_imp)
            confianzas = probas.max(axis=1)           # Prob. de la clase predicha
            clases     = list(modelo.classes_) if hasattr(modelo, "classes_") else []
            logger.info(
                f"Confianza promedio  : {confianzas.mean():.4f} "
                f"(min={confianzas.min():.4f} | max={confianzas.max():.4f})"
            )
        except Exception as exc:
            logger.warning(f"predict_proba no pudo calcularse: {exc}")
    else:
        logger.info("El modelo no soporta predict_proba — confianza no disponible.")

    # Log de distribución de categorías predichas
    categorias_unicas, conteos = np.unique(categorias_predichas, return_counts=True)
    logger.info("Distribución de categorías predichas:")
    for cat, cnt in zip(categorias_unicas, conteos):
        logger.info(f"  {cat}: {cnt:,} ({cnt / len(categorias_predichas) * 100:.1f}%)")

    return categorias_predichas, confianzas, clases


# ──────────────────────────────────────────────────────────────
# 7. CONSTRUCCIÓN DEL DATAFRAME DE PREDICCIONES
# ──────────────────────────────────────────────────────────────

def construir_dataframe_predicciones(
    df: pd.DataFrame,
    indices_validos,
    categorias_predichas: np.ndarray,
    confianzas,
    nombre_modelo: str
) -> pd.DataFrame:
    """
    Construye el DataFrame de predicciones con columnas estandarizadas.

    Columnas del resultado:
        fecha, estacion, categoria_real, categoria_predicha,
        confianza_prediccion, modelo_utilizado, fecha_generacion,
        pm25, pm10, temperatura, humedad, velocidad_viento.

    Returns:
        DataFrame de predicciones listo para exportar y cargar en SQL Server.
    """
    df_valido = df.loc[indices_validos].copy()
    df_pred   = pd.DataFrame(index=range(len(df_valido)))

    df_pred["fecha"]     = pd.to_datetime(df_valido["fecha"].values).date
    df_pred["estacion"]  = df_valido["estacion"].values

    # Categoría real si está disponible en el dataset
    if "categoria_calidad" in df_valido.columns:
        df_pred["categoria_real"] = df_valido["categoria_calidad"].values
    else:
        df_pred["categoria_real"] = None

    df_pred["categoria_predicha"]   = categorias_predichas

    if confianzas is not None:
        df_pred["confianza_prediccion"] = np.round(confianzas, 4)
    else:
        df_pred["confianza_prediccion"] = None

    df_pred["modelo_utilizado"]  = nombre_modelo
    df_pred["fecha_generacion"]  = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Variables ambientales y meteorológicas de contexto
    for col in ["pm25", "pm10", "temperatura", "humedad", "velocidad_viento"]:
        df_pred[col] = df_valido[col].values if col in df_valido.columns else None

    logger.info(
        f"DataFrame de predicciones: {len(df_pred):,} filas × {df_pred.shape[1]} columnas"
    )

    return df_pred


# ──────────────────────────────────────────────────────────────
# 8. GUARDAR CSV LOCAL
# ──────────────────────────────────────────────────────────────

def guardar_csv(df_pred: pd.DataFrame) -> str:
    """
    Guarda el DataFrame de predicciones como CSV en data/processed/.

    Returns:
        Ruta absoluta del archivo generado.
    """
    RUTA_CSV_PRED.parent.mkdir(parents=True, exist_ok=True)
    df_pred.to_csv(RUTA_CSV_PRED, index=False, encoding="utf-8-sig")

    logger.info(f"CSV de predicciones guardado: {RUTA_CSV_PRED}")
    logger.info(f"  Registros : {len(df_pred):,}")
    logger.info(f"  Columnas  : {list(df_pred.columns)}")

    return str(RUTA_CSV_PRED)


# ──────────────────────────────────────────────────────────────
# 9. INSERCIÓN EN SQL SERVER
# ──────────────────────────────────────────────────────────────

def _obtener_mapa_estaciones(engine) -> dict:
    """Consulta Estaciones y retorna {NombreEstacion: IdEstacion}."""
    from sqlalchemy import text
    with engine.connect() as conn:
        filas = conn.execute(
            text("SELECT IdEstacion, NombreEstacion FROM dbo.Estaciones")
        ).fetchall()
    return {row[1]: row[0] for row in filas}


def _obtener_id_metrica(engine, nombre_modelo: str):
    """
    Obtiene el IdMetrica del modelo activo con el nombre dado.
    Si no existe, retorna el IdMetrica de cualquier modelo activo.
    """
    from sqlalchemy import text
    try:
        with engine.connect() as conn:
            # Buscar modelo activo con ese nombre exacto
            fila = conn.execute(
                text(
                    "SELECT TOP 1 IdMetrica FROM dbo.MetricasModelo "
                    "WHERE EsModeloActivo = 1 AND Modelo = :nombre "
                    "ORDER BY FechaEntrenamiento DESC"
                ),
                {"nombre": nombre_modelo}
            ).fetchone()

            if fila:
                return int(fila[0])

            # Fallback: cualquier modelo activo
            fila = conn.execute(
                text(
                    "SELECT TOP 1 IdMetrica FROM dbo.MetricasModelo "
                    "WHERE EsModeloActivo = 1 "
                    "ORDER BY FechaEntrenamiento DESC"
                )
            ).fetchone()

            return int(fila[0]) if fila else None
    except Exception as exc:
        logger.warning(f"No se pudo obtener IdMetrica: {exc}")
        return None


def _obtener_predicciones_existentes(engine, nombre_modelo: str) -> set:
    """
    Retorna el conjunto de (FechaPrediccion_str, IdEstacion, ModeloUtilizado)
    ya existentes en dbo.Predicciones para este modelo.
    Usado para evitar insertar duplicados.
    """
    from sqlalchemy import text
    try:
        with engine.connect() as conn:
            filas = conn.execute(
                text(
                    "SELECT CONVERT(NVARCHAR(10), FechaPrediccion, 23), "
                    "       IdEstacion, "
                    "       ModeloUtilizado "
                    "FROM dbo.Predicciones "
                    "WHERE ModeloUtilizado = :modelo"
                ),
                {"modelo": nombre_modelo}
            ).fetchall()
        return {(row[0], int(row[1]), row[2]) for row in filas}
    except Exception as exc:
        logger.warning(f"No se pudo consultar predicciones existentes: {exc}")
        return set()


def insertar_predicciones_sql(
    engine,
    df_pred: pd.DataFrame,
    mapa_estaciones: dict,
    id_metrica,
    version_modelo: str
) -> tuple:
    """
    Inserta las predicciones en dbo.Predicciones evitando duplicados.
    La deduplicación se basa en (FechaPrediccion, IdEstacion, ModeloUtilizado).

    Returns:
        (n_intentadas, n_insertadas, lista_de_advertencias)
    """
    advertencias  = []
    nombre_modelo = df_pred["modelo_utilizado"].iloc[0] if len(df_pred) > 0 else ""

    # Consultar predicciones ya existentes para este modelo
    logger.info("Verificando duplicados en SQL Server...")
    existentes = _obtener_predicciones_existentes(engine, nombre_modelo)
    logger.info(f"  Predicciones existentes para '{nombre_modelo}': {len(existentes):,}")

    filas_insert = []
    n_duplicados = 0

    for _, fila in df_pred.iterrows():
        estacion    = str(fila["estacion"])
        id_estacion = mapa_estaciones.get(estacion)

        # Advertir si la estación no está en SQL Server
        if id_estacion is None:
            msg = f"Estación no encontrada en Estaciones de SQL Server: '{estacion}'"
            if msg not in advertencias:
                advertencias.append(msg)
                logger.warning(msg)
            continue

        fecha_str = str(fila["fecha"])   # "YYYY-MM-DD"
        clave     = (fecha_str, id_estacion, nombre_modelo)

        if clave in existentes:
            n_duplicados += 1
            continue

        # Preparar registro con columnas de la tabla Predicciones
        filas_insert.append({
            "FechaPrediccion":   fila["fecha"],
            "IdEstacion":        id_estacion,
            "CategoriaPredicha": str(fila["categoria_predicha"]),
            "ValorPM25Predicho": (
                float(fila["pm25"])
                if pd.notna(fila.get("pm25")) else None
            ),
            "Probabilidad": (
                float(fila["confianza_prediccion"])
                if pd.notna(fila.get("confianza_prediccion")) else None
            ),
            "ModeloUtilizado": nombre_modelo,
            "VersionModelo":   version_modelo,
            "IdMetrica":       id_metrica,
            "TipoPrediccion":  TIPO_PREDICCION,
            "Validada":        0,
            "CategoriaReal": (
                str(fila["categoria_real"])
                if pd.notna(fila.get("categoria_real")) else None
            ),
        })

    n_intentadas = len(df_pred)

    if n_duplicados > 0:
        logger.info(f"  Omitidos por duplicados: {n_duplicados:,}")

    if not filas_insert:
        logger.info("  No hay registros nuevos para insertar.")
        return n_intentadas, 0, advertencias

    # Insertar bloque completo con pandas to_sql
    logger.info(f"  Insertando {len(filas_insert):,} predicciones nuevas...")
    df_insert = pd.DataFrame(filas_insert)

    try:
        df_insert.to_sql(
            "Predicciones", engine,
            schema="dbo", if_exists="append",
            index=False, chunksize=100
        )
        n_insertadas = len(filas_insert)
        logger.info(f"  Predicciones insertadas correctamente: {n_insertadas:,}")
    except Exception as exc:
        logger.error(f"  Error insertando en SQL Server: {exc}")
        advertencias.append(f"Error SQL Server: {str(exc)[:200]}")
        n_insertadas = 0

    return n_intentadas, n_insertadas, advertencias


# ──────────────────────────────────────────────────────────────
# 10. RESUMEN FINAL EN CONSOLA
# ──────────────────────────────────────────────────────────────

def mostrar_resumen(
    df_pred: pd.DataFrame,
    nombre_modelo: str,
    ruta_csv: str,
    n_intentadas: int,
    n_insertadas: int,
    sql_ok: bool,
    advertencias: list,
    t_seg: float
) -> None:
    """Imprime el resumen final de la ejecución."""
    print()
    print("=" * 64)
    print("  SIAQ - Resumen: Generación de Predicciones")
    print("=" * 64)
    print()
    print(f"  Total registros evaluados    : {len(df_pred):,}")
    print(f"  Total predicciones en CSV    : {len(df_pred):,}")
    print(f"  Modelo utilizado             : {nombre_modelo}")
    print()
    print("  Distribución de categorías predichas:")
    dist = df_pred["categoria_predicha"].value_counts()
    for cat in ORDEN_CATEGORIAS:
        if cat in dist.index:
            pct = dist[cat] / len(df_pred) * 100
            print(f"    {cat:<12}: {dist[cat]:>5,}  ({pct:>5.1f}%)")
    print()

    # Confianza promedio (si el modelo soporta predict_proba)
    if df_pred["confianza_prediccion"].notna().any():
        conf = df_pred["confianza_prediccion"]
        print(
            f"  Confianza promedio           : {conf.mean():.4f}  "
            f"(min={conf.min():.4f} | max={conf.max():.4f})"
        )
        print()

    print(f"  CSV generado en              : {ruta_csv}")
    print()

    if sql_ok:
        print(f"  Predicciones intentadas SQL  : {n_intentadas:,}")
        print(f"  Predicciones insertadas SQL  : {n_insertadas:,}")
        print(f"  Registro SQL Server          : OK")
    else:
        print("  Registro SQL Server          : OMITIDO (sin conexión)")

    if advertencias:
        print()
        print("  Advertencias:")
        for adv in advertencias:
            print(f"    [!] {adv}")

    print()
    print(f"  Tiempo de ejecución          : {t_seg:.1f} segundos")
    print()
    estado = "OK" if ruta_csv and Path(ruta_csv).exists() else "INCOMPLETO"
    print(f"  Estado: {estado}")
    print()
    print("  Siguiente paso:")
    print("    Crear el notebook académico:")
    print("    notebooks/01_analisis_predictivo_calidad_aire.ipynb")
    print("=" * 64)


# ──────────────────────────────────────────────────────────────
# 11. ORQUESTADOR PRINCIPAL
# ──────────────────────────────────────────────────────────────

def ejecutar_pipeline() -> dict:
    """
    Ejecuta el pipeline completo de generación y almacenamiento de predicciones.

    Pasos:
        1. Conectar a SQL Server (opcional — no bloquea si falla).
        2. Registrar inicio en EjecucionesProceso.
        3. Validar y cargar modelo + metadata.
        4. Cargar dataset procesado.
        5. Preparar features según el modelo.
        6. Generar predicciones y confianza.
        7. Construir DataFrame de resultados.
        8. Guardar CSV local.
        9. Insertar en SQL Server (deduplicado).
       10. Finalizar auditoría en EjecucionesProceso.
       11. Mostrar resumen final.

    Returns:
        dict con resumen de la ejecución.
    """
    t_inicio = datetime.now()
    resumen = {
        "n_predicciones":   0,
        "n_insertadas_sql": 0,
        "ruta_csv":         None,
        "nombre_modelo":    None,
        "sql_ok":           False,
        "advertencias":     [],
        "errores":          [],
    }

    logger.info("=" * 60)
    logger.info("SIAQ - Script 06: Generación de predicciones")
    logger.info(f"Fecha    : {t_inicio.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Version  : {VERSION_SCRIPT}")
    logger.info("=" * 60)

    # ── Paso 1: Intentar conexión SQL Server (no bloquea si falla)
    logger.info("Paso 1/9: Conectando a SQL Server...")
    engine       = None
    id_ejecucion = -1
    try:
        from scripts.configuracion import crear_engine
        engine       = crear_engine(validar=True)
        id_ejecucion = iniciar_ejecucion(engine, f"modelo={RUTA_MODELO.name}")
        logger.info(f"Ejecucion registrada | IdEjecucion={id_ejecucion}")
    except Exception as exc:
        logger.warning(f"SQL Server no disponible: {exc}")
        logger.warning("Las predicciones se guardarán solo en CSV local.")

    # ── Paso 2: Cargar modelo y metadata
    logger.info("Paso 2/9: Cargando modelo y metadata...")
    try:
        modelo, imputer, metadata = cargar_artefacto_modelo()
        nombre_modelo   = metadata["nombre_modelo"]
        version_modelo  = metadata.get("version", VERSION_SCRIPT)
        features_modelo = metadata["variables_utilizadas"]
        resumen["nombre_modelo"] = nombre_modelo
    except Exception as exc:
        logger.error(f"Error cargando modelo: {exc}")
        resumen["errores"].append(str(exc))
        if engine and id_ejecucion > 0:
            finalizar_ejecucion(engine, id_ejecucion, "Error", 0, 0, 1, str(exc))
        return resumen

    # ── Paso 3: Cargar dataset
    logger.info("Paso 3/9: Cargando dataset procesado...")
    try:
        df = cargar_datos()
    except Exception as exc:
        logger.error(f"Error cargando dataset: {exc}")
        resumen["errores"].append(str(exc))
        if engine and id_ejecucion > 0:
            finalizar_ejecucion(engine, id_ejecucion, "Error", 0, 0, 1, str(exc))
        return resumen

    # ── Paso 4: Preparar features
    logger.info("Paso 4/9: Preparando features según el modelo...")
    try:
        X, indices_validos = preparar_features(df, features_modelo)
    except Exception as exc:
        logger.error(f"Error preparando features: {exc}")
        resumen["errores"].append(str(exc))
        if engine and id_ejecucion > 0:
            finalizar_ejecucion(engine, id_ejecucion, "Error", len(df), 0, 1, str(exc))
        return resumen

    # ── Paso 5: Generar predicciones
    logger.info("Paso 5/9: Generando predicciones...")
    try:
        categorias_predichas, confianzas, _ = generar_predicciones(
            modelo, imputer, X
        )
    except Exception as exc:
        logger.error(f"Error generando predicciones: {exc}")
        resumen["errores"].append(str(exc))
        if engine and id_ejecucion > 0:
            finalizar_ejecucion(engine, id_ejecucion, "Error", len(df), 0, 1, str(exc))
        return resumen

    # ── Paso 6: Construir DataFrame de predicciones
    logger.info("Paso 6/9: Construyendo DataFrame de predicciones...")
    df_pred = construir_dataframe_predicciones(
        df, indices_validos, categorias_predichas, confianzas, nombre_modelo
    )
    resumen["n_predicciones"] = len(df_pred)

    # ── Paso 7: Guardar CSV local
    logger.info("Paso 7/9: Guardando CSV local...")
    try:
        ruta_csv = guardar_csv(df_pred)
        resumen["ruta_csv"] = ruta_csv
    except Exception as exc:
        logger.error(f"Error guardando CSV: {exc}")
        resumen["errores"].append(str(exc))

    # ── Paso 8: Insertar en SQL Server (si disponible)
    logger.info("Paso 8/9: Insertando predicciones en SQL Server...")
    n_intentadas = 0
    n_insertadas = 0
    advertencias = []

    if engine:
        try:
            mapa_estaciones = _obtener_mapa_estaciones(engine)
            logger.info(f"  Estaciones en SQL Server: {list(mapa_estaciones.keys())}")

            id_metrica = _obtener_id_metrica(engine, nombre_modelo)
            logger.info(f"  IdMetrica del modelo activo: {id_metrica}")

            n_intentadas, n_insertadas, advertencias = insertar_predicciones_sql(
                engine, df_pred, mapa_estaciones, id_metrica, version_modelo
            )
            resumen["n_insertadas_sql"] = n_insertadas
            resumen["sql_ok"]           = True
            resumen["advertencias"]     = advertencias

        except Exception as exc:
            logger.warning(f"Error en inserción SQL Server: {exc}")
            resumen["advertencias"].append(str(exc))
    else:
        adv = "SQL Server no disponible — predicciones guardadas solo en CSV."
        logger.warning(adv)
        resumen["advertencias"].append(adv)

    # ── Paso 9: Finalizar auditoría
    logger.info("Paso 9/9: Finalizando auditoría en EjecucionesProceso...")
    if engine and id_ejecucion > 0:
        estado_final = "Error" if resumen["errores"] else "Completado"
        finalizar_ejecucion(
            engine, id_ejecucion,
            estado_final,
            procesados = len(df),
            insertados = n_insertadas,
            errores    = len(resumen["errores"]) + len(advertencias),
            mensaje    = (
                f"Modelo: {nombre_modelo} | "
                f"Predicciones: {len(df_pred):,} | "
                f"Insertadas SQL: {n_insertadas:,}"
            )
        )
        engine.dispose()

    # ── Resumen final en consola
    t_fin = datetime.now()
    t_seg = (t_fin - t_inicio).total_seconds()

    mostrar_resumen(
        df_pred,
        nombre_modelo,
        resumen.get("ruta_csv", ""),
        n_intentadas,
        n_insertadas,
        resumen["sql_ok"],
        resumen["advertencias"],
        t_seg
    )

    return resumen


# ──────────────────────────────────────────────────────────────
# 12. PUNTO DE ENTRADA
# ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    resultado = ejecutar_pipeline()
    hay_error = bool(resultado.get("errores")) or resultado.get("ruta_csv") is None
    sys.exit(1 if hay_error else 0)
