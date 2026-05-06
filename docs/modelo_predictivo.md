# Modelo Predictivo — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Fase:** Fase 5 — Modelo predictivo  
**Fecha:** 2026-05-05  
**Script asociado:** `scripts/05_entrenamiento_modelo.py`  
**Modelo guardado:** `models/modelo_calidad_aire.pkl`  
**Metadata:** `models/metadata_modelo_calidad_aire.json`

---

## 1. ¿Qué es un modelo predictivo?

Un modelo predictivo es un algoritmo matemático entrenado con datos históricos para estimar el valor de una variable en situaciones nuevas. En el contexto del aprendizaje automático supervisado, el modelo "aprende" patrones a partir de un conjunto de ejemplos conocidos (datos de entrenamiento) y luego aplica esos patrones para hacer predicciones sobre datos que no ha visto antes (datos de prueba).

En el proyecto SIAQ, el modelo predictivo es un clasificador: a partir de variables ambientales y meteorológicas, predice en qué **categoría de calidad del aire** se encontraría una medición determinada.

---

## 2. ¿Qué variable se está prediciendo?

**Variable objetivo:** `categoria_calidad`

La variable objetivo tiene 5 posibles valores (clases):

| Categoría | Rango de PM2.5 base (µg/m³) | Descripción |
|---|---|---|
| Buena | ≤ 12.0 | Bajo nivel de contaminación |
| Moderada | 12.01 – 35.4 | Riesgo para personas sensibles |
| Mala | 35.41 – 55.4 | Riesgo para grupos sensibles |
| Muy mala | 55.41 – 150.4 | Riesgo alto para la población |
| Peligrosa | > 150.4 | Riesgo grave para la salud |

La variable objetivo fue construida en el pipeline de limpieza de datos (script `03_limpieza_datos.py`) usando los umbrales del índice EPA para PM2.5.

---

## 3. Variables predictoras utilizadas

Las siguientes 12 variables se usan como entrada al modelo:

| # | Variable | Tipo | Fuente | Justificación |
|---|---|---|---|---|
| 1 | `pm10` | float | Medición directa | Correlacionado positivamente con PM2.5 |
| 2 | `co` | float | Medición directa | Indicador de combustión vehicular e industrial |
| 3 | `no2` | float | Medición directa | Precursor de ozono, relacionado con tráfico |
| 4 | `o3` | float | Medición directa | Contaminante secundario, reacciona con NO2 |
| 5 | `so2` | float | Medición directa | Indicador de combustión de combustibles fósiles |
| 6 | `temperatura` | float | Meteorológica | Afecta la estabilidad atmosférica |
| 7 | `humedad` | float | Meteorológica | Influye en la dispersión de partículas |
| 8 | `velocidad_viento` | float | Meteorológica | Dispersa o concentra contaminantes |
| 9 | `precipitacion` | float | Meteorológica | El lavado atmosférico reduce partículas |
| 10 | `radiacion_solar` | float | Meteorológica | Genera O3 troposférico secundario |
| 11 | `mes` | int | Derivada de fecha | Captura estacionalidad (temporadas secas/lluviosas) |
| 12 | `anio` | int | Derivada de fecha | Captura tendencias interanuales |

**Importante:** `pm25` se excluye deliberadamente de las variables predictoras para evitar **data leakage**. La variable objetivo `categoria_calidad` fue construida directamente a partir de `pm25`, por lo que incluirla como feature generaría una "trampa" que inflaría artificialmente las métricas sin capacidad de generalización real.

---

## 4. Modelos entrenados

Se entrenaron y compararon 4 modelos de clasificación con scikit-learn:

| Modelo | Clase Python | Parámetros clave | Requiere escala |
|---|---|---|---|
| Árbol de Decisión | `DecisionTreeClassifier` | `max_depth=15, random_state=42` | No |
| Random Forest | `RandomForestClassifier` | `n_estimators=100, random_state=42` | No |
| Regresión Logística | `LogisticRegression` (+ `StandardScaler`) | `max_iter=2000, random_state=42` | Sí |
| KNN | `KNeighborsClassifier` (+ `StandardScaler`) | `n_neighbors=5` | Sí |

Los modelos que requieren escala (Regresión Logística y KNN) se envuelven en un `Pipeline` de scikit-learn con `StandardScaler`, lo que garantiza que el escalado se aprenda solo con los datos de entrenamiento y se aplique correctamente al conjunto de prueba, evitando contaminación de datos.

---

## 5. ¿Por qué se comparan varios modelos?

Comparar múltiples modelos es una práctica fundamental en machine learning porque:

1. **No existe un modelo universalmente superior**: cada algoritmo tiene fortalezas y debilidades dependiendo de la naturaleza de los datos.
2. **Permite seleccionar objetivamente el mejor**: en lugar de asumir que un modelo es mejor, se demuestra con métricas.
3. **Aumenta la confianza en el resultado**: si varios modelos coinciden en el desempeño, la predicción es más robusta.
4. **Es metodológicamente riguroso**: en un proyecto académico, documentar la comparación de modelos es un requisito de calidad científica.

Los modelos seleccionados representan cuatro enfoques algorítmicos distintos:
- **Árbol de Decisión**: modelo simple, altamente interpretable, propenso a overfitting.
- **Random Forest**: ensamble de árboles, más robusto al overfitting, con importancia de features.
- **Regresión Logística**: modelo lineal probabilístico, buena línea de base.
- **KNN**: modelo basado en distancia, no paramétrico, sensible a la escala.

---

## 6. Qué significan Accuracy, Precision, Recall y F1-score

### Accuracy (Exactitud)
Proporción de predicciones correctas sobre el total de predicciones.

```
Accuracy = Predicciones correctas / Total de predicciones
```

**Limitación**: puede ser engañosa en datasets desbalanceados. Si el 72% de los registros son "Moderada", un modelo que siempre prediga "Moderada" tendría accuracy del 72% sin aprender nada útil.

### Precision (Precisión)
De todos los registros que el modelo predice como clase X, ¿cuántos realmente son clase X?

```
Precision = Verdaderos Positivos / (Verdaderos Positivos + Falsos Positivos)
```

Alta precision significa pocas falsas alarmas. Importante cuando el costo de un falso positivo es alto.

### Recall (Sensibilidad)
De todos los registros que realmente son clase X, ¿cuántos detecta el modelo?

```
Recall = Verdaderos Positivos / (Verdaderos Positivos + Falsos Negativos)
```

Alto recall significa que el modelo detecta la mayoría de los casos reales. Importante cuando el costo de un falso negativo es alto (por ejemplo, no detectar una condición peligrosa).

### F1-score
Media armónica entre Precision y Recall. Equilibra ambas métricas en un solo valor.

```
F1-score = 2 × (Precision × Recall) / (Precision + Recall)
```

El F1-score es especialmente útil cuando el dataset está desbalanceado, ya que penaliza tanto los falsos positivos como los falsos negativos.

---

## 7. ¿Por qué se usa F1-score macro como criterio principal?

En SIAQ se usa **F1-score macro** como criterio de selección del mejor modelo por tres razones:

1. **Dataset desbalanceado**: la categoría "Muy mala" tiene muy pocos registros. Usar accuracy favorecería modelos que la ignoran. El F1-score macro trata todas las clases con el mismo peso, incluyendo las minoritarias.

2. **Consecuencias asimétricas**: en el contexto ambiental, no detectar una condición "Mala" o "Muy mala" tiene consecuencias más graves que reportar una falsa alarma. El F1-score equilibra la penalización de ambos tipos de error.

3. **Comparación justa entre clases**: el promedio "macro" calcula el F1 de cada clase por separado y luego promedia, sin importar cuántos ejemplos tiene cada clase. Esto es más justo que "weighted" cuando nos interesa el comportamiento en todas las clases.

---

## 8. Cómo interpretar la matriz de confusión

La matriz de confusión (`reports/img/matriz_confusion_modelo.png`) muestra:
- **Filas**: valores reales de la categoría de calidad del aire.
- **Columnas**: valores predichos por el modelo.
- **Diagonal principal**: predicciones correctas.
- **Celdas fuera de la diagonal**: errores del modelo.

**Ejemplo de lectura:**
```
           Buena   Mala   Moderada   Muy mala
Buena        40      0       3           0     ← 40 bien clasificadas, 3 mal como Moderada
Mala          0     11       0           0     ← 11 perfectas
Moderada      1      1     125           0     ← 125 bien, 2 mal clasificadas
Muy mala      0      0       1           0     ← 1 mal (muy pocos datos para aprender)
```

Un modelo perfecto tendría todos los valores en la diagonal principal y ceros en el resto. Los errores comunes suelen ocurrir entre clases adyacentes (por ejemplo, confundir "Moderada" con "Buena") ya que sus valores de PM2.5 están en los límites del umbral.

---

## 9. Cómo interpretar la importancia de variables

El gráfico `reports/img/importancia_variables.png` (disponible cuando el mejor modelo es un árbol de decisión o Random Forest) muestra la **importancia Gini** de cada variable predictora.

La importancia Gini mide cuánto contribuye cada variable a reducir la impureza de las hojas del árbol. Una importancia más alta significa que la variable es más decisiva para separar las clases.

**Lectura del gráfico:**
- Las variables más largas (a la derecha) son las más importantes.
- Las variables de contaminantes (pm10, co, no2) suelen dominar.
- Las variables meteorológicas (velocidad_viento, humedad) tienen importancia secundaria.
- Si `mes` tiene alta importancia, indica que hay estacionalidad en los datos.

> Nota: Si el mejor modelo seleccionado es Regresión Logística o KNN, este gráfico no se genera, ya que estos algoritmos no exponen importancia de variables de la misma forma.

---

## 10. Limitaciones del modelo

| Limitación | Descripción | Implicación |
|---|---|---|
| **Datos de ejemplo simulados** | El dataset fue generado con distribuciones simuladas | Las métricas pueden no reflejar condiciones reales de Quito |
| **Desbalance de clases** | Solo 1 registro de "Muy mala" | El modelo no puede aprender bien esta clase |
| **Sin datos temporales reales** | No hay series de tiempo reales de REMMAQ | La estacionalidad capturada es simulada |
| **Escala geográfica limitada** | Solo 7 estaciones de Quito | No generalizable a otras ciudades sin reentrenamiento |
| **Modelo estático** | Se entrena una vez con datos históricos | No se actualiza con mediciones nuevas automáticamente |
| **Sin validación cruzada** | Se usa una sola partición 80/20 | Las métricas pueden variar con otro seed |
| **pm25 excluido** | Se previene data leakage excluyendo pm25 | Algunas señales físicas útiles se pierden |

---

## 11. Consideraciones éticas del uso de predicciones ambientales

El sistema SIAQ genera predicciones sobre la calidad del aire en Quito. El uso de estas predicciones conlleva responsabilidades éticas importantes:

### 11.1. Las predicciones son estimaciones, no verdades
El modelo predice con base en patrones estadísticos históricos. Condiciones ambientales inusuales (erupciones volcánicas, incendios forestales, eventos industriales) pueden romper estos patrones. **Las predicciones no deben usarse como única fuente de decisión en situaciones de emergencia ambiental.**

### 11.2. El desbalance de clases es un sesgo incorporado
El modelo fue entrenado con datos donde "Moderada" representa el 72.6% de los registros. Esto lo hace más capaz de predecir esa clase, pero menos capaz de detectar condiciones raras como "Muy mala" o "Peligrosa". En términos éticos, **el sistema es menos útil precisamente cuando más importa**: en los momentos de mayor peligro ambiental.

### 11.3. Transparencia del proceso
Este proyecto documenta explícitamente qué variables se usaron, qué se excluyó (pm25 por data leakage), cómo se midió el desempeño y cuáles son las limitaciones. Esta transparencia es un requisito ético básico para cualquier sistema de IA que pueda influir en decisiones públicas.

### 11.4. Supervisión humana obligatoria
Las predicciones del sistema deben ser revisadas por técnicos ambientales con conocimiento del contexto local antes de ser comunicadas al público o utilizadas en decisiones de política pública.

### 11.5. Responsabilidad institucional
Si este sistema se implementara en un entorno real, la institución que lo opere (Municipio de Quito, FONAG, REMMAQ) sería responsable de mantenerlo actualizado, validarlo periódicamente y establecer mecanismos de revisión de sus predicciones.

---

## 12. Resultados del entrenamiento

| Modelo | Accuracy | F1 Macro | Precision Macro | Recall Macro |
|---|---:|---:|---:|---:|
| Árbol de Decisión | 0.9670 | 0.7105 | 0.7135 | 0.7079 |
| **Random Forest** | **0.9835** | 0.7224 | 0.7234 | 0.7215 |
| **Regresión Logística** | 0.9725 | **0.7233** | 0.7173 | 0.7306 |
| KNN | 0.8846 | 0.6316 | 0.6830 | 0.6037 |

**Modelo seleccionado:** Regresión Logística (F1-score macro = 0.7233)

Nota: La diferencia de F1-score entre Regresión Logística y Random Forest es mínima (0.0009). Ambos son candidatos técnicamente equivalentes. El modelo seleccionado automáticamente es Regresión Logística por tener el F1-score macro más alto. El Random Forest tiene el mayor Accuracy (0.9835) y es el recomendado por el agente ml-engineer cuando se requiere interpretabilidad de variables (feature importances).

---

## 13. Ejecución

```bash
# Paso previo: asegurarse de tener el dataset procesado
python scripts/03_limpieza_datos.py --solo-ejemplo

# Ejecutar el entrenamiento
python scripts/05_entrenamiento_modelo.py
```

Los archivos se generan automáticamente:
- `models/modelo_calidad_aire.pkl` — modelo guardado con joblib
- `models/metadata_modelo_calidad_aire.json` — metadatos del entrenamiento
- `reports/img/matriz_confusion_modelo.png` — evaluación del mejor modelo
- `reports/img/comparacion_modelos_accuracy.png` — comparación visual de accuracy
- `reports/img/comparacion_modelos_f1.png` — comparación visual de F1-score
- `reports/img/importancia_variables.png` — si el modelo expone feature_importances_
