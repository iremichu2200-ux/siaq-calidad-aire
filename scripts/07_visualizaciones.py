"""
============================================================
SIAQ: Sistema Inteligente de Análisis Predictivo de la
      Calidad del Aire en Quito
============================================================
Script  : 07_visualizaciones.py
Propósito: Análisis exploratorio de datos. Lee el dataset
           limpio, genera 10 visualizaciones profesionales y
           las guarda en reports/img/ como archivos PNG.
Agentes : data-engineer + notebook-author
Fase    : Fase 4 — Análisis exploratorio y visualizaciones
Autor   : SIAQ Project — data-engineer
Fecha   : 2026-05-05
============================================================
REQUISITOS:
    pip install pandas numpy matplotlib seaborn
USO:
    python scripts/07_visualizaciones.py
SALIDA (en reports/img/):
    evolucion_pm25.png
    evolucion_pm10.png
    promedio_pm25_estacion.png
    promedio_pm10_estacion.png
    promedio_mensual_pm25.png
    promedio_mensual_pm10.png
    relacion_temperatura_pm25.png
    relacion_viento_pm25.png
    matriz_correlacion.png
    distribucion_categoria_calidad_aire.png
============================================================
"""

import sys
import warnings
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns

# ──────────────────────────────────────────────────────────────
# 0. IMPORTAR CONFIGURACIÓN CENTRAL DEL PROYECTO
#    La raíz del proyecto se agrega al sys.path para que
#    "from scripts.configuracion import ..." funcione al ejecutar
#    este script desde cualquier directorio.
# ──────────────────────────────────────────────────────────────

_raiz = Path(__file__).resolve().parent.parent
if str(_raiz) not in sys.path:
    sys.path.insert(0, str(_raiz))

from scripts.configuracion import CONFIG, logger, ORDEN_CATEGORIAS

# ──────────────────────────────────────────────────────────────
# 1. CONSTANTES DE ESTILO
#    Centralizar aquí los colores y tamaños garantiza un aspecto
#    visual coherente en todos los gráficos del informe.
# ──────────────────────────────────────────────────────────────

warnings.filterwarnings("ignore")

# Estilo base de matplotlib (compatible con seaborn moderno y clásico)
try:
    plt.style.use("seaborn-v0_8-whitegrid")
except OSError:
    plt.style.use("seaborn-whitegrid")

# Paleta de colores por categoría de calidad del aire
# Orden: Buena (verde) → Moderada (amarillo) → Mala (naranja)
#        → Muy mala (rojo) → Peligrosa (morado)
PALETA_CATEGORIAS = {
    "Buena":     "#2ECC71",
    "Moderada":  "#F1C40F",
    "Mala":      "#E67E22",
    "Muy mala":  "#E74C3C",
    "Peligrosa": "#8E44AD",
}

COLOR_PM25  = "#1976D2"   # Azul oscuro — PM2.5
COLOR_PM10  = "#F57C00"   # Naranja     — PM10

# Tamaños estándar de figura
FIGSIZE_ANCHA = (13, 5)
FIGSIZE_MEDIA = (10, 6)
FIGSIZE_CUAD  = (11, 9)

DPI = 150   # Resolución de las imágenes guardadas


# ──────────────────────────────────────────────────────────────
# 2. CARGA DE DATOS
# ──────────────────────────────────────────────────────────────

def cargar_datos() -> pd.DataFrame:
    """
    Carga el dataset limpio desde data/processed/dataset_modelo.csv.
    Si no existe, intenta usar el dataset de ejemplo como alternativa.

    Returns:
        DataFrame con los datos del proyecto listos para visualizar.

    Raises:
        FileNotFoundError: Si ningún archivo de datos está disponible.
        ValueError: Si el archivo no tiene las columnas mínimas requeridas.
    """
    ruta = CONFIG["data_processed"] / CONFIG["archivo_dataset_modelo"]

    # Intentar alternativa si el principal no existe
    if not ruta.exists():
        ruta_alt = CONFIG["data_sample"] / CONFIG["archivo_sample_aire"]
        logger.warning(
            f"dataset_modelo.csv no encontrado. Buscando: {ruta_alt.name}"
        )
        if ruta_alt.exists():
            ruta = ruta_alt
        else:
            raise FileNotFoundError(
                f"No se encontró el dataset en:\n  {ruta}\n"
                "Ejecutar primero: python scripts/03_limpieza_datos.py"
            )

    logger.info(f"Cargando datos desde: {ruta.name}")
    df = pd.read_csv(ruta, parse_dates=["fecha"])

    # Validar columnas obligatorias mínimas
    requeridas = [
        "fecha", "estacion", "pm25", "pm10",
        "temperatura", "velocidad_viento", "categoria_calidad",
    ]
    faltantes = [c for c in requeridas if c not in df.columns]
    if faltantes:
        raise ValueError(f"Columnas faltantes en el dataset: {faltantes}")

    # Convertir categoria_calidad a Categorical ordenado para ordenar automáticamente
    cats_presentes = [c for c in ORDEN_CATEGORIAS if c in df["categoria_calidad"].unique()]
    df["categoria_calidad"] = pd.Categorical(
        df["categoria_calidad"], categories=cats_presentes, ordered=True
    )

    logger.info(
        f"Dataset cargado: {len(df):,} registros | {df.shape[1]} columnas"
    )
    logger.info(
        f"Periodo: {df['fecha'].min().date()} -> {df['fecha'].max().date()}"
    )
    logger.info(f"Estaciones: {sorted(df['estacion'].unique())}")

    return df


# ──────────────────────────────────────────────────────────────
# 3. DIRECTORIO DE SALIDA
# ──────────────────────────────────────────────────────────────

def preparar_directorio_salida() -> Path:
    """
    Crea reports/img/ si no existe y retorna la ruta como Path.
    Si ya existe, no hace nada (idempotente).
    """
    ruta_img = Path(CONFIG["reports_img"])
    ruta_img.mkdir(parents=True, exist_ok=True)
    logger.info(f"Directorio de imagenes: {ruta_img}")
    return ruta_img


# ──────────────────────────────────────────────────────────────
# 4. VISUALIZACIÓN 1 — Evolución temporal de PM2.5
# ──────────────────────────────────────────────────────────────

def grafico_evolucion_pm25(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Gráfico de línea con el promedio diario de PM2.5 de todas las
    estaciones. Incluye líneas de referencia para los umbrales
    de calidad del aire según la escala EPA.
    """
    # Calcular promedio diario de todas las estaciones
    serie = df.groupby("fecha")["pm25"].mean()

    fig, ax = plt.subplots(figsize=FIGSIZE_ANCHA)
    ax.plot(
        serie.index, serie.values,
        linewidth=1.5, color=COLOR_PM25, alpha=0.85, label="Promedio diario PM2.5"
    )
    # Área sombreada bajo la curva para mejorar la lectura visual
    ax.fill_between(serie.index, serie.values, alpha=0.12, color=COLOR_PM25)

    # Líneas de umbral EPA
    ax.axhline(
        12.0, color="#2ECC71", linestyle="--", linewidth=1.2,
        label="Límite Buena (12 µg/m³)"
    )
    ax.axhline(
        35.4, color="#F1C40F", linestyle="--", linewidth=1.2,
        label="Límite Moderada (35.4 µg/m³)"
    )
    ax.axhline(
        55.4, color="#E74C3C", linestyle="--", linewidth=1.2,
        label="Límite Mala (55.4 µg/m³)"
    )

    ax.set_title(
        "Evolución Temporal del PM2.5 — Promedio de Todas las Estaciones",
        fontsize=14, fontweight="bold", pad=12
    )
    ax.set_xlabel("Fecha", fontsize=11)
    ax.set_ylabel("PM2.5 (µg/m³)", fontsize=11)
    ax.legend(fontsize=9, loc="upper right")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    ruta_salida = ruta_img / "evolucion_pm25.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [1/10] evolucion_pm25.png guardado")


# ──────────────────────────────────────────────────────────────
# 5. VISUALIZACIÓN 2 — Evolución temporal de PM10
# ──────────────────────────────────────────────────────────────

def grafico_evolucion_pm10(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Gráfico de línea con el promedio diario de PM10 de todas las
    estaciones. Incluye la guía de la OMS (2021) como referencia.
    """
    serie = df.groupby("fecha")["pm10"].mean()

    fig, ax = plt.subplots(figsize=FIGSIZE_ANCHA)
    ax.plot(
        serie.index, serie.values,
        linewidth=1.5, color=COLOR_PM10, alpha=0.85, label="Promedio diario PM10"
    )
    ax.fill_between(serie.index, serie.values, alpha=0.12, color=COLOR_PM10)

    # Guía OMS 2021 para PM10: 45 µg/m³ como media anual
    ax.axhline(
        45.0, color="#9B59B6", linestyle="--", linewidth=1.2,
        label="Guía OMS PM10 (45 µg/m³)"
    )

    ax.set_title(
        "Evolución Temporal del PM10 — Promedio de Todas las Estaciones",
        fontsize=14, fontweight="bold", pad=12
    )
    ax.set_xlabel("Fecha", fontsize=11)
    ax.set_ylabel("PM10 (µg/m³)", fontsize=11)
    ax.legend(fontsize=9, loc="upper right")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    ruta_salida = ruta_img / "evolucion_pm10.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [2/10] evolucion_pm10.png guardado")


# ──────────────────────────────────────────────────────────────
# 6. VISUALIZACIÓN 3 — Promedio de PM2.5 por estación
# ──────────────────────────────────────────────────────────────

def grafico_promedio_pm25_estacion(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Gráfico de barras horizontales con el promedio de PM2.5 por
    estación de monitoreo, ordenado de mayor a menor contaminación.
    Las barras se colorean según la categoría de calidad del aire
    correspondiente al promedio de cada estación.
    """
    promedios = df.groupby("estacion")["pm25"].mean().sort_values(ascending=True)

    # Color de cada barra según el promedio de PM2.5
    def _color_pm25(valor: float) -> str:
        if valor <= 12.0:
            return PALETA_CATEGORIAS["Buena"]
        elif valor <= 35.4:
            return PALETA_CATEGORIAS["Moderada"]
        elif valor <= 55.4:
            return PALETA_CATEGORIAS["Mala"]
        elif valor <= 150.4:
            return PALETA_CATEGORIAS["Muy mala"]
        return PALETA_CATEGORIAS["Peligrosa"]

    colores = [_color_pm25(v) for v in promedios.values]

    fig, ax = plt.subplots(figsize=FIGSIZE_MEDIA)
    barras = ax.barh(
        promedios.index, promedios.values,
        color=colores, edgecolor="white", height=0.6
    )

    # Etiqueta numérica al final de cada barra
    for barra in barras:
        ancho = barra.get_width()
        ax.text(
            ancho + 0.3,
            barra.get_y() + barra.get_height() / 2,
            f"{ancho:.1f}",
            va="center", ha="left", fontsize=9
        )

    # Líneas de referencia
    ax.axvline(
        12.0, color="#2ECC71", linestyle="--", linewidth=1.0, alpha=0.8,
        label="Límite Buena (12)"
    )
    ax.axvline(
        35.4, color="#F1C40F", linestyle="--", linewidth=1.0, alpha=0.8,
        label="Límite Moderada (35.4)"
    )

    ax.set_title(
        "Promedio de PM2.5 por Estación de Monitoreo",
        fontsize=14, fontweight="bold", pad=12
    )
    ax.set_xlabel("PM2.5 promedio (µg/m³)", fontsize=11)
    ax.set_ylabel("Estación", fontsize=11)
    ax.legend(fontsize=9)
    plt.tight_layout()

    ruta_salida = ruta_img / "promedio_pm25_estacion.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [3/10] promedio_pm25_estacion.png guardado")


# ──────────────────────────────────────────────────────────────
# 7. VISUALIZACIÓN 4 — Promedio de PM10 por estación
# ──────────────────────────────────────────────────────────────

def grafico_promedio_pm10_estacion(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Gráfico de barras horizontales con el promedio de PM10 por
    estación de monitoreo, ordenado de mayor a menor.
    """
    promedios = df.groupby("estacion")["pm10"].mean().sort_values(ascending=True)

    fig, ax = plt.subplots(figsize=FIGSIZE_MEDIA)
    barras = ax.barh(
        promedios.index, promedios.values,
        color=COLOR_PM10, alpha=0.80, edgecolor="white", height=0.6
    )

    # Etiqueta numérica al final de cada barra
    for barra in barras:
        ancho = barra.get_width()
        ax.text(
            ancho + 0.5,
            barra.get_y() + barra.get_height() / 2,
            f"{ancho:.1f}",
            va="center", ha="left", fontsize=9
        )

    ax.axvline(
        45.0, color="#9B59B6", linestyle="--", linewidth=1.0, alpha=0.8,
        label="Guía OMS PM10 (45 µg/m³)"
    )

    ax.set_title(
        "Promedio de PM10 por Estación de Monitoreo",
        fontsize=14, fontweight="bold", pad=12
    )
    ax.set_xlabel("PM10 promedio (µg/m³)", fontsize=11)
    ax.set_ylabel("Estación", fontsize=11)
    ax.legend(fontsize=9)
    plt.tight_layout()

    ruta_salida = ruta_img / "promedio_pm10_estacion.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [4/10] promedio_pm10_estacion.png guardado")


# ──────────────────────────────────────────────────────────────
# 8. VISUALIZACIÓN 5 — Promedio mensual de PM2.5
# ──────────────────────────────────────────────────────────────

def grafico_promedio_mensual_pm25(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Gráfico de barras con el promedio mensual de PM2.5 de todo el
    período. Permite identificar estacionalidad y meses críticos.
    """
    df_mes = df.copy()
    df_mes["anio_mes"] = df_mes["fecha"].dt.to_period("M")
    mensual = df_mes.groupby("anio_mes")["pm25"].mean()

    x = range(len(mensual))
    etiquetas = [str(p) for p in mensual.index]

    fig, ax = plt.subplots(figsize=FIGSIZE_ANCHA)
    ax.bar(x, mensual.values, color=COLOR_PM25, alpha=0.70, edgecolor="white", width=0.8)
    ax.plot(
        x, mensual.values,
        color="#0D47A1", linewidth=1.6, marker="o", markersize=4,
        label="Promedio mensual"
    )

    ax.axhline(
        12.0, color="#2ECC71", linestyle="--", linewidth=1.0,
        label="Límite Buena (12 µg/m³)"
    )
    ax.axhline(
        35.4, color="#F1C40F", linestyle="--", linewidth=1.0,
        label="Límite Moderada (35.4 µg/m³)"
    )

    ax.set_xticks(x)
    ax.set_xticklabels(etiquetas, rotation=45, ha="right", fontsize=8)
    ax.set_title(
        "Promedio Mensual de PM2.5 — Todas las Estaciones",
        fontsize=14, fontweight="bold", pad=12
    )
    ax.set_xlabel("Mes", fontsize=11)
    ax.set_ylabel("PM2.5 (µg/m³)", fontsize=11)
    ax.legend(fontsize=9)
    plt.tight_layout()

    ruta_salida = ruta_img / "promedio_mensual_pm25.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [5/10] promedio_mensual_pm25.png guardado")


# ──────────────────────────────────────────────────────────────
# 9. VISUALIZACIÓN 6 — Promedio mensual de PM10
# ──────────────────────────────────────────────────────────────

def grafico_promedio_mensual_pm10(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Gráfico de barras con el promedio mensual de PM10 durante
    todo el período de datos disponible.
    """
    df_mes = df.copy()
    df_mes["anio_mes"] = df_mes["fecha"].dt.to_period("M")
    mensual = df_mes.groupby("anio_mes")["pm10"].mean()

    x = range(len(mensual))
    etiquetas = [str(p) for p in mensual.index]

    fig, ax = plt.subplots(figsize=FIGSIZE_ANCHA)
    ax.bar(x, mensual.values, color=COLOR_PM10, alpha=0.70, edgecolor="white", width=0.8)
    ax.plot(
        x, mensual.values,
        color="#BF360C", linewidth=1.6, marker="o", markersize=4,
        label="Promedio mensual"
    )

    ax.axhline(
        45.0, color="#9B59B6", linestyle="--", linewidth=1.0,
        label="Guía OMS PM10 (45 µg/m³)"
    )

    ax.set_xticks(x)
    ax.set_xticklabels(etiquetas, rotation=45, ha="right", fontsize=8)
    ax.set_title(
        "Promedio Mensual de PM10 — Todas las Estaciones",
        fontsize=14, fontweight="bold", pad=12
    )
    ax.set_xlabel("Mes", fontsize=11)
    ax.set_ylabel("PM10 (µg/m³)", fontsize=11)
    ax.legend(fontsize=9)
    plt.tight_layout()

    ruta_salida = ruta_img / "promedio_mensual_pm10.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [6/10] promedio_mensual_pm10.png guardado")


# ──────────────────────────────────────────────────────────────
# 10. VISUALIZACIÓN 7 — Relación temperatura vs PM2.5
# ──────────────────────────────────────────────────────────────

def grafico_relacion_temperatura_pm25(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Diagrama de dispersión entre temperatura y PM2.5. Los puntos
    se colorean según la categoría de calidad del aire para
    identificar visualmente qué rangos de temperatura se asocian
    a cada nivel de contaminación.
    Se espera que a temperaturas más altas (época seca) la
    concentración de PM2.5 sea mayor.
    """
    fig, ax = plt.subplots(figsize=FIGSIZE_MEDIA)

    for cat in ORDEN_CATEGORIAS:
        mask = df["categoria_calidad"] == cat
        if mask.sum() == 0:
            continue
        color = PALETA_CATEGORIAS.get(cat, "#999999")
        ax.scatter(
            df.loc[mask, "temperatura"],
            df.loc[mask, "pm25"],
            color=color, alpha=0.40, s=18,
            label=f"{cat} (n={mask.sum():,})",
            edgecolors="none"
        )

    # Línea de tendencia lineal global
    try:
        mask_valid = df["temperatura"].notna() & df["pm25"].notna()
        z = np.polyfit(df.loc[mask_valid, "temperatura"], df.loc[mask_valid, "pm25"], 1)
        p_fn = np.poly1d(z)
        x_line = np.linspace(df["temperatura"].min(), df["temperatura"].max(), 200)
        ax.plot(
            x_line, p_fn(x_line),
            color="#212121", linewidth=1.8, linestyle="--", label="Tendencia lineal"
        )
    except Exception:
        pass

    ax.set_title(
        "Relación entre Temperatura y PM2.5\n(coloreado por categoría de calidad del aire)",
        fontsize=13, fontweight="bold", pad=10
    )
    ax.set_xlabel("Temperatura (°C)", fontsize=11)
    ax.set_ylabel("PM2.5 (µg/m³)", fontsize=11)
    ax.legend(fontsize=8, loc="upper right", markerscale=1.5)
    plt.tight_layout()

    ruta_salida = ruta_img / "relacion_temperatura_pm25.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [7/10] relacion_temperatura_pm25.png guardado")


# ──────────────────────────────────────────────────────────────
# 11. VISUALIZACIÓN 8 — Relación velocidad del viento vs PM2.5
# ──────────────────────────────────────────────────────────────

def grafico_relacion_viento_pm25(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Diagrama de dispersión entre velocidad del viento y PM2.5.
    Se espera una correlación negativa: a mayor velocidad del
    viento, mayor dispersión de contaminantes y menor PM2.5.
    """
    fig, ax = plt.subplots(figsize=FIGSIZE_MEDIA)

    for cat in ORDEN_CATEGORIAS:
        mask = df["categoria_calidad"] == cat
        if mask.sum() == 0:
            continue
        color = PALETA_CATEGORIAS.get(cat, "#999999")
        ax.scatter(
            df.loc[mask, "velocidad_viento"],
            df.loc[mask, "pm25"],
            color=color, alpha=0.40, s=18,
            label=f"{cat} (n={mask.sum():,})",
            edgecolors="none"
        )

    # Línea de tendencia lineal global
    try:
        mask_valid = df["velocidad_viento"].notna() & df["pm25"].notna()
        z = np.polyfit(
            df.loc[mask_valid, "velocidad_viento"],
            df.loc[mask_valid, "pm25"], 1
        )
        p_fn = np.poly1d(z)
        x_line = np.linspace(df["velocidad_viento"].min(), df["velocidad_viento"].max(), 200)
        ax.plot(
            x_line, p_fn(x_line),
            color="#212121", linewidth=1.8, linestyle="--", label="Tendencia lineal"
        )
    except Exception:
        pass

    ax.set_title(
        "Relación entre Velocidad del Viento y PM2.5\n(coloreado por categoría de calidad del aire)",
        fontsize=13, fontweight="bold", pad=10
    )
    ax.set_xlabel("Velocidad del viento (m/s)", fontsize=11)
    ax.set_ylabel("PM2.5 (µg/m³)", fontsize=11)
    ax.legend(fontsize=8, loc="upper right", markerscale=1.5)
    plt.tight_layout()

    ruta_salida = ruta_img / "relacion_viento_pm25.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [8/10] relacion_viento_pm25.png guardado")


# ──────────────────────────────────────────────────────────────
# 12. VISUALIZACIÓN 9 — Matriz de correlación
# ──────────────────────────────────────────────────────────────

def grafico_matriz_correlacion(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Mapa de calor (heatmap) con la matriz de correlación de Pearson
    entre todas las variables numéricas del dataset.
    Valores cercanos a 1 indican correlación positiva fuerte;
    cercanos a -1, correlación negativa fuerte.
    """
    # Seleccionar variables numéricas relevantes para el análisis
    columnas_num = [
        "pm25", "pm10", "co", "no2", "o3", "so2",
        "temperatura", "humedad", "velocidad_viento",
        "precipitacion", "radiacion_solar",
    ]
    cols_disponibles = [c for c in columnas_num if c in df.columns]
    correlacion = df[cols_disponibles].corr(method="pearson")

    fig, ax = plt.subplots(figsize=FIGSIZE_CUAD)
    sns.heatmap(
        correlacion,
        ax=ax,
        annot=True,
        fmt=".2f",
        cmap="RdYlGn",   # Rojo=negativo, amarillo=neutro, verde=positivo
        center=0,
        vmin=-1, vmax=1,
        square=True,
        linewidths=0.4,
        cbar_kws={"shrink": 0.80, "label": "Correlación de Pearson"},
        annot_kws={"size": 8},
    )

    ax.set_title(
        "Matriz de Correlación entre Variables Numéricas",
        fontsize=14, fontweight="bold", pad=15
    )
    plt.xticks(rotation=45, ha="right", fontsize=9)
    plt.yticks(rotation=0, fontsize=9)
    plt.tight_layout()

    ruta_salida = ruta_img / "matriz_correlacion.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [9/10] matriz_correlacion.png guardado")


# ──────────────────────────────────────────────────────────────
# 13. VISUALIZACIÓN 10 — Distribución de categorías de calidad
# ──────────────────────────────────────────────────────────────

def grafico_distribucion_categorias(df: pd.DataFrame, ruta_img: Path) -> None:
    """
    Gráfico de barras verticales con el conteo y porcentaje de
    registros por cada categoría de calidad del aire.
    Permite evaluar qué tan balanceado está el dataset antes de
    entrenar el modelo predictivo.
    """
    conteos = df["categoria_calidad"].value_counts()
    # Reordenar según el orden lógico: Buena → Peligrosa
    cats_presentes = [c for c in ORDEN_CATEGORIAS if c in conteos.index]
    conteos = conteos.reindex(cats_presentes)
    total = conteos.sum()

    colores = [PALETA_CATEGORIAS.get(c, "#999999") for c in cats_presentes]

    fig, ax = plt.subplots(figsize=(9, 6))
    barras = ax.bar(
        cats_presentes, conteos.values,
        color=colores, edgecolor="white", width=0.6
    )

    # Etiqueta con n y porcentaje sobre cada barra
    for barra, valor in zip(barras, conteos.values):
        pct = valor / total * 100
        ax.text(
            barra.get_x() + barra.get_width() / 2,
            barra.get_height() + total * 0.005,
            f"{valor:,}\n({pct:.1f}%)",
            ha="center", va="bottom", fontsize=10, fontweight="bold"
        )

    ax.set_title(
        "Distribución de Categorías de Calidad del Aire",
        fontsize=14, fontweight="bold", pad=12
    )
    ax.set_xlabel("Categoría de calidad del aire", fontsize=11)
    ax.set_ylabel("Número de registros", fontsize=11)
    ax.set_ylim(0, conteos.max() * 1.20)
    ax.yaxis.set_major_formatter(
        ticker.FuncFormatter(lambda x, _: f"{int(x):,}")
    )
    plt.tight_layout()

    ruta_salida = ruta_img / "distribucion_categoria_calidad_aire.png"
    plt.savefig(ruta_salida, dpi=DPI, bbox_inches="tight")
    plt.close()
    logger.info("  [10/10] distribucion_categoria_calidad_aire.png guardado")


# ──────────────────────────────────────────────────────────────
# 14. ORQUESTADOR PRINCIPAL
# ──────────────────────────────────────────────────────────────

def generar_todas_las_visualizaciones() -> dict:
    """
    Ejecuta las 10 visualizaciones en orden y muestra un resumen
    final con los gráficos generados y los errores encontrados.

    Returns:
        dict con claves: graficos_generados, graficos_fallidos,
                         errores (lista), ruta_img (str).
    """
    t_inicio = datetime.now()
    resumen = {
        "graficos_generados": 0,
        "graficos_fallidos":  0,
        "errores":            [],
        "ruta_img":           None,
    }

    logger.info("=" * 60)
    logger.info("SIAQ - Script 07: Analisis exploratorio y visualizaciones")
    logger.info(f"Fecha    : {t_inicio.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Version  : 1.0.0")
    logger.info("=" * 60)

    # ── Paso 1: Cargar dataset
    logger.info("Paso 1/3: Cargando dataset procesado...")
    try:
        df = cargar_datos()
    except Exception as exc:
        logger.error(f"No se pudo cargar el dataset: {exc}")
        resumen["errores"].append(str(exc))
        return resumen

    # ── Paso 2: Preparar carpeta de salida
    logger.info("Paso 2/3: Preparando directorio de salida...")
    ruta_img = preparar_directorio_salida()
    resumen["ruta_img"] = str(ruta_img)

    # ── Paso 3: Generar cada visualización
    logger.info("Paso 3/3: Generando 10 visualizaciones...")

    visualizaciones = [
        ("Evolucion temporal PM2.5",      lambda: grafico_evolucion_pm25(df, ruta_img)),
        ("Evolucion temporal PM10",        lambda: grafico_evolucion_pm10(df, ruta_img)),
        ("Promedio PM2.5 por estacion",    lambda: grafico_promedio_pm25_estacion(df, ruta_img)),
        ("Promedio PM10 por estacion",     lambda: grafico_promedio_pm10_estacion(df, ruta_img)),
        ("Promedio mensual PM2.5",         lambda: grafico_promedio_mensual_pm25(df, ruta_img)),
        ("Promedio mensual PM10",          lambda: grafico_promedio_mensual_pm10(df, ruta_img)),
        ("Temperatura vs PM2.5",           lambda: grafico_relacion_temperatura_pm25(df, ruta_img)),
        ("Velocidad viento vs PM2.5",      lambda: grafico_relacion_viento_pm25(df, ruta_img)),
        ("Matriz de correlacion",          lambda: grafico_matriz_correlacion(df, ruta_img)),
        ("Distribucion categorias calidad",lambda: grafico_distribucion_categorias(df, ruta_img)),
    ]

    for nombre, funcion in visualizaciones:
        try:
            funcion()
            resumen["graficos_generados"] += 1
        except Exception as exc:
            logger.error(f"  Error en '{nombre}': {exc}")
            resumen["graficos_fallidos"] += 1
            resumen["errores"].append(f"{nombre}: {exc}")

    # ── Resumen final en consola
    t_fin = datetime.now()
    t_seg = (t_fin - t_inicio).total_seconds()

    archivos_esperados = [
        "evolucion_pm25.png",
        "evolucion_pm10.png",
        "promedio_pm25_estacion.png",
        "promedio_pm10_estacion.png",
        "promedio_mensual_pm25.png",
        "promedio_mensual_pm10.png",
        "relacion_temperatura_pm25.png",
        "relacion_viento_pm25.png",
        "matriz_correlacion.png",
        "distribucion_categoria_calidad_aire.png",
    ]

    print()
    print("=" * 60)
    print("  SIAQ - Resumen de Visualizaciones")
    print("=" * 60)
    print(f"  Graficos generados   : {resumen['graficos_generados']}")
    print(f"  Graficos fallidos    : {resumen['graficos_fallidos']}")
    print(f"  Directorio de salida : {ruta_img}")
    print(f"  Tiempo de ejecucion  : {t_seg:.1f} segundos")

    if resumen["errores"]:
        print()
        print("  Errores encontrados:")
        for err in resumen["errores"]:
            print(f"    - {err}")

    print()
    print("  Archivos generados:")
    for archivo in archivos_esperados:
        ruta_archivo = ruta_img / archivo
        estado = "OK" if ruta_archivo.exists() else "FALTANTE"
        print(f"    [{estado}] {archivo}")

    print()
    if resumen["graficos_generados"] == len(archivos_esperados):
        print("  Estado : OK - Todos los graficos generados correctamente")
    else:
        print(f"  Estado : PARCIAL - {resumen['graficos_fallidos']} grafico(s) fallaron")

    print()
    print("  Siguiente paso:")
    print("    python scripts/05_entrenamiento_modelo.py")
    print("=" * 60)

    return resumen


# ──────────────────────────────────────────────────────────────
# 15. PUNTO DE ENTRADA
# ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    resumen = generar_todas_las_visualizaciones()
    # Código de salida 1 si algún gráfico falló, 0 si todo fue correcto
    sys.exit(1 if resumen["graficos_fallidos"] > 0 else 0)
