# Notebook Académico — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Fase:** Fase 7 — Notebook académico  
**Fecha:** 2026-05-06  
**Archivo:** `notebooks/01_analisis_predictivo_calidad_aire.ipynb`

---

## 1. ¿Qué es este notebook?

El notebook `01_analisis_predictivo_calidad_aire.ipynb` es el **entregable académico principal**
del proyecto SIAQ. Integra en un único documento reproducible todo el pipeline de ciencia de datos:
desde la carga del dataset hasta la reflexión ética sobre el uso de inteligencia artificial en
contextos de salud ambiental.

Está diseñado para cumplir dos propósitos simultáneos:

1. **Académico**: documentar el proceso completo con explicaciones en lenguaje académico,
   interpretaciones de resultados y reflexión ética.
2. **Técnico**: ejecutarse sin errores sobre el dataset de ejemplo, regenerando todos los
   gráficos y métricas de forma reproducible.

---

## 2. Estructura del notebook

El notebook está organizado en **22 secciones numeradas** alternando celdas Markdown (narrativa
académica) y celdas de código (lógica ejecutable):

| # | Sección | Tipo(s) | Descripción |
|---|---|---|---|
| 1 | Introducción | Markdown | Contexto de calidad del aire en Quito, justificación del uso de ML |
| 2 | Objetivos | Markdown | Objetivo general + 7 objetivos específicos del sistema SIAQ |
| 3 | Flujo del sistema | Markdown | Diagrama ASCII del pipeline completo + tabla de la BD |
| 4 | Importación de librerías | Código | pandas, numpy, matplotlib, seaborn, sklearn, joblib, json, pathlib |
| 5 | Carga del dataset | Código | Lectura de `dataset_modelo.csv`, validación de nulls, distribución |
| 6 | Descripción del dataset | Markdown | Tabla de 17 variables agrupadas por categoría |
| 7 | Limpieza y procesamiento | Código | Resumen del pipeline de 8 pasos + estadísticas descriptivas |
| 8 | Análisis exploratorio (AED) | Código (6 celdas) | 15 gráficos inline: temporal, estación, mensual, correlación, categorías |
| 9 | Interpretación del AED | Markdown | Análisis narrativo de cada figura con hallazgos clave |
| 10 | Preparación del modelo | Código | Selección de 12 features, split 80/20, imputación con mediana |
| 11 | Entrenamiento de modelos | Código | 4 modelos (DT, RF, LR, KNN) con mismos hiperparámetros que script 05 |
| 12 | Evaluación de modelos | Código (2 celdas) | Tabla comparativa + gráficos + matriz de confusión + classification_report |
| 13 | Selección del mejor modelo | Código | Selección automática por F1-macro + justificación del criterio |
| 14 | Carga del modelo guardado | Código | Carga del `.pkl` y display de metadata JSON completo |
| 15 | Generación de predicciones | Código (2 celdas) | Carga del CSV, distribución de categorías, histograma de confianza |
| 16 | Integración SQL Server | Markdown | Consultas de validación, estructura de la BD, trazabilidad |
| 17 | Resultados principales | Markdown | Tabla de resultados del pipeline completo + observaciones |
| 18 | Reflexión ética | Markdown | 6 dimensiones: datos simulados, sesgo, supervisión, privacidad, responsabilidad, equidad |
| 19 | Limitaciones | Markdown | 8 limitaciones con implicaciones y recomendaciones de superación |
| 20 | Conclusiones | Markdown | 5 conclusiones académicas fundamentadas |
| 21 | Recomendaciones | Markdown | 9 recomendaciones por horizonte temporal (corto/mediano/largo) |
| 22 | Anexos | Markdown | Estructura del repo, scripts, métricas completas, categorías EPA, referencias |

---

## 3. Cómo ejecutar el notebook

### 3.1. Prerrequisitos

Verificar que los siguientes archivos existan antes de ejecutar el notebook:

| Archivo | Cómo generarlo |
|---|---|
| `data/processed/dataset_modelo.csv` | `python scripts/03_limpieza_datos.py --solo-ejemplo` |
| `models/modelo_calidad_aire.pkl` | `python scripts/05_entrenamiento_modelo.py` |
| `models/metadata_modelo_calidad_aire.json` | `python scripts/05_entrenamiento_modelo.py` |
| `data/processed/predicciones_generadas.csv` | `python scripts/06_generar_predicciones.py` |

### 3.2. Abrir el notebook

```bash
# Desde la raíz del proyecto
jupyter notebook notebooks/01_analisis_predictivo_calidad_aire.ipynb

# Alternativamente con JupyterLab
jupyter lab notebooks/01_analisis_predictivo_calidad_aire.ipynb

# O con VS Code (extensión Jupyter)
code notebooks/01_analisis_predictivo_calidad_aire.ipynb
```

### 3.3. Ejecutar todas las celdas

1. `Kernel > Restart & Run All` para ejecutar de inicio a fin.
2. El notebook detecta automáticamente si los archivos de modelo/predicciones no existen
   e imprime advertencias en lugar de fallar con excepción.

---

## 4. Rutas de archivos en el notebook

Todas las rutas son **relativas al directorio `notebooks/`**:

| Variable | Ruta | Descripción |
|---|---|---|
| `RUTA_DATASET` | `../data/processed/dataset_modelo.csv` | Dataset limpio |
| `RUTA_MODELO` | `../models/modelo_calidad_aire.pkl` | Modelo serializado |
| `RUTA_METADATA` | `../models/metadata_modelo_calidad_aire.json` | Metadata del modelo |
| `RUTA_PREDICCIONES` | `../data/processed/predicciones_generadas.csv` | Predicciones generadas |

---

## 5. Gráficos generados inline

El notebook regenera los siguientes gráficos directamente en las celdas (no depende de los
archivos PNG de `reports/img/`):

| Figura | Descripción | Celda |
|---|---|---|
| Fig. 1–2 | Evolución temporal de PM2.5 y PM10 | AED — temporal |
| Fig. 3–4 | Promedio de PM2.5 y PM10 por estación | AED — estación |
| Fig. 5–6 | Promedio mensual de PM2.5 y PM10 | AED — mensual |
| Fig. 7–8 | Relación temperatura/viento vs PM2.5 | AED — meteorología |
| Fig. 9 | Matriz de correlación entre variables numéricas | AED — correlación |
| Fig. 10 | Distribución de categorías de calidad | AED — categorías |
| Fig. 11–12 | Comparación accuracy/F1 de 4 modelos | Evaluación |
| Fig. 13 | Matriz de confusión del mejor modelo | Evaluación |
| Fig. 14–15 | Distribución de categorías predichas + confianza | Predicciones |

---

## 6. Diseño académico: balance Markdown / código

El notebook sigue los principios de la skill `academic-notebook-writing`:

- **Cada gráfico es seguido de una interpretación en Markdown** con hallazgos concretos.
- **Los resultados de evaluación se presentan primero en tabla** y luego en gráfico.
- **La reflexión ética es un capítulo completo** (sección 18) con 6 subsecciones.
- **Las limitaciones son explícitas** y se distinguen de las conclusiones.
- **Las recomendaciones son priorizadas** por horizonte temporal.
- El lenguaje es **académico en español**, con terminología técnica correcta.

---

## 7. Comportamiento sin archivos generados

El notebook está diseñado para no fallar si los archivos generados no existen:

- Si `modelo_calidad_aire.pkl` no existe → imprime advertencia y omite la celda de carga.
- Si `predicciones_generadas.csv` no existe → imprime advertencia y omite los gráficos de predicciones.
- El dataset `dataset_modelo.csv` es **requerido** para ejecutar el notebook completo.

---

## 8. Archivos relacionados

| Archivo | Descripción |
|---|---|
| `notebooks/01_analisis_predictivo_calidad_aire.ipynb` | Notebook principal (este archivo) |
| `scripts/03_limpieza_datos.py` | Genera `dataset_modelo.csv` |
| `scripts/05_entrenamiento_modelo.py` | Genera el modelo `.pkl` y metadata |
| `scripts/06_generar_predicciones.py` | Genera `predicciones_generadas.csv` |
| `docs/analisis_exploratorio.md` | Documentación del AED |
| `docs/modelo_predictivo.md` | Documentación del modelo |
| `docs/predicciones.md` | Documentación de predicciones |
