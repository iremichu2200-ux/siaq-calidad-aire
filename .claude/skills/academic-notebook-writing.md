# Skill: Academic Notebook Writing — SIAQ

## Propósito
Guía operativa para crear notebooks Jupyter académicos de alta calidad para el proyecto SIAQ. El notebook debe ser comprensible, ejecutable y adecuado para evaluación universitaria.

## Cuándo usar esta skill
- Al crear o actualizar `notebooks/01_analisis_predictivo_calidad_aire.ipynb`.
- Al agregar nuevas secciones al notebook.
- Al revisar la calidad académica del notebook.

---

## Pasos

### 1. Estructura del notebook por secciones

Cada sección debe comenzar con una **celda Markdown** de título y descripción, seguida de **celdas de código** con comentarios.

#### Sección 1 — Título e introducción (celda Markdown)

```markdown
# SIAQ: Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito

## Descripción del proyecto

Este notebook presenta el análisis completo de datos históricos de calidad del aire
en Quito, Ecuador. Se aplican técnicas de ciencia de datos y aprendizaje automático
para predecir la categoría de calidad del aire a partir de variables ambientales
y meteorológicas.

**Objetivo:** Predecir la categoría de calidad del aire (Buena, Moderada, Mala,
Muy mala, Peligrosa) usando un modelo de clasificación Random Forest.

**Fuentes de datos:** REMMAQ Quito / NASA POWER / Dataset simulado de ejemplo.

> **Nota:** Este notebook trabaja con datos de ejemplo simulados para demostrar
> el proceso completo del sistema. Los datos reales pueden sustituirse en la
> sección de carga de datos.
```

#### Sección 2 — Importación de librerías (código)

```python
# ============================================================
# SECCIÓN 2: Importación de librerías
# ============================================================
import os
import warnings
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from dotenv import load_dotenv
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                              confusion_matrix, f1_score)

warnings.filterwarnings("ignore")
plt.style.use("seaborn-v0_8-whitegrid")
sns.set_palette("husl")

print("Librerías cargadas correctamente.")
print(f"Pandas: {pd.__version__} | NumPy: {np.__version__}")
```

#### Patrón para celdas con gráficos

Cada gráfico debe ir seguido de una celda Markdown con interpretación:

```markdown
**Interpretación:** [El gráfico muestra que...] [Este patrón indica que...]
[En términos ambientales, esto se debe a que...] [Para el modelo predictivo,
esto implica que...]
```

### 2. Plantilla de análisis exploratorio

```python
# Estadísticas descriptivas
print("=" * 60)
print("ESTADÍSTICAS DESCRIPTIVAS — CONTAMINANTES")
print("=" * 60)
columnas_analizar = ["pm25", "pm10", "co", "no2", "o3", "so2"]
print(df[columnas_analizar].describe().round(3))
```

### 3. Plantilla de gráfico con interpretación

```python
# Gráfico: Evolución de PM2.5 en el tiempo
fig, ax = plt.subplots(figsize=(12, 4))
df_agrupado = df.groupby("fecha")["pm25"].mean().reset_index()
ax.plot(df_agrupado["fecha"], df_agrupado["pm25"], linewidth=1.5, color="#2196F3")
ax.axhline(12.0, color="green", linestyle="--", label="Límite Buena (12 µg/m³)")
ax.axhline(35.4, color="orange", linestyle="--", label="Límite Moderada (35.4 µg/m³)")
ax.set_title("Evolución Temporal del PM2.5 — Promedio Diario", fontsize=14)
ax.set_xlabel("Fecha")
ax.set_ylabel("PM2.5 (µg/m³)")
ax.legend()
plt.tight_layout()
plt.savefig("../reports/img/grafico_pm25_fecha.png", dpi=150, bbox_inches="tight")
plt.show()
```

Celda Markdown siguiente:

```markdown
**Interpretación:** La evolución temporal del PM2.5 muestra [descripción del patrón].
Se observan picos de concentración en [período], lo que podría relacionarse con
[causa ambiental]. Los valores superan el límite de calidad moderada (35.4 µg/m³)
en aproximadamente [X%] de los registros analizados.
```

### 4. Plantilla de reflexión ética

```markdown
## 14. Reflexión Ética sobre el Uso de Inteligencia Artificial en Datos Ambientales

### 14.1. Uso de datos públicos y privacidad

El presente sistema trabaja exclusivamente con datos ambientales de dominio público
provenientes de [fuentes]. Al no incluir datos personales de ciudadanos, el riesgo
de afectación a la privacidad individual es bajo. Sin embargo, el uso de datos
georreferenciados por estación podría, en contextos particulares, derivar en
análisis que afecten indirectamente a comunidades específicas.

### 14.2. Transparencia del modelo

El modelo Random Forest utilizado es un modelo de conjunto (ensemble) que, si bien
ofrece alta precisión, presenta menor interpretabilidad que modelos simples como
el árbol de decisión. Para garantizar transparencia, este sistema incluye el
análisis de importancia de variables, que permite identificar qué contaminantes
y factores meteorológicos tienen mayor influencia en las predicciones.

### 14.3. Sesgos y limitaciones

El modelo fue entrenado con datos de estaciones específicas de Quito. Esto implica
que las predicciones pueden ser menos precisas para zonas no cubiertas por la red
de monitoreo. Adicionalmente, si los datos históricos contienen períodos con
equipos defectuosos o estaciones inactivas, el modelo puede aprender patrones
sesgados por esas inconsistencias.

### 14.4. Supervisión humana

Las predicciones generadas por este sistema son estimaciones estadísticas basadas
en patrones históricos. No deben utilizarse como única fuente de decisión en
situaciones de emergencia ambiental o políticas públicas. Se recomienda que los
resultados sean interpretados y validados por técnicos ambientales con conocimiento
del contexto local.

### 14.5. Responsabilidad y uso responsable

El sistema SIAQ es un prototipo académico. Su uso en contextos reales requeriría
validación adicional, actualización constante de datos y supervisión institucional.
La inteligencia artificial en problemas socioambientales puede apoyar la toma de
decisiones, pero no puede reemplazar el criterio humano ni la responsabilidad
institucional en la gestión de la calidad del aire.
```

---

## Buenas prácticas

- Separar claramente con `# ===` los bloques de código dentro de celdas largas.
- Cada sección del notebook debe poder ejecutarse de forma incremental.
- Los gráficos deben guardarse en `reports/img/` además de mostrarse en el notebook.
- Usar `print()` para mostrar resúmenes al final de cada sección.
- El notebook no debe contener credenciales hardcodeadas.
- Las rutas deben ser relativas al directorio del notebook (`../data/`).
- Incluir la versión de las librerías en la sección de imports.

---

## Errores comunes

| Error | Causa probable | Solución |
|---|---|---|
| `FileNotFoundError` al leer CSV | Ruta relativa incorrecta | Usar `../data/sample/` desde notebooks/ |
| `ModuleNotFoundError` | Librería no instalada | Ejecutar `pip install -r requirements.txt` |
| Gráfico no se guarda | Carpeta `reports/img/` no existe | Crear con `os.makedirs(..., exist_ok=True)` |
| Kernel muere | Dataset muy grande en memoria | Usar `nrows` al leer o el dataset de muestra |
| `UserWarning: style not found` | Versión seaborn diferente | Usar `seaborn-v0_8-whitegrid` o `default` |

---

## Checklist de finalización

- [ ] El notebook tiene al menos 15 secciones claramente tituladas.
- [ ] Cada gráfico tiene celda Markdown con interpretación.
- [ ] La reflexión ética tiene al menos 5 subsecciones.
- [ ] Las conclusiones responden a los objetivos del proyecto.
- [ ] El notebook ejecuta de inicio a fin sin errores.
- [ ] No contiene contraseñas ni tokens.
- [ ] Los gráficos se exportan a `reports/img/`.
- [ ] El lenguaje es español académico.
- [ ] Se incluye dataset de ejemplo como alternativa a datos reales.
