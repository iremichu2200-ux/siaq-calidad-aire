"""
============================================================
SIAQ: Sistema Inteligente de Análisis Predictivo de la
      Calidad del Aire en Quito
============================================================
Script  : 03_limpieza_datos.py
Propósito: Limpieza, transformación e integración de los
           datos de calidad del aire y variables meteorológicas.
           Produce los datasets limpios listos para análisis
           y entrenamiento del modelo predictivo.
Autor   : SIAQ Project — data-engineer
Fecha   : 2026-05-05
============================================================
OUTPUTS:
  data/processed/calidad_aire_limpio.csv   — Solo datos de aire limpios
  data/processed/dataset_modelo.csv        — Dataset integrado para ML
============================================================
EJECUCIÓN:
    python scripts/03_limpieza_datos.py
    python scripts/03_limpieza_datos.py --solo-ejemplo
    python scripts/03_limpieza_datos.py --verbose
============================================================
"""

import sys
import argparse
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scripts.configuracion import (
    CONFIG, logger, crear_directorios,
    CONTAMINANTES, VARIABLES_CLIMA, COLUMNAS_AIRE, COLUMNAS_CLIMA,
    FEATURES_MODELO, TARGET_MODELO, clasificar_calidad_aire,
    ORDEN_CATEGORIAS,
)
from scripts.recoleccion_datos import leer_datos_aire, leer_datos_clima

warnings.filterwarnings("ignore")


# ═══════════════════════════════════════════════════════════════
# CLASE DE REPORTE DE LIMPIEZA
#   Acumula estadísticas de cada transformación para mostrarlas
#   al final del proceso.
# ═══════════════════════════════════════════════════════════════

class ReporteLimpieza:
    """Acumula métricas del proceso de limpieza para trazabilidad."""

    def __init__(self, nombre: str):
        self.nombre = nombre
        self.pasos = []
        self.filas_inicial = 0
        self.filas_final = 0

    def registrar(self, paso: str, detalle: str, filas_antes: int, filas_despues: int):
        eliminadas = filas_antes - filas_despues
        self.pasos.append({
            "paso": paso,
            "detalle": detalle,
            "filas_antes": filas_antes,
            "filas_despues": filas_despues,
            "eliminadas": eliminadas,
        })

    def mostrar(self):
        sep = "─" * 60
        print(f"\n{sep}")
        print(f"  REPORTE DE LIMPIEZA — {self.nombre}")
        print(sep)
        print(f"  Filas iniciales : {self.filas_inicial:,}")
        print(f"  Filas finales   : {self.filas_final:,}")
        print(f"  Diferencia      : {self.filas_inicial - self.filas_final:,}")
        print()
        for paso in self.pasos:
            marca = "→" if paso["eliminadas"] == 0 else "✗"
            print(
                f"  {marca} {paso['paso']:<30} "
                f"eliminadas={paso['eliminadas']:>5} | "
                f"{paso['detalle']}"
            )
        print(sep)


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 1: LIMPIEZA DE DATOS DE CALIDAD DEL AIRE
# ═══════════════════════════════════════════════════════════════

def limpiar_datos_aire(df_raw: pd.DataFrame, verbose: bool = False) -> pd.DataFrame:
    """
    Limpia y transforma el dataset de calidad del aire.

    Pasos aplicados:
      1. Copia defensiva del DataFrame (nunca modifica el original)
      2. Normaliza nombres de columnas
      3. Convierte y valida fechas
      4. Elimina duplicados por (fecha, estacion)
      5. Convierte contaminantes a numérico
      6. Elimina valores negativos en contaminantes (físicamente imposibles)
      7. Imputa valores nulos en contaminantes con mediana por estación
      8. Normaliza texto de columna estacion y ciudad
      9. Agrega columna ciudad si no existe

    Args:
        df_raw: DataFrame crudo de calidad del aire.
        verbose: Si True, imprime estadísticas detalladas.

    Returns:
        DataFrame limpio con columnas estandarizadas.
    """
    reporte = ReporteLimpieza("CALIDAD DEL AIRE")
    df = df_raw.copy()
    reporte.filas_inicial = len(df)

    # ── PASO 1: Normalizar nombres de columnas
    df.columns = [c.lower().strip() for c in df.columns]

    # ── PASO 2: Verificar columnas mínimas requeridas
    columnas_requeridas = ["fecha", "pm25"]
    faltantes = [c for c in columnas_requeridas if c not in df.columns]
    if faltantes:
        raise ValueError(
            f"Columnas requeridas no encontradas: {faltantes}. "
            f"Columnas disponibles: {list(df.columns)}"
        )

    # ── PASO 3: Convertir fechas
    antes = len(df)
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce").dt.date
    nulos_fecha = df["fecha"].isnull().sum()
    df = df.dropna(subset=["fecha"])
    reporte.registrar(
        "Conversión de fechas",
        f"{nulos_fecha} fechas inválidas eliminadas",
        antes, len(df),
    )

    # ── PASO 4: Eliminar duplicados exactos
    antes = len(df)
    df = df.drop_duplicates()
    reporte.registrar("Duplicados exactos", "", antes, len(df))

    # ── PASO 5: Eliminar duplicados por (fecha, estacion) si existe estacion
    if "estacion" in df.columns:
        antes = len(df)
        df = df.drop_duplicates(subset=["fecha", "estacion"], keep="first")
        reporte.registrar(
            "Duplicados (fecha, estacion)",
            f"{antes - len(df)} duplicados por clave",
            antes, len(df),
        )

    # ── PASO 6: Convertir contaminantes a numérico
    for col in CONTAMINANTES:
        if col in df.columns:
            # Reemplazar comas por puntos en valores numéricos
            if df[col].dtype == object:
                df[col] = df[col].astype(str).str.replace(",", ".").str.strip()
            df[col] = pd.to_numeric(df[col], errors="coerce")

    # ── PASO 7: Eliminar filas con PM25 negativo o extremadamente alto (outliers)
    # PM25 > 500 es extremadamente raro y probablemente error de medición
    antes = len(df)
    df = df[df["pm25"].isna() | ((df["pm25"] >= 0) & (df["pm25"] <= 500))]
    reporte.registrar(
        "PM25 fuera de rango",
        "Eliminados PM25 < 0 o > 500 µg/m³",
        antes, len(df),
    )

    # Lo mismo para PM10
    if "pm10" in df.columns:
        antes = len(df)
        df = df[df["pm10"].isna() | ((df["pm10"] >= 0) & (df["pm10"] <= 1000))]
        reporte.registrar("PM10 fuera de rango", "PM10 < 0 o > 1000", antes, len(df))

    # ── PASO 8: Imputar nulos en contaminantes con mediana
    # Estrategia: mediana por estación (si existe) o mediana global
    cols_para_imputar = [c for c in CONTAMINANTES if c in df.columns]

    for col in cols_para_imputar:
        nulos = df[col].isnull().sum()
        if nulos == 0:
            continue

        if "estacion" in df.columns:
            # Imputar con mediana de la misma estación (más preciso)
            mediana_por_estacion = df.groupby("estacion")[col].transform("median")
            df[col] = df[col].fillna(mediana_por_estacion)

        # Si todavía hay nulos (estaciones sin datos suficientes), usar mediana global
        nulos_restantes = df[col].isnull().sum()
        if nulos_restantes > 0:
            mediana_global = df[col].median()
            df[col] = df[col].fillna(mediana_global)

        if verbose:
            logger.info(f"  Imputados {nulos} nulos en '{col}' con mediana")

    # ── PASO 9: Eliminar filas donde PM25 sigue siendo nulo después de imputación
    antes = len(df)
    df = df.dropna(subset=["pm25"])
    reporte.registrar(
        "Nulos en PM25 post-imputación",
        "Filas sin PM25 después de imputar",
        antes, len(df),
    )

    # ── PASO 10: Normalizar texto en estacion y ciudad
    if "estacion" in df.columns:
        df["estacion"] = df["estacion"].astype(str).str.strip().str.title()
    if "ciudad" in df.columns:
        df["ciudad"] = df["ciudad"].astype(str).str.strip().str.title()
    else:
        df["ciudad"] = "Quito"

    # ── PASO 11: Redondear contaminantes a 4 decimales
    for col in cols_para_imputar:
        df[col] = df[col].round(4)

    # ── PASO 12: Ordenar por fecha y estación
    orden = ["fecha", "estacion"] if "estacion" in df.columns else ["fecha"]
    df = df.sort_values(orden).reset_index(drop=True)

    reporte.filas_final = len(df)
    if verbose:
        reporte.mostrar()

    logger.info(
        f"Limpieza aire completada: {reporte.filas_inicial} → "
        f"{reporte.filas_final} filas "
        f"({reporte.filas_inicial - reporte.filas_final} eliminadas)"
    )
    return df


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 2: LIMPIEZA DE DATOS METEOROLÓGICOS
# ═══════════════════════════════════════════════════════════════

def limpiar_datos_clima(df_raw: pd.DataFrame, verbose: bool = False) -> pd.DataFrame:
    """
    Limpia y transforma el dataset de variables meteorológicas.

    Pasos aplicados:
      1. Copia defensiva
      2. Normaliza nombres de columnas
      3. Convierte fechas
      4. Elimina duplicados por (fecha, ciudad)
      5. Convierte variables a numérico
      6. Valida rangos físicos (humedad 0-100, temperatura < 60°C, etc.)
      7. Imputa nulos con mediana mensual o global
      8. Redondea a 4 decimales

    Args:
        df_raw: DataFrame crudo de variables meteorológicas.
        verbose: Si True, imprime estadísticas detalladas.

    Returns:
        DataFrame limpio.
    """
    reporte = ReporteLimpieza("VARIABLES METEOROLÓGICAS")
    df = df_raw.copy()
    reporte.filas_inicial = len(df)

    df.columns = [c.lower().strip() for c in df.columns]

    # ── Verificar columnas mínimas
    if "fecha" not in df.columns:
        raise ValueError("Columna 'fecha' no encontrada en datos meteorológicos.")

    # ── Convertir fechas
    antes = len(df)
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce").dt.date
    df = df.dropna(subset=["fecha"])
    reporte.registrar("Fechas inválidas", "", antes, len(df))

    # ── Agregar ciudad si no existe
    if "ciudad" not in df.columns:
        df["ciudad"] = "Quito"

    # ── Eliminar duplicados por (fecha, ciudad)
    antes = len(df)
    df = df.drop_duplicates(subset=["fecha", "ciudad"], keep="first")
    reporte.registrar("Duplicados (fecha, ciudad)", "", antes, len(df))

    # ── Convertir variables meteorológicas a numérico
    cols_meteo = [c for c in VARIABLES_CLIMA if c in df.columns]
    for col in cols_meteo:
        if df[col].dtype == object:
            df[col] = df[col].astype(str).str.replace(",", ".").str.strip()
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # ── Validar rangos físicos
    rangos = {
        "temperatura":      (-20, 50),     # Quito: nunca bajo -5 ni sobre 35
        "temperatura_max":  (-20, 55),
        "temperatura_min":  (-25, 45),
        "humedad":          (0, 100),       # Porcentaje
        "velocidad_viento": (0, 50),        # m/s: 50 sería huracán, límite conservador
        "precipitacion":    (0, 300),       # mm/día: 300 es torrencial extremo
        "radiacion_solar":  (0, 1400),      # W/m²: máximo físico ~1361 (ctes solar)
    }
    for col, (minimo, maximo) in rangos.items():
        if col in df.columns:
            mask_invalido = (df[col] < minimo) | (df[col] > maximo)
            n_invalidos = mask_invalido.sum()
            if n_invalidos > 0:
                df.loc[mask_invalido, col] = np.nan
                if verbose:
                    logger.info(f"  {col}: {n_invalidos} valores fuera de rango → NaN")

    # ── Imputar nulos con mediana mensual
    df["_mes"] = pd.to_datetime(df["fecha"].astype(str)).dt.month

    for col in cols_meteo:
        nulos = df[col].isnull().sum()
        if nulos == 0:
            continue
        mediana_mensual = df.groupby("_mes")[col].transform("median")
        df[col] = df[col].fillna(mediana_mensual)
        nulos_restantes = df[col].isnull().sum()
        if nulos_restantes > 0:
            df[col] = df[col].fillna(df[col].median())
        if verbose and nulos > 0:
            logger.info(f"  Imputados {nulos} nulos en '{col}'")

    df = df.drop(columns=["_mes"])

    # ── Redondear
    for col in cols_meteo:
        df[col] = df[col].round(4)

    df = df.sort_values(["fecha", "ciudad"]).reset_index(drop=True)

    reporte.filas_final = len(df)
    if verbose:
        reporte.mostrar()

    logger.info(
        f"Limpieza clima completada: {reporte.filas_inicial} → "
        f"{reporte.filas_final} filas"
    )
    return df


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 3: INTEGRACIÓN Y VARIABLE OBJETIVO
# ═══════════════════════════════════════════════════════════════

def integrar_datasets(
    df_aire: pd.DataFrame,
    df_clima: pd.DataFrame,
) -> pd.DataFrame:
    """
    Une los datos de calidad del aire con variables meteorológicas
    usando un LEFT JOIN por (fecha, ciudad).

    Args:
        df_aire: DataFrame limpio de calidad del aire.
        df_clima: DataFrame limpio de variables meteorológicas.

    Returns:
        DataFrame integrado con todas las variables.
    """
    # Asegurar tipos de fecha consistentes para el join
    df_aire["fecha"]  = pd.to_datetime(df_aire["fecha"].astype(str)).dt.date
    df_clima["fecha"] = pd.to_datetime(df_clima["fecha"].astype(str)).dt.date

    # Columnas de clima disponibles (excluir 'ciudad' que ya está en aire)
    cols_clima = [c for c in df_clima.columns if c not in ["ciudad"]]
    df_clima_join = df_clima[["fecha", "ciudad"] + [c for c in cols_clima if c != "fecha"]].copy()

    # LEFT JOIN: mantener todas las mediciones de calidad del aire
    # y agregar datos de clima cuando existan
    df_integrado = df_aire.merge(
        df_clima_join,
        on=["fecha", "ciudad"],
        how="left",
    )

    # Estadísticas del join
    n_total = len(df_integrado)
    cols_clima_en_resultado = [c for c in VARIABLES_CLIMA if c in df_integrado.columns]
    n_con_clima = df_integrado[cols_clima_en_resultado[0]].notna().sum() if cols_clima_en_resultado else 0
    cobertura = n_con_clima / n_total * 100 if n_total > 0 else 0

    logger.info(
        f"Dataset integrado: {n_total} filas | "
        f"Cobertura climática: {cobertura:.1f}% ({n_con_clima}/{n_total})"
    )

    # Imputar variables climáticas faltantes tras el join (estaciones sin cobertura)
    for col in cols_clima_en_resultado:
        nulos = df_integrado[col].isnull().sum()
        if nulos > 0:
            mediana = df_integrado[col].median()
            df_integrado[col] = df_integrado[col].fillna(mediana)
            logger.info(f"  Post-join: {nulos} nulos en '{col}' imputados con mediana")

    return df_integrado


def agregar_variable_objetivo(df: pd.DataFrame) -> pd.DataFrame:
    """
    Agrega la variable objetivo 'categoria_calidad' al dataset.
    Basada en los umbrales EPA de PM2.5 (µg/m³).

    Categorías:
        Buena     : PM2.5 ≤ 12.0
        Moderada  : 12.1 – 35.4
        Mala      : 35.5 – 55.4
        Muy mala  : 55.5 – 150.4
        Peligrosa : > 150.4

    Args:
        df: DataFrame con columna 'pm25'.

    Returns:
        DataFrame con columna 'categoria_calidad' agregada.
    """
    df = df.copy()
    df[TARGET_MODELO] = df["pm25"].apply(clasificar_calidad_aire)

    # Eliminar filas donde no se pudo categorizar (PM25 inválido)
    antes = len(df)
    df = df.dropna(subset=[TARGET_MODELO])
    eliminadas = antes - len(df)
    if eliminadas > 0:
        logger.info(f"Filas sin categoría válida eliminadas: {eliminadas}")

    # Convertir a categoría ordenada de Pandas
    df[TARGET_MODELO] = pd.Categorical(
        df[TARGET_MODELO],
        categories=ORDEN_CATEGORIAS,
        ordered=True,
    )

    # Reporte de distribución de la variable objetivo
    distribucion = df[TARGET_MODELO].value_counts().sort_index()
    logger.info("Distribución de variable objetivo 'categoria_calidad':")
    for cat, count in distribucion.items():
        pct = count / len(df) * 100
        logger.info(f"  {cat:<12}: {count:>5} ({pct:.1f}%)")

    return df


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 4: VALIDACIÓN FINAL DEL DATASET
# ═══════════════════════════════════════════════════════════════

def validar_dataset_modelo(df: pd.DataFrame) -> bool:
    """
    Valida que el dataset final cumple los criterios de calidad
    mínimos para ser usado en el entrenamiento del modelo.

    Args:
        df: Dataset integrado y con variable objetivo.

    Returns:
        True si el dataset es válido, False en caso contrario.
    """
    errores = []
    advertencias = []

    # ── Verificar que las features del modelo estén presentes
    features_faltantes = [f for f in FEATURES_MODELO if f not in df.columns]
    if features_faltantes:
        advertencias.append(
            f"Features faltantes (pueden ser imputadas): {features_faltantes}"
        )

    # ── Verificar variable objetivo
    if TARGET_MODELO not in df.columns:
        errores.append(f"Columna objetivo '{TARGET_MODELO}' no encontrada.")
    else:
        categorias_presentes = set(df[TARGET_MODELO].astype(str).unique())
        categorias_validas = set(ORDEN_CATEGORIAS)
        categorias_invalidas = categorias_presentes - categorias_validas
        if categorias_invalidas:
            errores.append(f"Categorías inválidas en objetivo: {categorias_invalidas}")

    # ── Verificar que no haya nulos en columnas críticas
    columnas_criticas = ["fecha", "pm25", TARGET_MODELO]
    for col in columnas_criticas:
        if col in df.columns:
            nulos = df[col].isnull().sum()
            if nulos > 0:
                errores.append(f"Nulos en columna crítica '{col}': {nulos}")

    # ── Verificar tamaño mínimo del dataset
    if len(df) < 50:
        errores.append(
            f"Dataset muy pequeño: {len(df)} registros (mínimo recomendado: 50)"
        )
    elif len(df) < 200:
        advertencias.append(
            f"Dataset pequeño: {len(df)} registros. "
            "Se recomienda al menos 200 para resultados confiables."
        )

    # ── Verificar variedad de categorías
    if TARGET_MODELO in df.columns:
        n_categorias = df[TARGET_MODELO].nunique()
        if n_categorias < 2:
            errores.append(
                f"Solo {n_categorias} categoría única en objetivo. "
                "Revisar distribución de PM2.5."
            )

    # ── Mostrar resultados
    if advertencias:
        for adv in advertencias:
            logger.warning(f"ADVERTENCIA: {adv}")

    if errores:
        for err in errores:
            logger.error(f"ERROR VALIDACIÓN: {err}")
        return False

    logger.info(f"Validación del dataset: APROBADA ({len(df)} registros)")
    return True


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 5: EXPORTACIÓN
# ═══════════════════════════════════════════════════════════════

def exportar_datasets(
    df_aire_limpio: pd.DataFrame,
    df_modelo: pd.DataFrame,
) -> tuple[Path, Path]:
    """
    Exporta los datasets procesados a data/processed/.

    Args:
        df_aire_limpio: Dataset de calidad del aire limpio.
        df_modelo: Dataset integrado con variable objetivo para ML.

    Returns:
        Tuple con las rutas de los archivos exportados.
    """
    crear_directorios()

    ruta_limpio  = CONFIG["data_processed"] / CONFIG["archivo_aire_limpio"]
    ruta_modelo  = CONFIG["data_processed"] / CONFIG["archivo_dataset_modelo"]

    # Convertir fecha a string antes de exportar para consistencia
    df_aire_limpio_export = df_aire_limpio.copy()
    df_aire_limpio_export["fecha"] = df_aire_limpio_export["fecha"].astype(str)

    df_modelo_export = df_modelo.copy()
    df_modelo_export["fecha"] = df_modelo_export["fecha"].astype(str)
    # Convertir columna categórica a string para serialización
    if TARGET_MODELO in df_modelo_export.columns:
        df_modelo_export[TARGET_MODELO] = df_modelo_export[TARGET_MODELO].astype(str)

    df_aire_limpio_export.to_csv(ruta_limpio,  index=False, encoding="utf-8")
    df_modelo_export.to_csv(ruta_modelo,        index=False, encoding="utf-8")

    logger.info(f"Exportado: {ruta_limpio}  ({len(df_aire_limpio):,} filas)")
    logger.info(f"Exportado: {ruta_modelo}   ({len(df_modelo):,} filas)")

    return ruta_limpio, ruta_modelo


# ═══════════════════════════════════════════════════════════════
# SECCIÓN 6: PIPELINE COMPLETO Y EJECUCIÓN DIRECTA
# ═══════════════════════════════════════════════════════════════

def ejecutar_pipeline_limpieza(
    solo_ejemplo: bool = False,
    usar_api: bool = False,
    verbose: bool = False,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Ejecuta el pipeline completo de limpieza e integración.

    Returns:
        Tuple (df_aire_limpio, df_dataset_modelo).
    """
    crear_directorios()
    logger.info("=" * 55)
    logger.info("SIAQ — Pipeline de Limpieza de Datos")
    logger.info("=" * 55)

    # ── PASO 1: Cargar datos crudos
    logger.info("Paso 1/5: Cargando datos...")
    df_aire_raw = leer_datos_aire(solo_ejemplo=solo_ejemplo, usar_api=usar_api)

    if usar_api and df_aire_raw.attrs.get("fuente_api") and len(df_aire_raw) < 50:
        logger.warning(
            "La API entrego menos de 50 registros de aire. "
            "Se usara el dataset local para mantener entrenamiento reproducible."
        )
        df_aire_raw = leer_datos_aire(solo_ejemplo=solo_ejemplo, usar_api=False)

    # Si la API de aire no entrega datos, se mantiene clima local para conservar
    # fechas compatibles con el dataset historico de respaldo.
    usar_api_clima = usar_api and bool(df_aire_raw.attrs.get("fuente_api"))
    df_clima_raw = leer_datos_clima(
        solo_ejemplo=solo_ejemplo,
        usar_api=usar_api_clima,
    )

    # ── PASO 2: Limpiar datos de calidad del aire
    logger.info("Paso 2/5: Limpiando datos de calidad del aire...")
    df_aire_limpio = limpiar_datos_aire(df_aire_raw, verbose=verbose)

    # ── PASO 3: Limpiar datos meteorológicos
    logger.info("Paso 3/5: Limpiando variables meteorológicas...")
    df_clima_limpio = limpiar_datos_clima(df_clima_raw, verbose=verbose)

    # ── PASO 4: Integrar datasets y crear variable objetivo
    logger.info("Paso 4/5: Integrando datasets y creando variable objetivo...")
    df_integrado = integrar_datasets(df_aire_limpio, df_clima_limpio)
    df_modelo    = agregar_variable_objetivo(df_integrado)

    # ── PASO 5: Validar y exportar
    logger.info("Paso 5/5: Validando y exportando...")
    es_valido = validar_dataset_modelo(df_modelo)

    if not es_valido:
        logger.warning(
            "El dataset no pasó todas las validaciones. "
            "Revisar los errores antes de continuar con el entrenamiento."
        )

    exportar_datasets(df_aire_limpio, df_modelo)

    # ── Resumen final
    logger.info("─" * 55)
    logger.info("Pipeline de limpieza completado.")
    logger.info(f"  calidad_aire_limpio.csv : {len(df_aire_limpio):,} filas")
    logger.info(f"  dataset_modelo.csv      : {len(df_modelo):,} filas")
    if TARGET_MODELO in df_modelo.columns:
        dist = df_modelo[TARGET_MODELO].value_counts()
        logger.info(f"  Distribución objetivo   : {dict(dist)}")
    logger.info("─" * 55)

    return df_aire_limpio, df_modelo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="SIAQ — Limpieza e integración de datos"
    )
    parser.add_argument(
        "--solo-ejemplo",
        action="store_true",
        help="Usar dataset de ejemplo en lugar de datos reales",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Mostrar reportes detallados de cada paso de limpieza",
    )
    parser.add_argument(
        "--usar-api",
        action="store_true",
        help="Intentar usar APIs externas antes del fallback local",
    )
    args = parser.parse_args()
    ejecutar_pipeline_limpieza(
        solo_ejemplo=args.solo_ejemplo,
        usar_api=args.usar_api,
        verbose=args.verbose,
    )
