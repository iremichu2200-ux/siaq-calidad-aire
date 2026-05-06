# Análisis Exploratorio de Datos — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Fase:** Fase 4 — Análisis exploratorio y visualizaciones  
**Fecha:** 2026-05-05  
**Script asociado:** `scripts/07_visualizaciones.py`  
**Salida:** `reports/img/`

---

## 1. ¿Qué es el análisis exploratorio de datos?

El análisis exploratorio de datos (AED o EDA, por sus siglas en inglés *Exploratory Data Analysis*) es el proceso de examinar un conjunto de datos antes de aplicar modelos predictivos. Su objetivo es entender la distribución de las variables, detectar valores atípicos, identificar patrones y relaciones entre variables, y formular hipótesis sobre el fenómeno que se está estudiando.

En el contexto del proyecto SIAQ, el análisis exploratorio permite responder preguntas como:

- ¿Cuál es la estación de monitoreo con mayor contaminación en Quito?
- ¿Existe algún patrón estacional en las concentraciones de PM2.5 y PM10?
- ¿Hay relación entre las condiciones meteorológicas y la calidad del aire?
- ¿Qué tan balanceado está el dataset en términos de categorías de calidad del aire?

El AED es una etapa indispensable antes de entrenar cualquier modelo de aprendizaje automático, ya que permite diseñar mejores estrategias de preprocesamiento y selección de características.

---

## 2. Variables analizadas

El dataset utilizado es `data/processed/dataset_modelo.csv`, con 910 registros y 17 columnas. Las variables se agrupan en tres categorías:

### 2.1. Variables de identificación

| Variable | Tipo | Descripción |
|---|---|---|
| `fecha` | date | Fecha de la medición (formato YYYY-MM-DD) |
| `estacion` | string | Nombre de la estación REMMAQ |
| `ciudad` | string | Ciudad de monitoreo (Quito) |

### 2.2. Variables de contaminantes atmosféricos

| Variable | Tipo | Unidad | Descripción |
|---|---|---|---|
| `pm25` | float | µg/m³ | Material particulado fino (diámetro < 2.5 µm) |
| `pm10` | float | µg/m³ | Material particulado grueso (diámetro < 10 µm) |
| `co` | float | ppm | Monóxido de carbono |
| `no2` | float | µg/m³ | Dióxido de nitrógeno |
| `o3` | float | µg/m³ | Ozono troposférico |
| `so2` | float | µg/m³ | Dióxido de azufre |

### 2.3. Variables meteorológicas

| Variable | Tipo | Unidad | Descripción |
|---|---|---|---|
| `temperatura` | float | °C | Temperatura promedio diaria |
| `temperatura_max` | float | °C | Temperatura máxima diaria |
| `temperatura_min` | float | °C | Temperatura mínima diaria |
| `humedad` | float | % | Humedad relativa |
| `velocidad_viento` | float | m/s | Velocidad del viento |
| `precipitacion` | float | mm | Precipitación acumulada |
| `radiacion_solar` | float | W/m² | Radiación solar incidente |

### 2.4. Variable objetivo

| Variable | Tipo | Valores posibles |
|---|---|---|
| `categoria_calidad` | string categórico | Buena, Moderada, Mala, Muy mala, Peligrosa |

La variable objetivo se construyó a partir del valor de PM2.5 usando los umbrales del índice EPA:

| Categoría | Rango PM2.5 (µg/m³) |
|---|---|
| Buena | ≤ 12.0 |
| Moderada | 12.01 – 35.4 |
| Mala | 35.41 – 55.4 |
| Muy mala | 55.41 – 150.4 |
| Peligrosa | > 150.4 |

---

## 3. Gráficos generados

El script `scripts/07_visualizaciones.py` genera 10 visualizaciones guardadas en `reports/img/`:

| N° | Archivo | Tipo de gráfico | Variable(s) principal(es) |
|---|---|---|---|
| 1 | `evolucion_pm25.png` | Línea temporal | PM2.5 vs fecha |
| 2 | `evolucion_pm10.png` | Línea temporal | PM10 vs fecha |
| 3 | `promedio_pm25_estacion.png` | Barras horizontales | PM2.5 promedio por estación |
| 4 | `promedio_pm10_estacion.png` | Barras horizontales | PM10 promedio por estación |
| 5 | `promedio_mensual_pm25.png` | Barras + línea | PM2.5 mensual |
| 6 | `promedio_mensual_pm10.png` | Barras + línea | PM10 mensual |
| 7 | `relacion_temperatura_pm25.png` | Dispersión (scatter) | Temperatura vs PM2.5 |
| 8 | `relacion_viento_pm25.png` | Dispersión (scatter) | Viento vs PM2.5 |
| 9 | `matriz_correlacion.png` | Mapa de calor (heatmap) | Todas las variables numéricas |
| 10 | `distribucion_categoria_calidad_aire.png` | Barras verticales | Categoría de calidad del aire |

---

## 4. Cómo interpretar cada gráfico

### 4.1. Evolución temporal de PM2.5 (`evolucion_pm25.png`)

**Qué muestra:** La variación del promedio diario de PM2.5 de todas las estaciones a lo largo del tiempo.

**Líneas de referencia:**
- Verde punteada: 12 µg/m³ (límite superior de calidad "Buena")
- Amarilla punteada: 35.4 µg/m³ (límite superior de calidad "Moderada")
- Roja punteada: 55.4 µg/m³ (límite superior de calidad "Mala")

**Cómo interpretarlo:** Si la curva se mantiene por debajo de la línea verde, la calidad del aire es buena. Picos por encima de la línea amarilla indican días de contaminación moderada o superior. La presencia frecuente de valores entre 12 y 35.4 µg/m³ es típica en ciudades andinas con tráfico vehicular activo como Quito.

---

### 4.2. Evolución temporal de PM10 (`evolucion_pm10.png`)

**Qué muestra:** Comportamiento del PM10 diario a lo largo del período analizado.

**Línea de referencia:** 45 µg/m³ (guía anual de la OMS, 2021 para PM10).

**Cómo interpretarlo:** El PM10 incluye partículas de mayor tamaño, frecuentemente provenientes de construcción, polvo de calles y tráfico pesado. Una curva de PM10 que supera con frecuencia los 45 µg/m³ señala problemas de calidad del aire que afectan principalmente al sistema respiratorio de grupos vulnerables.

---

### 4.3. Promedio de PM2.5 por estación (`promedio_pm25_estacion.png`)

**Qué muestra:** El promedio de PM2.5 de todo el período, agrupado por estación de monitoreo. Las barras están ordenadas de menor a mayor contaminación.

**Colores:** Las barras adoptan el color de la categoría de calidad correspondiente al promedio de cada estación:
- Verde: Buena
- Amarillo: Moderada
- Naranja: Mala
- Rojo: Muy mala

**Cómo interpretarlo:** Las estaciones del sur de Quito (El Camal, Guamaní) típicamente muestran mayores concentraciones que las del norte o los valles (Tumbaco, Los Chillos), debido a factores como densidad vehicular, actividad industrial y condiciones topográficas.

---

### 4.4. Promedio de PM10 por estación (`promedio_pm10_estacion.png`)

**Qué muestra:** Comparación del PM10 promedio entre estaciones.

**Cómo interpretarlo:** Igual que el gráfico anterior pero para partículas más gruesas. Las estaciones con mayor PM10 suelen ser las que también tienen mayor PM2.5, aunque la proporción puede variar según las fuentes de emisión locales (tráfico, construcción, industria).

---

### 4.5. Promedio mensual de PM2.5 (`promedio_mensual_pm25.png`)

**Qué muestra:** El comportamiento mensual del PM2.5 a lo largo del período de datos, combinando barras de altura con una línea de tendencia.

**Cómo interpretarlo:** Se espera que los meses de temporada seca en Quito (junio-agosto y diciembre-enero) muestren valores más altos de PM2.5, ya que la menor precipitación reduce el lavado atmosférico. Los meses de lluvia intensa suelen coincidir con menor contaminación.

---

### 4.6. Promedio mensual de PM10 (`promedio_mensual_pm10.png`)

**Qué muestra:** Variación mensual del PM10 a lo largo del período.

**Cómo interpretarlo:** Los patrones de PM10 pueden diferir de PM2.5 según las fuentes locales. Meses con obras de construcción activa o períodos de menor lluvia tenderán a mostrar picos más altos.

---

### 4.7. Relación temperatura vs PM2.5 (`relacion_temperatura_pm25.png`)

**Qué muestra:** Diagrama de dispersión donde cada punto representa un registro. El eje X es la temperatura y el eje Y es el PM2.5. Los puntos se colorean según la categoría de calidad del aire. Se incluye una línea de tendencia lineal.

**Cómo interpretarlo:** En ciudades de altura como Quito, temperaturas más altas se asocian a temporada seca, lo que puede incrementar las concentraciones de PM2.5. Si la línea de tendencia es positiva (pendiente hacia arriba), confirma esta hipótesis. Los puntos de color naranja o rojo (categorías Mala y Muy mala) deberían concentrarse en la zona de temperaturas más altas.

---

### 4.8. Relación velocidad del viento vs PM2.5 (`relacion_viento_pm25.png`)

**Qué muestra:** Diagrama de dispersión entre velocidad del viento y PM2.5.

**Cómo interpretarlo:** Se espera una correlación negativa: a mayor velocidad del viento, los contaminantes se dispersan más y el PM2.5 disminuye. Si la línea de tendencia tiene pendiente negativa, confirma que el viento actúa como factor de dilución de la contaminación. Esta relación es importante para el modelo predictivo.

---

### 4.9. Matriz de correlación (`matriz_correlacion.png`)

**Qué muestra:** Un mapa de calor (heatmap) con la correlación de Pearson entre todas las variables numéricas del dataset. Los valores van de -1 (correlación negativa perfecta) a +1 (correlación positiva perfecta).

**Paleta de colores:** Verde = correlación positiva fuerte, amarillo = sin correlación, rojo = correlación negativa fuerte.

**Cómo interpretarlo:**
- PM2.5 y PM10 suelen tener correlación positiva alta (comparten fuentes de emisión).
- PM2.5 y velocidad_viento suelen tener correlación negativa (el viento dispersa los contaminantes).
- La correlación entre variables meteorológicas y contaminantes indica qué tan influyentes son las condiciones del clima.
- Las celdas de alta correlación entre features revelan posibles redundancias para el modelo. En modelos de árbol como Random Forest esto no es un problema crítico, pero es útil conocerlo.

---

### 4.10. Distribución de categorías de calidad del aire (`distribucion_categoria_calidad_aire.png`)

**Qué muestra:** El número y porcentaje de registros por categoría de calidad del aire.

**Cómo interpretarlo:** Este gráfico permite evaluar el **balance del dataset**. Si una categoría domina ampliamente (por ejemplo, "Moderada" tiene el 70% de los registros), el modelo predictivo podría estar sesgado hacia esa clase. Esto es relevante para elegir la métrica de evaluación correcta (por ejemplo, F1-score en lugar de accuracy cuando hay desbalance de clases).

---

## 5. Patrones esperados en datos de calidad del aire de Quito

Con base en el comportamiento típico de ciudades andinas de media altitud, se esperan los siguientes patrones:

| Patrón | Descripción |
|---|---|
| Estacionalidad | Mayores concentraciones en temporadas secas (jun-ago, dic-ene) |
| Variación espacial | El sur de Quito (El Camal, Guamaní) tiende a ser más contaminado |
| Efecto del viento | Velocidades de viento altas reducen la concentración de PM2.5 |
| Temperatura | Correlación débil pero positiva entre temperatura y PM2.5 |
| Colinealidad PM | PM2.5 y PM10 tienen correlación positiva alta (r > 0.85) |
| Dominancia de "Moderada" | La mayoría de registros en Quito caen en categoría Moderada |

---

## 6. Contribución al objetivo del proyecto

El análisis exploratorio aporta al proyecto SIAQ de las siguientes formas:

1. **Valida la calidad del dato:** permite detectar anomalías, valores atípicos y patrones inesperados que podrían afectar el entrenamiento del modelo.

2. **Informa la selección de características (feature selection):** las variables con alta correlación con PM2.5 son candidatas a ser buenos predictores para el modelo Random Forest.

3. **Justifica las decisiones de modelado:** si el dataset está desbalanceado (pocas observaciones de "Peligrosa"), se puede justificar el uso de F1-score o técnicas de sobremuestreo.

4. **Provee material para el informe técnico:** los gráficos generados son las visualizaciones principales del informe y del notebook académico, y sirven como evidencia del análisis de datos.

5. **Comunica resultados a audiencias no técnicas:** los gráficos son herramientas de comunicación para mostrar el impacto de la contaminación del aire en Quito a tomadores de decisiones sin formación técnica avanzada.

---

## 7. Ejecución

```bash
# Asegurarse de tener el dataset procesado
python scripts/03_limpieza_datos.py --solo-ejemplo

# Generar todas las visualizaciones
python scripts/07_visualizaciones.py
```

Los 10 archivos PNG se guardan automáticamente en `reports/img/`. Si la carpeta no existe, el script la crea.

---

## 8. Archivos relacionados

| Archivo | Rol |
|---|---|
| `scripts/07_visualizaciones.py` | Script que genera los gráficos |
| `data/processed/dataset_modelo.csv` | Dataset de entrada para el análisis |
| `reports/img/` | Directorio donde se guardan los PNG |
| `notebooks/01_analisis_predictivo_calidad_aire.ipynb` | Notebook que reproduce el análisis con interpretaciones |
| `reports/informe_tecnico_base.md` | Informe técnico que incluye los gráficos |
