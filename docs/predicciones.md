# Predicciones — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Fase:** Fase 6 — Predicciones y almacenamiento  
**Fecha:** 2026-05-06  
**Script asociado:** `scripts/06_generar_predicciones.py`  
**CSV generado:** `data/processed/predicciones_generadas.csv`  
**Tabla SQL Server:** `dbo.Predicciones`

---

## 1. ¿Qué es una predicción dentro del sistema SIAQ?

Una predicción en SIAQ es la estimación automática de la categoría de calidad del aire para una fecha y estación de monitoreo específicas, realizada por el modelo de aprendizaje automático entrenado en la Fase 5.

El sistema no predice valores numéricos continuos de PM2.5 u otros contaminantes. Predice la **categoría de calidad del aire** (variable discreta de 5 clases), que resume el nivel de riesgo para la salud según los umbrales del índice EPA para PM2.5.

Las predicciones en SIAQ son de tipo **backtest**: se aplican sobre el mismo conjunto de datos históricos usado en el análisis. Esto permite:

- Comparar la categoría predicha con la categoría real observada.
- Evaluar el comportamiento del modelo a lo largo del tiempo.
- Identificar períodos o estaciones donde el modelo tiene menor precisión.

> En una implementación real, el modelo se aplicaría sobre datos nuevos no vistos para generar predicciones futuras.

---

## 2. ¿Qué modelo genera las predicciones?

Las predicciones son generadas por el modelo seleccionado automáticamente en la Fase 5 como el de mayor F1-score macro:

| Atributo | Valor |
|---|---|
| Modelo | Regresión Logística (`LogisticRegression + StandardScaler`) |
| F1-score macro | 0.7233 |
| Accuracy | 0.9725 |
| Registros de entrenamiento | 728 (80% del dataset) |
| Registros de prueba | 182 (20% del dataset) |
| Archivo | `models/modelo_calidad_aire.pkl` |
| Metadata | `models/metadata_modelo_calidad_aire.json` |

El modelo fue guardado como un dict joblib con dos componentes:
- `"modelo"` — El Pipeline de scikit-learn (StandardScaler + LogisticRegression).
- `"imputer"` — El SimpleImputer(strategy="median") entrenado con los datos de entrenamiento.

Para más detalles sobre el entrenamiento y comparación de modelos, ver `docs/modelo_predictivo.md`.

---

## 3. ¿Qué variables se usan como entrada?

El modelo utiliza las mismas 12 variables con las que fue entrenado (indicadas en `models/metadata_modelo_calidad_aire.json`):

| # | Variable | Tipo | Descripción |
|---|---|---|---|
| 1 | `pm10` | float | Material particulado grueso (µg/m³) |
| 2 | `co` | float | Monóxido de carbono (ppm) |
| 3 | `no2` | float | Dióxido de nitrógeno (µg/m³) |
| 4 | `o3` | float | Ozono troposférico (µg/m³) |
| 5 | `so2` | float | Dióxido de azufre (µg/m³) |
| 6 | `temperatura` | float | Temperatura diaria (°C) |
| 7 | `humedad` | float | Humedad relativa (%) |
| 8 | `velocidad_viento` | float | Velocidad del viento (m/s) |
| 9 | `precipitacion` | float | Precipitación diaria (mm) |
| 10 | `radiacion_solar` | float | Radiación solar global (W/m²) |
| 11 | `mes` | int | Mes de la fecha (1–12, derivado de `fecha`) |
| 12 | `anio` | int | Año de la fecha (derivado de `fecha`) |

**Variable excluida:** `pm25` — Se excluye deliberadamente para evitar *data leakage*, ya que la variable objetivo `categoria_calidad` fue construida directamente a partir de `pm25`.

---

## 4. ¿Qué significa la categoría predicha?

La columna `categoria_predicha` contiene la estimación del modelo sobre el nivel de calidad del aire para esa fecha y estación. Las categorías siguen los umbrales EPA para PM2.5:

| Categoría | PM2.5 referencial (µg/m³) | Riesgo para la salud |
|---|---|---|
| **Buena** | ≤ 12.0 | Bajo. Condición óptima. |
| **Moderada** | 12.01 – 35.4 | Aceptable, posible riesgo para personas muy sensibles. |
| **Mala** | 35.41 – 55.4 | Riesgo para grupos sensibles (niños, adultos mayores, asmáticos). |
| **Muy mala** | 55.41 – 150.4 | Riesgo para la población general. |
| **Peligrosa** | > 150.4 | Riesgo grave. Emergencia ambiental. |

### Resultado del modelo sobre el dataset de ejemplo (910 predicciones)

| Categoría | Predicciones | % |
|---|---:|---:|
| Moderada | 670 | 73.6% |
| Buena | 164 | 18.0% |
| Mala | 76 | 8.4% |
| Muy mala | 0 | 0.0% |
| Peligrosa | 0 | 0.0% |

El modelo concentra sus predicciones en "Moderada" y "Buena", lo cual es coherente con la distribución real del dataset (dominada por la categoría "Moderada" con 72.6% de registros). Las clases minoritarias ("Muy mala", "Peligrosa") no se predicen, ya que el dataset de entrenamiento tiene un solo registro de "Muy mala" y ninguno de "Peligrosa".

---

## 5. ¿Qué significa la confianza de predicción?

La columna `confianza_prediccion` representa la **probabilidad máxima asignada por el modelo** a la clase predicha. Es el valor de `predict_proba` para la clase ganadora.

| Rango de confianza | Interpretación |
|---|---|
| ≥ 0.90 | Predicción de alta certeza |
| 0.70 – 0.89 | Predicción moderadamente segura |
| 0.50 – 0.69 | Predicción cercana al límite de decisión |
| < 0.50 | No ocurre (por definición de `max(predict_proba)`) |

### Estadísticas de confianza para el dataset de ejemplo

| Estadística | Valor |
|---|---:|
| Confianza promedio | 0.9365 |
| Confianza mínima | 0.5014 |
| Confianza máxima | 1.0000 |

Una confianza alta (> 0.90) indica que el modelo está seguro de su predicción. Una confianza cercana a 0.50 indica que el registro se encuentra en la frontera entre dos categorías, generalmente entre categorías adyacentes (ej. "Buena" vs "Moderada").

La confianza promedio de 0.9365 indica que el modelo hace predicciones seguras en la mayoría de los registros del dataset de ejemplo.

---

## 6. ¿Cómo se almacenan las predicciones en SQL Server?

Las predicciones se registran en la tabla `dbo.Predicciones` de la base de datos `SIAQ_CalidadAire`.

### Columnas de la tabla Predicciones

| Columna | Tipo | Descripción |
|---|---|---|
| `IdPrediccion` | BIGINT IDENTITY | Clave primaria auto-incremental |
| `FechaPrediccion` | DATE | Fecha de la medición evaluada |
| `IdEstacion` | INT | FK a dbo.Estaciones |
| `CategoriaPredicha` | NVARCHAR(50) | Categoría estimada por el modelo |
| `ValorPM25Predicho` | DECIMAL(10,4) | Valor de PM2.5 del registro (no una predicción de PM2.5) |
| `Probabilidad` | DECIMAL(6,4) | Confianza de la predicción (max predict_proba) |
| `ModeloUtilizado` | NVARCHAR(100) | Nombre del modelo que generó la predicción |
| `VersionModelo` | NVARCHAR(50) | Versión del script de entrenamiento |
| `IdMetrica` | INT | FK a dbo.MetricasModelo (trazabilidad del modelo) |
| `TipoPrediccion` | NVARCHAR(50) | "batch" para predicciones históricas masivas |
| `Validada` | BIT | 0 = no validada manualmente |
| `CategoriaReal` | NVARCHAR(50) | Categoría observada en los datos reales (para comparación) |
| `FechaGeneracion` | DATETIME2 | Timestamp de cuando se generó la predicción |

### Deduplicación

El script evita insertar duplicados verificando que no exista ya una combinación `(FechaPrediccion, IdEstacion, ModeloUtilizado)` antes de insertar. Si se ejecuta el script por segunda vez, los registros existentes se omiten automáticamente.

---

## 7. ¿Cómo validar los resultados?

### Desde SQL Server Management Studio (SSMS)

```sql
USE SIAQ_CalidadAire;

-- Total de predicciones almacenadas
SELECT COUNT(*) AS TotalPredicciones FROM dbo.Predicciones;

-- Distribución por categoría predicha
SELECT CategoriaPredicha, COUNT(*) AS Total,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS Porcentaje
FROM dbo.Predicciones
GROUP BY CategoriaPredicha
ORDER BY Total DESC;

-- Predicciones con su categoría real (para calcular accuracy propio)
SELECT
    p.FechaPrediccion,
    e.NombreEstacion,
    p.CategoriaPredicha,
    p.CategoriaReal,
    CASE WHEN p.CategoriaPredicha = p.CategoriaReal THEN 'CORRECTO' ELSE 'INCORRECTO' END AS Resultado,
    ROUND(p.Probabilidad, 4) AS Confianza
FROM dbo.Predicciones p
INNER JOIN dbo.Estaciones e ON p.IdEstacion = e.IdEstacion
ORDER BY p.FechaPrediccion DESC;

-- Accuracy de las predicciones (solo registros con categoría real)
SELECT
    SUM(CASE WHEN CategoriaPredicha = CategoriaReal THEN 1 ELSE 0 END) AS Correctas,
    COUNT(*) AS Total,
    ROUND(
        SUM(CASE WHEN CategoriaPredicha = CategoriaReal THEN 1.0 ELSE 0 END) / COUNT(*),
    4) AS Accuracy
FROM dbo.Predicciones
WHERE CategoriaReal IS NOT NULL;
```

### Desde Python

```python
import pandas as pd
df = pd.read_csv("data/processed/predicciones_generadas.csv")

# Comparar categoría predicha vs real
exactas = (df["categoria_predicha"] == df["categoria_real"]).sum()
print(f"Accuracy sobre dataset completo: {exactas / len(df):.4f}")

# Distribución de categorías predichas
print(df["categoria_predicha"].value_counts())

# Confianza estadística
print(df["confianza_prediccion"].describe())
```

---

## 8. Limitaciones de las predicciones

| Limitación | Descripción | Implicación |
|---|---|---|
| **Dataset de ejemplo simulado** | Las predicciones son sobre datos simulados, no mediciones reales de REMMAQ | Las métricas no reflejan condiciones reales de Quito |
| **Backtest histórico** | El modelo se aplica sobre los mismos datos con los que fue evaluado | No es una predicción futura real |
| **Sesgo hacia "Moderada"** | 73.6% de predicciones son "Moderada" por la distribución del dataset | El modelo tiene poca capacidad para detectar "Muy mala" o "Peligrosa" |
| **Ausencia de clases extremas** | El modelo no predice "Muy mala" ni "Peligrosa" con los datos actuales | Solo hay 1 registro de "Muy mala" y 0 de "Peligrosa" en el dataset |
| **Sin predicción temporal** | El modelo no captura autocorrelaciones temporales (series de tiempo) | Registros del mismo día en distintas estaciones son predichos independientemente |
| **Confianza no calibrada** | La confianza de predict_proba no ha sido calibrada con CalibratedClassifierCV | Los valores de probabilidad pueden estar sobreestimados |

---

## 9. Consideraciones éticas sobre el uso de predicciones ambientales

### 9.1. Las predicciones no reemplazan mediciones reales

El sistema SIAQ genera estimaciones estadísticas basadas en patrones históricos. **Ninguna predicción del sistema debe usarse como sustituto de las mediciones en tiempo real de las estaciones REMMAQ** en situaciones de alerta ambiental.

### 9.2. El sesgo de clase es un riesgo ético

El sistema es **menos preciso en las categorías más peligrosas** ("Muy mala", "Peligrosa") precisamente cuando más importa. Con el dataset actual, el modelo no puede aprender estas clases por falta de ejemplos. Este sesgo debe comunicarse explícitamente a cualquier tomador de decisiones que use el sistema.

### 9.3. Transparencia del origen de los datos

Los datos del dataset de ejemplo son simulados con distribuciones plausibles para Quito, pero no son mediciones reales de REMMAQ. Las predicciones generadas no representan condiciones históricas reales de la ciudad.

### 9.4. Supervisión humana obligatoria

Cualquier uso de las predicciones del sistema en comunicados públicos, políticas de salud o alertas ambientales **debe ser validado por técnicos especializados en calidad del aire** con conocimiento del contexto local de Quito.

### 9.5. Actualización periódica del modelo

El modelo fue entrenado una sola vez con datos de 2021-2023. Sin reentrenamiento periódico con datos actualizados, su capacidad predictiva se degradará con el tiempo. La institución que opere el sistema es responsable de mantenerlo actualizado.

---

## 10. Ejecución

```bash
# Paso previo: generar el dataset limpio (si no existe)
python scripts/03_limpieza_datos.py --solo-ejemplo

# Paso previo: entrenar el modelo (si no existe el .pkl)
python scripts/05_entrenamiento_modelo.py

# Generar predicciones y guardar en CSV + SQL Server
python scripts/06_generar_predicciones.py
```

Los archivos generados:
- `data/processed/predicciones_generadas.csv` — CSV con todas las predicciones
- SQL Server: `dbo.Predicciones` — tabla con las 910 predicciones
- SQL Server: `dbo.EjecucionesProceso` — registro de auditoría del proceso

---

## 11. Archivos relacionados

| Archivo | Descripción |
|---|---|
| `scripts/06_generar_predicciones.py` | Script principal de predicciones |
| `scripts/05_entrenamiento_modelo.py` | Script que genera el modelo usado |
| `models/modelo_calidad_aire.pkl` | Modelo serializado (Pipeline + imputer) |
| `models/metadata_modelo_calidad_aire.json` | Metadatos del modelo entrenado |
| `data/processed/predicciones_generadas.csv` | CSV de predicciones generadas |
| `docs/modelo_predictivo.md` | Documentación del modelo predictivo |
| `database/05_consultas_validacion.sql` | Consultas de validación incluyendo Sección H |
