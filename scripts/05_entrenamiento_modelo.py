"""
============================================================
SIAQ: Sistema Inteligente de Análisis Predictivo de la
      Calidad del Aire en Quito
============================================================
Script  : 05_entrenamiento_modelo.py
Propósito: Entrenamiento, comparación y evaluación de modelos
           predictivos de clasificación de calidad del aire.
           Selecciona el mejor modelo por F1-score macro,
           lo guarda como .pkl y registra métricas en SQL Server.
Agente  : ml-engineer
Fase    : Fase 5 — Modelo predictivo
Autor   : SIAQ Project — ml-engineer
Fecha   : 2026-05-05
============================================================
MODELOS COMPARADOS:
    - Árbol de Decisión   (DecisionTreeClassifier)
    - Random Forest       (RandomForestClassifier)  ← candidato favorito
    - Regresión Logística (LogisticRegression + StandardScaler)
    - KNN                 (KNeighborsClassifier + StandardScaler)
CRITERIO DE SELECCIÓN: F1-score macro
SALIDAS:
    models/modelo_calidad_aire.pkl
    models/metadata_modelo_calidad_aire.json
    reports/img/matriz_confusion_modelo.png
    reports/img/comparacion_modelos_accuracy.png
    reports/img/comparacion_modelos_f1.png
    reports/img/importancia_variables.png  (si el modelo lo permite)
    SQL Server: tablas MetricasModelo y EjecucionesProceso
============================================================
"""

import sys
import json
import warnings
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import joblib

from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, classification_report
)

# ──────────────────────────────────────────────────────────────
# 0. IMPORTAR CONFIGURACIÓN CENTRAL DEL PROYECTO
# ──────────────────────────────────────────────────────────────

_raiz = Path(__file__).resolve().parent.parent
if str(_raiz) not in sys.path:
    sys.path.insert(0, str(_raiz))

from scripts.configuracion import (
    CONFIG, logger, ORDEN_CATEGORIAS, FEATURES_MODELO, TARGET_MODELO
)

# ──────────────────────────────────────────────────────────────
# 1. CONSTANTES DEL SCRIPT
# ──────────────────────────────────────────────────────────────

warnings.filterwarnings("ignore")

VERSION_SCRIPT  = "1.0.0"
NOMBRE_PROCESO  = "05_entrenamiento_modelo.py"
FASE_PROCESO    = "Fase 5"

# Nombres posibles de la columna objetivo en el dataset
TARGET_CANDIDATOS = ["categoria_calidad", "categoria_calidad_aire"]

# Features adicionales derivadas de la fecha
FEATURES_FECHA = ["mes", "anio"]

# Parámetros de partición del dataset
TEST_SIZE    = 0.20
RANDOM_STATE = 42

# Resolución de gráficos guardados
DPI = 150

# Estilo visual
try:
    plt.style.use("seaborn-v0_8-whitegrid")
except OSError:
    plt.style.use("seaborn-whitegrid")

# Paleta de colores por categoría
PALETA_CATEGORIAS = {
    "Buena":     "#2ECC71",
    "Moderada":  "#F1C40F",
    "Mala":      "#E67E22",
    "Muy mala":  "#E74C3C",
    "Peligrosa": "#8E44AD",
}

# Colores por modelo para los gráficos de comparación
PALETA_MODELOS = ["#1976D2", "#2ECC71", "#E67E22", "#9B59B6"]


# ──────────────────────────────────────────────────────────────
# 2. AUDITORÍA EN SQL SERVER (EjecucionesProceso)
#    Reutilizamos el mismo patrón del script 04.
# ──────────────────────────────────────────────────────────────

def _llamar_sp(engine, sql: str, *params):
    """
    Ejecuta un stored procedure y retorna la primera fila del resultado.
    Usa conexión DBAPI (pyodbc) para compatibilidad con SPs.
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
# 3. CARGA DEL DATASET
# ──────────────────────────────────────────────────────────────

def cargar_datos() -> pd.DataFrame:
    """
    Carga el dataset limpio desde data/processed/dataset_modelo.csv.
    Valida existencia y columnas mínimas requeridas.

    Returns:
        DataFrame con los datos del proyecto.

    Raises:
        FileNotFoundError: Si el dataset no existe.
        ValueError: Si falta la variable objetivo.
    """
    ruta = CONFIG["data_processed"] / CONFIG["archivo_dataset_modelo"]

    if not ruta.exists():
        raise FileNotFoundError(
            f"Dataset no encontrado: {ruta}\n"
            "Ejecutar primero: python scripts/03_limpieza_datos.py"
        )

    logger.info(f"Cargando dataset: {ruta.name}")
    df = pd.read_csv(ruta, parse_dates=["fecha"])
    logger.info(f"Dataset cargado: {len(df):,} registros | {df.shape[1]} columnas")

    # Buscar columna objetivo (puede llamarse de dos formas)
    target_col = None
    for candidato in TARGET_CANDIDATOS:
        if candidato in df.columns:
            target_col = candidato
            break

    if target_col is None:
        raise ValueError(
            f"No se encontró columna objetivo. Buscadas: {TARGET_CANDIDATOS}\n"
            f"Columnas disponibles: {list(df.columns)}"
        )

    # Si la columna se llama 'categoria_calidad_aire', renombrar a estándar
    if target_col != "categoria_calidad":
        df = df.rename(columns={target_col: "categoria_calidad"})
        logger.info(f"Columna objetivo renombrada: '{target_col}' → 'categoria_calidad'")
    else:
        logger.info(f"Columna objetivo encontrada: '{target_col}'")

    # Distribución de clases
    distribucion = df["categoria_calidad"].value_counts()
    logger.info("Distribucion de clases:")
    for cat, n in distribucion.items():
        logger.info(f"  {cat}: {n} ({n/len(df)*100:.1f}%)")

    return df


# ──────────────────────────────────────────────────────────────
# 4. PREPARACIÓN DE FEATURES Y TARGET
# ──────────────────────────────────────────────────────────────

def preparar_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series, list[str]]:
    """
    Selecciona las variables predictoras y la variable objetivo.
    Agrega características derivadas de la fecha (mes, año).
    IMPORTANTE: pm25 se excluye deliberadamente para evitar data leakage,
    ya que es la variable base con la que se construyó categoria_calidad.

    Returns:
        (X, y, lista_de_features_utilizadas)
    """
    # Derivar mes y año desde la fecha para capturar estacionalidad
    if "fecha" in df.columns:
        df = df.copy()
        df["mes"]  = df["fecha"].dt.month
        df["anio"] = df["fecha"].dt.year
        logger.info("Features de fecha agregadas: mes, anio")

    # Lista candidata de features (pm25 excluida — data leakage)
    features_candidatas = FEATURES_MODELO + FEATURES_FECHA

    # Usar solo las que existen en el dataset actual
    features_usadas = []
    features_ignoradas = []
    for feat in features_candidatas:
        if feat in df.columns:
            features_usadas.append(feat)
        else:
            features_ignoradas.append(feat)

    if features_ignoradas:
        logger.warning(f"Features no encontradas (ignoradas): {features_ignoradas}")

    logger.info(f"Features utilizadas ({len(features_usadas)}): {features_usadas}")

    X = df[features_usadas].copy()
    y = df["categoria_calidad"].copy()

    # Convertir y a string para asegurar compatibilidad con scikit-learn
    y = y.astype(str)

    return X, y, features_usadas


# ──────────────────────────────────────────────────────────────
# 5. DIVISIÓN DEL DATASET
# ──────────────────────────────────────────────────────────────

def dividir_datos(X: pd.DataFrame, y: pd.Series) -> tuple:
    """
    Divide el dataset en entrenamiento (80%) y prueba (20%).
    Intenta usar stratify=y para mantener la proporción de clases.
    Si falla (clase con un único registro), divide sin stratify.

    Returns:
        (X_train, X_test, y_train, y_test)
    """
    try:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=TEST_SIZE,
            random_state=RANDOM_STATE,
            stratify=y
        )
        logger.info("División con stratify=y aplicada correctamente")
    except ValueError as exc:
        logger.warning(
            f"Stratify falló ({exc}). Usando división sin stratify."
        )
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=TEST_SIZE,
            random_state=RANDOM_STATE
        )

    logger.info(f"Entrenamiento : {len(X_train):,} registros")
    logger.info(f"Prueba        : {len(X_test):,} registros")

    return X_train, X_test, y_train, y_test


# ──────────────────────────────────────────────────────────────
# 6. ENTRENAMIENTO Y EVALUACIÓN DE MODELOS
# ──────────────────────────────────────────────────────────────

def _calcular_metricas(y_real, y_pred, nombre: str) -> dict:
    """Calcula el conjunto completo de métricas para un modelo."""
    return {
        "nombre":    nombre,
        "accuracy":  round(accuracy_score(y_real, y_pred), 4),
        "precision": round(precision_score(y_real, y_pred, average="macro", zero_division=0), 4),
        "recall":    round(recall_score(y_real, y_pred, average="macro", zero_division=0), 4),
        "f1":        round(f1_score(y_real, y_pred, average="macro", zero_division=0), 4),
        "y_pred":    y_pred,
    }


def entrenar_modelos(X_train, X_test, y_train, y_test) -> tuple[list[dict], object, str]:
    """
    Entrena los 4 modelos de clasificación, calcula sus métricas
    y selecciona el mejor según F1-score macro.

    Los modelos que requieren escala (KNN, Logistic Regression) se
    envuelven en un Pipeline con StandardScaler para garantizar que
    el escalado se aplique correctamente sin contaminar el test set.

    Returns:
        (lista_de_resultados, mejor_modelo_objeto, nombre_del_mejor)
    """
    # Imputar nulos antes del entrenamiento (por si quedaron residuos)
    imputer = SimpleImputer(strategy="median")
    X_train_imp = pd.DataFrame(
        imputer.fit_transform(X_train), columns=X_train.columns
    )
    X_test_imp  = pd.DataFrame(
        imputer.transform(X_test), columns=X_test.columns
    )

    # Definición de modelos a comparar
    definicion_modelos = {
        "Arbol de Decision": DecisionTreeClassifier(
            max_depth=15, random_state=RANDOM_STATE
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, max_depth=None,
            random_state=RANDOM_STATE, n_jobs=-1
        ),
        "Regresion Logistica": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(
                max_iter=2000, random_state=RANDOM_STATE, multi_class="auto"
            ))
        ]),
        "KNN": Pipeline([
            ("scaler", StandardScaler()),
            ("clf", KNeighborsClassifier(n_neighbors=5))
        ]),
    }

    resultados = []
    modelos_entrenados = {}

    logger.info(f"Entrenando {len(definicion_modelos)} modelos...")

    for nombre, modelo in definicion_modelos.items():
        try:
            modelo.fit(X_train_imp, y_train)
            y_pred = modelo.predict(X_test_imp)
            metricas = _calcular_metricas(y_test, y_pred, nombre)
            metricas["modelo_objeto"] = modelo
            metricas["X_test"] = X_test_imp   # para gráficos posteriores
            resultados.append(metricas)
            modelos_entrenados[nombre] = modelo

            logger.info(
                f"  {nombre:<25} Acc={metricas['accuracy']:.4f} "
                f"F1={metricas['f1']:.4f} "
                f"Prec={metricas['precision']:.4f} "
                f"Rec={metricas['recall']:.4f}"
            )
        except Exception as exc:
            logger.error(f"  Error entrenando '{nombre}': {exc}")

    if not resultados:
        raise RuntimeError("Ningún modelo pudo entrenarse correctamente.")

    # Seleccionar el mejor modelo usando F1-score macro como criterio principal
    mejor = max(resultados, key=lambda r: r["f1"])
    mejor_nombre  = mejor["nombre"]
    mejor_modelo  = mejor["modelo_objeto"]

    logger.info(f"Mejor modelo: {mejor_nombre} (F1={mejor['f1']:.4f})")

    # Mostrar classification report completo del mejor modelo
    logger.info("Classification report del mejor modelo:")
    reporte = classification_report(
        y_test, mejor["y_pred"], zero_division=0
    )
    for linea in reporte.split("\n"):
        if linea.strip():
            logger.info(f"  {linea}")

    return resultados, mejor_modelo, mejor_nombre, X_test_imp, imputer


# ──────────────────────────────────────────────────────────────
# 7. GENERACIÓN DE GRÁFICOS
# ──────────────────────────────────────────────────────────────

def generar_graficos(
    resultados: list[dict],
    mejor_nombre: str,
    y_test: pd.Series,
    features_usadas: list[str],
    ruta_img: Path
) -> list[str]:
    """
    Genera y guarda los 4 gráficos obligatorios del modelo:
    1. Matriz de confusión del mejor modelo.
    2. Comparación de accuracy entre modelos.
    3. Comparación de F1-score entre modelos.
    4. Importancia de variables (si el modelo lo permite).

    Returns:
        Lista de rutas de archivos PNG generados.
    """
    ruta_img.mkdir(parents=True, exist_ok=True)
    archivos_generados = []

    mejor = next(r for r in resultados if r["nombre"] == mejor_nombre)
    nombres_modelos = [r["nombre"] for r in resultados]

    # ── Gráfico 1: Matriz de confusión
    try:
        clases = [c for c in ORDEN_CATEGORIAS if c in y_test.unique()]
        cm = confusion_matrix(y_test, mejor["y_pred"], labels=clases)

        fig, ax = plt.subplots(figsize=(8, 6))
        sns.heatmap(
            cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=clases, yticklabels=clases,
            ax=ax, linewidths=0.5
        )
        ax.set_title(
            f"Matriz de Confusión — {mejor_nombre}\n"
            f"Accuracy: {mejor['accuracy']:.4f} | F1 macro: {mejor['f1']:.4f}",
            fontsize=13, fontweight="bold", pad=12
        )
        ax.set_ylabel("Valor Real", fontsize=11)
        ax.set_xlabel("Valor Predicho", fontsize=11)
        plt.xticks(rotation=30, ha="right")
        plt.tight_layout()

        ruta_cm = ruta_img / "matriz_confusion_modelo.png"
        plt.savefig(ruta_cm, dpi=DPI, bbox_inches="tight")
        plt.close()
        archivos_generados.append(str(ruta_cm))
        logger.info("  [1/4] matriz_confusion_modelo.png guardado")
    except Exception as exc:
        logger.error(f"  Error generando matriz de confusión: {exc}")

    # ── Gráfico 2: Comparación de accuracy
    try:
        accuracies = [r["accuracy"] for r in resultados]
        colores    = PALETA_MODELOS[:len(nombres_modelos)]

        fig, ax = plt.subplots(figsize=(9, 5))
        barras = ax.bar(nombres_modelos, accuracies, color=colores,
                        edgecolor="white", width=0.6)

        for barra, val in zip(barras, accuracies):
            ax.text(
                barra.get_x() + barra.get_width() / 2,
                barra.get_height() + 0.005,
                f"{val:.4f}", ha="center", va="bottom", fontsize=10, fontweight="bold"
            )

        # Resaltar el mejor modelo con un borde
        mejor_idx = nombres_modelos.index(mejor_nombre)
        barras[mejor_idx].set_edgecolor("#212121")
        barras[mejor_idx].set_linewidth(2.5)

        ax.set_ylim(0, max(accuracies) * 1.18)
        ax.set_title(
            "Comparación de Accuracy entre Modelos",
            fontsize=14, fontweight="bold", pad=12
        )
        ax.set_xlabel("Modelo", fontsize=11)
        ax.set_ylabel("Accuracy", fontsize=11)
        ax.axhline(
            max(accuracies), color="#E74C3C", linestyle="--",
            linewidth=1.0, alpha=0.7, label=f"Mejor: {max(accuracies):.4f}"
        )
        ax.legend(fontsize=9)
        plt.xticks(rotation=15, ha="right")
        plt.tight_layout()

        ruta_acc = ruta_img / "comparacion_modelos_accuracy.png"
        plt.savefig(ruta_acc, dpi=DPI, bbox_inches="tight")
        plt.close()
        archivos_generados.append(str(ruta_acc))
        logger.info("  [2/4] comparacion_modelos_accuracy.png guardado")
    except Exception as exc:
        logger.error(f"  Error generando comparación de accuracy: {exc}")

    # ── Gráfico 3: Comparación de F1-score macro
    try:
        f1_scores = [r["f1"] for r in resultados]

        fig, ax = plt.subplots(figsize=(9, 5))
        barras = ax.bar(nombres_modelos, f1_scores, color=colores,
                        edgecolor="white", width=0.6)

        for barra, val in zip(barras, f1_scores):
            ax.text(
                barra.get_x() + barra.get_width() / 2,
                barra.get_height() + 0.005,
                f"{val:.4f}", ha="center", va="bottom", fontsize=10, fontweight="bold"
            )

        mejor_idx = nombres_modelos.index(mejor_nombre)
        barras[mejor_idx].set_edgecolor("#212121")
        barras[mejor_idx].set_linewidth(2.5)

        ax.set_ylim(0, max(f1_scores) * 1.18)
        ax.set_title(
            "Comparación de F1-Score Macro entre Modelos\n(criterio principal de selección)",
            fontsize=14, fontweight="bold", pad=12
        )
        ax.set_xlabel("Modelo", fontsize=11)
        ax.set_ylabel("F1-Score Macro", fontsize=11)
        ax.axhline(
            max(f1_scores), color="#E74C3C", linestyle="--",
            linewidth=1.0, alpha=0.7, label=f"Mejor: {max(f1_scores):.4f}"
        )
        ax.legend(fontsize=9)
        plt.xticks(rotation=15, ha="right")
        plt.tight_layout()

        ruta_f1 = ruta_img / "comparacion_modelos_f1.png"
        plt.savefig(ruta_f1, dpi=DPI, bbox_inches="tight")
        plt.close()
        archivos_generados.append(str(ruta_f1))
        logger.info("  [3/4] comparacion_modelos_f1.png guardado")
    except Exception as exc:
        logger.error(f"  Error generando comparación de F1: {exc}")

    # ── Gráfico 4: Importancia de variables (si el modelo lo permite)
    try:
        modelo_obj = mejor["modelo_objeto"]
        importancias = None

        # Extraer feature_importances_ del modelo o del paso 'clf' de un Pipeline
        if hasattr(modelo_obj, "feature_importances_"):
            importancias = modelo_obj.feature_importances_
        elif hasattr(modelo_obj, "named_steps"):
            clf_step = modelo_obj.named_steps.get("clf", None)
            if clf_step is not None and hasattr(clf_step, "feature_importances_"):
                importancias = clf_step.feature_importances_

        if importancias is not None:
            df_imp = pd.DataFrame({
                "feature":    features_usadas,
                "importancia": importancias
            }).sort_values("importancia", ascending=True)

            fig, ax = plt.subplots(figsize=(9, 6))
            colores_imp = plt.cm.RdYlGn(
                np.linspace(0.2, 0.9, len(df_imp))
            )
            ax.barh(
                df_imp["feature"], df_imp["importancia"],
                color=colores_imp, edgecolor="white", height=0.7
            )
            for i, val in enumerate(df_imp["importancia"]):
                ax.text(
                    val + 0.002, i, f"{val:.4f}",
                    va="center", ha="left", fontsize=8
                )

            ax.set_title(
                f"Importancia de Variables — {mejor_nombre}",
                fontsize=14, fontweight="bold", pad=12
            )
            ax.set_xlabel("Importancia (Gini)", fontsize=11)
            ax.set_ylabel("Variable predictora", fontsize=11)
            plt.tight_layout()

            ruta_imp = ruta_img / "importancia_variables.png"
            plt.savefig(ruta_imp, dpi=DPI, bbox_inches="tight")
            plt.close()
            archivos_generados.append(str(ruta_imp))
            logger.info("  [4/4] importancia_variables.png guardado")
        else:
            logger.info(
                f"  [4/4] importancia_variables.png omitido "
                f"('{mejor_nombre}' no expone feature_importances_)"
            )
    except Exception as exc:
        logger.error(f"  Error generando importancia de variables: {exc}")

    return archivos_generados


# ──────────────────────────────────────────────────────────────
# 8. GUARDAR MODELO Y METADATA
# ──────────────────────────────────────────────────────────────

def guardar_modelo(
    mejor_modelo,
    mejor_nombre: str,
    mejor_metricas: dict,
    features_usadas: list[str],
    y: pd.Series,
    X_train,
    X_test,
    imputer
) -> tuple[str, str]:
    """
    Guarda el mejor modelo como .pkl y un JSON con metadatos.

    Returns:
        (ruta_pkl, ruta_json)
    """
    ruta_models = Path(CONFIG["models"])
    ruta_models.mkdir(parents=True, exist_ok=True)

    # ── Guardar modelo con joblib
    ruta_pkl = ruta_models / CONFIG["archivo_modelo"]
    joblib.dump({"modelo": mejor_modelo, "imputer": imputer}, str(ruta_pkl))
    logger.info(f"Modelo guardado: {ruta_pkl}")

    # ── Guardar metadata JSON
    metadata = {
        "nombre_modelo":          mejor_nombre,
        "version":                VERSION_SCRIPT,
        "fecha_entrenamiento":    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "variables_utilizadas":   features_usadas,
        "variable_objetivo":      "categoria_calidad",
        "criterio_seleccion":     "F1-score macro",
        "accuracy":               float(mejor_metricas["accuracy"]),
        "precision_macro":        float(mejor_metricas["precision"]),
        "recall_macro":           float(mejor_metricas["recall"]),
        "f1_macro":               float(mejor_metricas["f1"]),
        "total_registros":        int(len(y)),
        "total_registros_train":  int(len(X_train)),
        "total_registros_test":   int(len(X_test)),
        "test_size":              TEST_SIZE,
        "random_state":           RANDOM_STATE,
        "distribucion_clases":    y.value_counts().to_dict(),
        "ruta_modelo":            str(ruta_pkl),
        "categorias":             ORDEN_CATEGORIAS,
    }

    ruta_json = ruta_models / "metadata_modelo_calidad_aire.json"
    with open(ruta_json, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    logger.info(f"Metadata guardado: {ruta_json}")

    return str(ruta_pkl), str(ruta_json)


# ──────────────────────────────────────────────────────────────
# 9. REGISTRO EN SQL SERVER (MetricasModelo)
# ──────────────────────────────────────────────────────────────

def registrar_metricas_sql(
    engine,
    resultados: list[dict],
    mejor_nombre: str,
    features_usadas: list[str],
    X_train, X_test,
    ruta_pkl: str
) -> int:
    """
    Registra las métricas de todos los modelos en la tabla MetricasModelo.
    El mejor modelo se marca como EsModeloActivo = 1.

    Returns:
        Número de registros insertados (0 si falla).
    """
    registros = []
    for r in resultados:
        es_mejor = 1 if r["nombre"] == mejor_nombre else 0
        registros.append({
            "Modelo":             r["nombre"],
            "VersionModelo":      VERSION_SCRIPT,
            "Accuracy":           float(r["accuracy"]),
            "PrecisionScore":     float(r["precision"]),
            "Recall":             float(r["recall"]),
            "F1Score":            float(r["f1"]),
            "TotalRegistrosTrain":int(len(X_train)),
            "TotalRegistrosTest": int(len(X_test)),
            "PorcentajeTest":     float(TEST_SIZE * 100),
            "FeaturesUsadas":     ", ".join(features_usadas),
            "Hiperparametros":    (
                "n_estimators=100, max_depth=None, random_state=42"
                if "Forest" in r["nombre"]
                else "random_state=42"
            ),
            "RutaArchivoModelo":  ruta_pkl if es_mejor else None,
            "Observacion":        (
                f"Fase 5 SIAQ. Entrenado con {len(X_train)} registros. "
                f"Test size: {int(TEST_SIZE*100)}%. "
                f"Criterio de seleccion: F1-score macro. "
                f"{'MODELO SELECCIONADO.' if es_mejor else ''}"
            ),
            "EsModeloActivo":     es_mejor,
        })

    df_metricas = pd.DataFrame(registros)

    try:
        df_metricas.to_sql(
            "MetricasModelo", engine,
            schema="dbo", if_exists="append",
            index=False, chunksize=10
        )
        logger.info(
            f"Metricas registradas en SQL Server: {len(registros)} modelos"
        )
        return len(registros)
    except Exception as exc:
        logger.warning(f"No se pudo registrar en MetricasModelo: {exc}")
        return 0


# ──────────────────────────────────────────────────────────────
# 10. RESUMEN FINAL EN CONSOLA
# ──────────────────────────────────────────────────────────────

def mostrar_resumen(
    resultados: list[dict],
    mejor_nombre: str,
    ruta_pkl: str,
    ruta_json: str,
    archivos_graficos: list[str],
    sql_ok: bool,
    t_seg: float
) -> None:
    """Imprime el resumen final de la ejecución."""
    mejor = next(r for r in resultados if r["nombre"] == mejor_nombre)

    print()
    print("=" * 64)
    print("  SIAQ - Resumen: Entrenamiento del Modelo Predictivo")
    print("=" * 64)
    print()
    print("  TABLA COMPARATIVA DE MODELOS:")
    print(f"  {'Modelo':<25} {'Accuracy':>9} {'F1 Macro':>9} {'Precision':>9} {'Recall':>9}")
    print(f"  {'-'*25} {'-'*9} {'-'*9} {'-'*9} {'-'*9}")
    for r in sorted(resultados, key=lambda x: x["f1"], reverse=True):
        marca = " <-- SELECCIONADO" if r["nombre"] == mejor_nombre else ""
        print(
            f"  {r['nombre']:<25} {r['accuracy']:>9.4f} "
            f"{r['f1']:>9.4f} {r['precision']:>9.4f} {r['recall']:>9.4f}"
            f"{marca}"
        )
    print()
    print(f"  Mejor modelo           : {mejor_nombre}")
    print(f"  Accuracy               : {mejor['accuracy']:.4f}")
    print(f"  F1-score macro         : {mejor['f1']:.4f}")
    print(f"  Precision macro        : {mejor['precision']:.4f}")
    print(f"  Recall macro           : {mejor['recall']:.4f}")
    print()
    print(f"  Modelo guardado en     : {ruta_pkl}")
    print(f"  Metadata guardado en   : {ruta_json}")
    print()
    print("  Graficos generados:")
    for ruta in archivos_graficos:
        print(f"    [OK] {Path(ruta).name}")
    print()
    print(f"  Registro en SQL Server : {'OK' if sql_ok else 'OMITIDO (sin conexion)'}")
    print(f"  Tiempo de ejecucion    : {t_seg:.1f} segundos")
    print()
    estado = "OK" if ruta_pkl and Path(ruta_pkl).exists() else "INCOMPLETO"
    print(f"  Estado: {estado}")
    print()
    print("  Siguiente paso:")
    print("    python scripts/06_generar_predicciones.py")
    print("=" * 64)


# ──────────────────────────────────────────────────────────────
# 11. ORQUESTADOR PRINCIPAL
# ──────────────────────────────────────────────────────────────

def ejecutar_pipeline() -> dict:
    """
    Ejecuta el pipeline completo de entrenamiento del modelo:
    1. Conectar a SQL Server (opcional).
    2. Cargar dataset.
    3. Preparar features.
    4. Dividir datos.
    5. Entrenar y comparar modelos.
    6. Generar gráficos.
    7. Guardar modelo y metadata.
    8. Registrar métricas en SQL Server.
    9. Finalizar auditoría.

    Returns:
        dict con el resumen de la ejecución.
    """
    t_inicio = datetime.now()
    resumen = {
        "mejor_modelo":    None,
        "accuracy":        None,
        "f1":              None,
        "ruta_pkl":        None,
        "ruta_json":       None,
        "graficos":        [],
        "sql_ok":          False,
        "errores":         [],
    }

    logger.info("=" * 60)
    logger.info("SIAQ - Script 05: Entrenamiento del modelo predictivo")
    logger.info(f"Fecha    : {t_inicio.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Version  : {VERSION_SCRIPT}")
    logger.info("=" * 60)

    # ── Paso 1: Intentar conexión SQL Server (no bloquear si falla)
    logger.info("Paso 1/8: Conectando a SQL Server...")
    engine = None
    id_ejecucion = -1
    try:
        from scripts.configuracion import crear_engine
        engine = crear_engine(validar=True)
        id_ejecucion = iniciar_ejecucion(engine, f"test_size={TEST_SIZE}")
        logger.info(f"Ejecucion registrada | IdEjecucion={id_ejecucion}")
    except Exception as exc:
        logger.warning(f"SQL Server no disponible: {exc}")
        logger.warning("El entrenamiento continuara sin registro en SQL Server.")

    # ── Paso 2: Cargar datos
    logger.info("Paso 2/8: Cargando dataset...")
    try:
        df = cargar_datos()
    except Exception as exc:
        logger.error(f"Error cargando datos: {exc}")
        resumen["errores"].append(str(exc))
        if engine and id_ejecucion > 0:
            finalizar_ejecucion(
                engine, id_ejecucion, "Error", 0, 0, 1,
                "Fallo al cargar dataset", str(exc)
            )
        return resumen

    # ── Paso 3: Preparar features y target
    logger.info("Paso 3/8: Preparando features y target...")
    X, y, features_usadas = preparar_features(df)

    # ── Paso 4: Dividir datos
    logger.info("Paso 4/8: Dividiendo datos entrenamiento/prueba...")
    X_train, X_test, y_train, y_test = dividir_datos(X, y)

    # ── Paso 5: Entrenar modelos
    logger.info("Paso 5/8: Entrenando y evaluando modelos...")
    try:
        resultados, mejor_modelo, mejor_nombre, X_test_imp, imputer = entrenar_modelos(
            X_train, X_test, y_train, y_test
        )
    except Exception as exc:
        logger.error(f"Error en entrenamiento: {exc}")
        resumen["errores"].append(str(exc))
        if engine and id_ejecucion > 0:
            finalizar_ejecucion(
                engine, id_ejecucion, "Error", len(df), 0, 1,
                "Fallo en entrenamiento", str(exc)
            )
        return resumen

    mejor_metricas = next(r for r in resultados if r["nombre"] == mejor_nombre)
    resumen["mejor_modelo"] = mejor_nombre
    resumen["accuracy"]     = mejor_metricas["accuracy"]
    resumen["f1"]           = mejor_metricas["f1"]

    # ── Paso 6: Generar gráficos
    logger.info("Paso 6/8: Generando graficos...")
    ruta_img = Path(CONFIG["reports_img"])
    try:
        archivos_graficos = generar_graficos(
            resultados, mejor_nombre, y_test, features_usadas, ruta_img
        )
        resumen["graficos"] = archivos_graficos
    except Exception as exc:
        logger.error(f"Error en graficos: {exc}")
        resumen["errores"].append(str(exc))

    # ── Paso 7: Guardar modelo y metadata
    logger.info("Paso 7/8: Guardando modelo y metadata...")
    try:
        ruta_pkl, ruta_json = guardar_modelo(
            mejor_modelo, mejor_nombre, mejor_metricas,
            features_usadas, y, X_train, X_test_imp, imputer
        )
        resumen["ruta_pkl"]  = ruta_pkl
        resumen["ruta_json"] = ruta_json
    except Exception as exc:
        logger.error(f"Error guardando modelo: {exc}")
        resumen["errores"].append(str(exc))

    # ── Paso 8: Registrar métricas en SQL Server
    logger.info("Paso 8/8: Registrando metricas en SQL Server...")
    if engine:
        try:
            n_registrados = registrar_metricas_sql(
                engine, resultados, mejor_nombre,
                features_usadas, X_train, X_test_imp,
                resumen.get("ruta_pkl", "")
            )
            resumen["sql_ok"] = n_registrados > 0
        except Exception as exc:
            logger.warning(f"Error registrando metricas: {exc}")

    # ── Finalizar auditoría en SQL Server
    if engine and id_ejecucion > 0:
        estado_final = "Error" if resumen["errores"] else "Completado"
        finalizar_ejecucion(
            engine, id_ejecucion,
            estado_final,
            procesados=len(df),
            insertados=len(resultados),
            errores=len(resumen["errores"]),
            mensaje=(
                f"Mejor modelo: {mejor_nombre} | "
                f"Accuracy={mejor_metricas['accuracy']:.4f} | "
                f"F1={mejor_metricas['f1']:.4f}"
            )
        )
        if engine:
            engine.dispose()

    # ── Resumen final
    t_fin = datetime.now()
    t_seg = (t_fin - t_inicio).total_seconds()

    mostrar_resumen(
        resultados,
        mejor_nombre,
        resumen.get("ruta_pkl", ""),
        resumen.get("ruta_json", ""),
        resumen["graficos"],
        resumen["sql_ok"],
        t_seg
    )

    return resumen


# ──────────────────────────────────────────────────────────────
# 12. PUNTO DE ENTRADA
# ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    resultado = ejecutar_pipeline()
    # Salir con código 1 si hubo errores críticos
    hay_error = bool(resultado.get("errores")) or resultado.get("ruta_pkl") is None
    sys.exit(1 if hay_error else 0)
