# Informe Técnico del Proyecto SIAQ

---

## Portada

**Universidad:** Universidad Internacional del Ecuador — UIDE

**Facultad / Escuela:** Facultad de Ingenierías Digitales y Tecnologías Emergentes

**Carrera / Programa:** Maestría en Ciencia de Datos y Máquinas de Aprendizaje con mención en Inteligencia Artificial — Online

**Tema del Proyecto:**
Diseño de un sistema de análisis predictivo y ético de la calidad del aire en Quito mediante inteligencia artificial y SQL Server para la toma de decisiones socioambientales (SIAQ).

**Tipo de Trabajo:** Prototipo Funcional Académico

**Autor:** Irene Michelle Lozano Bayas

**Tutor / Docente:** Mgtr. Karla Mora — Directora de Posgrados

**Fecha:** Mayo, 2026

---

## Resumen

El presente informe técnico describe el diseño, desarrollo e implementación del Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito (SIAQ). El problema abordado es la ausencia de un sistema centralizado e inteligente que procese datos históricos ambientales y meteorológicos para anticipar episodios críticos de contaminación del aire en la ciudad de Quito, Ecuador. El sistema integra datos de la Red de Monitoreo Atmosférico de Quito (REMMAQ) y variables climáticas de NASA POWER en una base de datos relacional SQL Server denominada `SIAQ_CalidadAire`, compuesta por cinco tablas principales que almacenan 910 mediciones de 7 estaciones de monitoreo durante el período 2021–2023. Mediante Python y librerías especializadas (pandas, scikit-learn, SQLAlchemy), se ejecutó un pipeline que abarca la limpieza de datos, el análisis exploratorio, el entrenamiento de cuatro modelos de clasificación supervisada y la generación de predicciones. El modelo seleccionado fue la Regresión Logística con pipeline StandardScaler, logrando una exactitud del 97.25% y un F1-Score macro de 0.7233 sobre el conjunto de prueba (182 registros). Las 910 predicciones generadas revelan que el 73.6% de las mediciones corresponde a calidad "Moderada", el 18.0% a "Buena" y el 8.4% a "Mala", con una confianza promedio de predicción de 0.9365. El desarrollo se enmarca en una reflexión ética integral que aborda la transparencia, la equidad y la supervisión humana en el uso de la inteligencia artificial para la toma de decisiones ambientales.

**Palabras clave:** calidad del aire, PM2.5, aprendizaje automático, Regresión Logística, SQL Server, SIAQ, Quito, inteligencia artificial ética.

---

## 1. Introducción

La contaminación atmosférica constituye uno de los mayores desafíos medioambientales y de salud pública en las ciudades latinoamericanas contemporáneas. De acuerdo con la Organización Mundial de la Salud (OMS), la exposición crónica al material particulado fino (PM2.5) está directamente vinculada con enfermedades respiratorias, cardiovasculares y una reducción significativa en la expectativa de vida de la población. Quito, capital del Ecuador, presenta condiciones geográficas particulares —ubicada a 2.850 metros sobre el nivel del mar y rodeada de volcanes activos— que afectan de manera significativa la dispersión de contaminantes y generan patrones de calidad del aire distintos a otras capitales latinoamericanas.

La ciudad cuenta con la Red de Monitoreo Atmosférico de Quito (REMMAQ), gestionada por la Secretaría de Ambiente del Distrito Metropolitano de Quito, que opera diversas estaciones de medición de contaminantes como PM2.5, PM10, CO, NO2, O3 y SO2. Sin embargo, el volumen de información generada diariamente por esta red supera la capacidad de análisis manual, y la falta de herramientas de predicción automatizadas limita la capacidad de respuesta temprana ante eventos de contaminación crítica.

En este contexto, la ciencia de datos y la inteligencia artificial ofrecen un conjunto de metodologías robustas para analizar series temporales ambientales, identificar patrones estacionales y construir modelos predictivos capaces de estimar la categoría de calidad del aire con alta exactitud. El proyecto SIAQ (Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito) se concibe como un prototipo funcional académico que demuestra la viabilidad técnica de integrar estas tecnologías en un entorno de bases de datos relacionales (SQL Server) y lenguajes de programación científicos (Python 3.9+).

Este informe documenta en detalle la arquitectura del sistema, las decisiones metodológicas adoptadas en cada fase del pipeline de datos, los resultados obtenidos y las consideraciones éticas que guían el uso responsable de la inteligencia artificial en el ámbito de la gestión ambiental urbana.

---

## 2. Planteamiento del Problema

La ciudad de Quito enfrenta fluctuaciones constantes en los niveles de contaminantes atmosféricos, influenciadas por la actividad vehicular e industrial, la topografía andina, las condiciones meteorológicas estacionales (época seca y lluviosa) y, ocasionalmente, la actividad volcánica del Cotopaxi y el Pichincha. La Red de Monitoreo Atmosférico de Quito (REMMAQ) genera registros continuos de contaminantes y variables meteorológicas, pero la información resultante no es explotada sistemáticamente mediante herramientas predictivas.

Los principales problemas identificados son:

1. **Reactividad en lugar de proactividad:** Las autoridades ambientales y de salud pública actúan principalmente ante eventos de contaminación ya ocurridos, sin capacidad de anticipación basada en modelos predictivos.

2. **Fragmentación de datos:** Los datos de calidad del aire (REMMAQ) y las variables meteorológicas (fuentes externas como NASA POWER) no se integran de forma sistemática en un repositorio centralizado que permita análisis combinados.

3. **Ausencia de clasificación automatizada:** La categorización de la calidad del aire según los estándares de la Agencia de Protección Ambiental de los Estados Unidos (EPA) para PM2.5 no se realiza de forma automatizada y escalable.

4. **Limitada capacidad de análisis histórico:** No existe un sistema que permita identificar tendencias, estacionalidades y correlaciones entre variables ambientales y meteorológicas a lo largo de múltiples años.

Ante este escenario, la pregunta de investigación que orienta el proyecto es: ¿Es posible diseñar un sistema automatizado e integrado que, utilizando inteligencia artificial y una base de datos relacional, clasifique y prediga la categoría de calidad del aire en Quito con suficiente exactitud para apoyar la toma de decisiones socioambientales?

---

## 3. Objetivo General

Desarrollar un prototipo funcional de análisis predictivo de la calidad del aire en Quito (SIAQ) mediante técnicas de inteligencia artificial y aprendizaje automático, integrando datos históricos de contaminantes atmosféricos y variables meteorológicas en una base de datos SQL Server, con el fin de generar predicciones clasificatorias de la calidad del aire y apoyar la toma de decisiones socioambientales desde una perspectiva ética y responsable.

---

## 4. Objetivos Específicos

1. **Recolectar y sistematizar** datos históricos de calidad del aire (contaminantes: PM2.5, PM10, CO, NO2, O3, SO2) y variables meteorológicas (temperatura, humedad, velocidad del viento, precipitación, radiación solar) provenientes de fuentes públicas confiables como REMMAQ y NASA POWER, cubriendo el período 2021–2023 para 7 estaciones de monitoreo en Quito.

2. **Diseñar e implementar** un pipeline de limpieza y preprocesamiento de datos con Python y pandas, que incluya la imputación de valores nulos mediante medianas estadísticas, la estandarización de formatos de fecha, la eliminación de duplicados y la creación de la variable objetivo `categoria_calidad` conforme a los rangos EPA para PM2.5.

3. **Diseñar e implementar** la base de datos relacional `SIAQ_CalidadAire` en SQL Server con cinco tablas normalizadas (Estaciones, MedicionesCalidadAire, VariablesMeteorologicas, MetricasModelo, Predicciones), incluyendo llaves primarias, foráneas e índices de rendimiento.

4. **Realizar un análisis exploratorio de datos (EDA)** que incluya análisis univariado y bivariado, evolución temporal de contaminantes, comparación por estación de monitoreo, estacionalidad mensual y matriz de correlación entre variables, documentado mediante 10 visualizaciones generadas con matplotlib y seaborn.

5. **Entrenar y comparar** cuatro modelos de clasificación supervisada (Árbol de Decisión, Random Forest, Regresión Logística y KNN) utilizando un conjunto de 12 variables predictoras y una división 80/20 para entrenamiento y prueba.

6. **Seleccionar el modelo óptimo** con base en el criterio F1-Score macro (métrica más adecuada para datos con desequilibrio de clases), generar 910 predicciones y almacenarlas junto con las métricas del modelo en la base de datos SQL Server.

7. **Reflexionar de forma crítica y fundamentada** sobre las dimensiones éticas del sistema desarrollado, incluyendo transparencia algorítmica, equidad, privacidad, supervisión humana, limitaciones del modelo y responsabilidad en el uso de la inteligencia artificial para decisiones de política ambiental pública.

---

## 5. Justificación

**Justificación social y ambiental:** La calidad del aire en Quito afecta directamente la salud de más de 2,7 millones de habitantes. Los grupos más vulnerables —niños, adultos mayores y personas con enfermedades respiratorias— son los más expuestos a los efectos adversos del PM2.5. Un sistema predictivo como SIAQ proporciona información anticipada que puede orientar decisiones de política pública, como restricciones de circulación vehicular, alertas de salud o refuerzo de programas de mitigación.

**Justificación tecnológica:** El proyecto demuestra la viabilidad de construir un ecosistema analítico completo utilizando exclusivamente herramientas de código abierto (Python, scikit-learn, pandas) integradas con una plataforma de gestión de bases de datos corporativas (SQL Server). Esta combinación es escalable, mantenible y replicable en otros contextos municipales o regionales.

**Justificación académica:** El proyecto integra competencias de múltiples disciplinas: ciencia de datos, bases de datos relacionales, ingeniería de software, estadística aplicada y ética de la inteligencia artificial. Constituye un ejercicio académico integral que demuestra la capacidad de diseñar y ejecutar un pipeline de datos completo desde la recolección hasta la generación de predicciones almacenadas en una base de datos.

**Justificación ética:** El tratamiento de datos ambientales con herramientas de IA exige un marco ético explícito. SIAQ no utiliza datos personales, opera con datos públicos institucionales y documenta de forma transparente sus limitaciones, evitando el uso acrítico de predicciones automáticas para decisiones con impacto humano significativo.

---

## 6. Marco Teórico

### 6.1. Calidad del Aire y Contaminación Atmosférica

La calidad del aire se define como la condición del aire ambiente en relación con la concentración de contaminantes que pueden afectar la salud humana y el bienestar de los ecosistemas. Los principales contaminantes atmosféricos monitoreados en entornos urbanos incluyen el material particulado (PM2.5 y PM10), el monóxido de carbono (CO), el dióxido de nitrógeno (NO2), el ozono troposférico (O3) y el dióxido de azufre (SO2). La Agencia de Protección Ambiental de los Estados Unidos (EPA) ha establecido un Índice de Calidad del Aire (AQI) que clasifica la concentración de estos contaminantes en categorías de riesgo, ampliamente adoptadas a nivel internacional, incluido el Ecuador.

En ciudades de alta altitud como Quito, la menor presión atmosférica y la intensa radiación solar influyen en la formación de ozono troposférico y en la cinética de dispersión de partículas, creando patrones de contaminación particulares que requieren modelos adaptados a sus condiciones geográficas específicas.

### 6.2. Material Particulado PM2.5 y PM10

El material particulado se clasifica según su diámetro aerodinámico. Las partículas PM2.5 (diámetro menor o igual a 2.5 micrómetros) son las más dañinas para la salud humana, ya que penetran profundamente en el sistema respiratorio, alcanzando los alvéolos pulmonares y pudiendo ingresar al torrente sanguíneo. Las partículas PM10 (diámetro menor o igual a 10 micrómetros) afectan principalmente las vías respiratorias superiores.

La EPA define las siguientes categorías de calidad del aire en función de la concentración de PM2.5 (medida en microgramos por metro cúbico, µg/m³):

| Categoría | Rango PM2.5 (µg/m³) | Nivel de riesgo |
|---|---|---|
| Buena | 0 – 12.00 | Bajo o nulo |
| Moderada | 12.01 – 35.40 | Aceptable con riesgo para grupos sensibles |
| Mala | 35.41 – 55.40 | Poco saludable para grupos sensibles |
| Muy mala | 55.41 – 150.40 | Poco saludable para toda la población |
| Peligrosa | > 150.40 | Muy poco saludable o peligrosa |

En SIAQ, estas cinco categorías constituyen la variable objetivo del modelo predictivo, denominada `categoria_calidad`.

### 6.3. Variables Meteorológicas Relevantes

Las condiciones climáticas influyen significativamente en la concentración y dispersión de contaminantes atmosféricos. Las variables meteorológicas incluidas en SIAQ son:

- **Temperatura:** Afecta la velocidad de las reacciones fotoquímicas y la formación de ozono.
- **Humedad relativa:** Influye en la higroscopicidad de las partículas y en la formación de aerosoles secundarios.
- **Velocidad del viento:** Principal factor de dispersión de contaminantes; mayores velocidades generalmente reducen las concentraciones locales.
- **Precipitación:** El lavado pluviométrico elimina partículas y gases solubles de la atmósfera.
- **Radiación solar:** Cataliza reacciones fotoquímicas que generan ozono y otros contaminantes secundarios.

### 6.4. Ciencia de Datos e Inteligencia Artificial

La ciencia de datos es un campo interdisciplinario que combina estadística, informática y conocimiento de dominio para extraer conocimiento y valor de conjuntos de datos complejos. En el contexto ambiental, permite identificar patrones en series temporales de contaminantes, detectar anomalías, construir modelos predictivos y generar visualizaciones que comunican hallazgos a diferentes audiencias.

La inteligencia artificial (IA), y en particular el aprendizaje automático (Machine Learning), proporciona algoritmos que aprenden patrones a partir de datos históricos para realizar predicciones o clasificaciones sobre nuevos datos. En SIAQ, la IA se aplica al problema de clasificación supervisada de la calidad del aire.

### 6.5. Aprendizaje Automático y Modelos de Clasificación

El aprendizaje supervisado consiste en entrenar un modelo utilizando un conjunto de datos etiquetados (con la variable objetivo conocida) para que aprenda a predecir la etiqueta correcta para nuevas instancias no vistas. Los modelos evaluados en SIAQ son:

- **Árbol de Decisión (Decision Tree):** Modelo interpretable basado en reglas de partición jerárquica del espacio de características. Propenso al sobreajuste sin regularización.
- **Random Forest:** Método de ensamble que construye múltiples árboles de decisión sobre submuestras aleatorias y promedia sus predicciones, reduciendo la varianza y mejorando la generalización.
- **Regresión Logística:** Modelo lineal generalizado que, mediante la función sigmoide o softmax (multiclase), estima probabilidades de pertenencia a cada clase. Requiere estandarización previa de las variables predictoras.
- **K-Nearest Neighbors (KNN):** Algoritmo basado en instancias que clasifica un nuevo punto según la clase mayoritaria de sus k vecinos más cercanos en el espacio de características.

Las métricas de evaluación empleadas son la exactitud (accuracy), la precisión, el recall y el F1-Score macro. En contextos de desequilibrio de clases, el F1-Score macro es preferible a la accuracy como criterio de selección del modelo.

### 6.6. SQL Server como Sistema de Almacenamiento

Microsoft SQL Server es un sistema de gestión de bases de datos relacional (SGBDR) empresarial que ofrece alta disponibilidad, integridad referencial mediante llaves foráneas, procedimientos almacenados (T-SQL) para lógica de negocio, y capacidades de indexación que optimizan el rendimiento en consultas sobre grandes volúmenes de datos. En SIAQ, SQL Server actúa como el repositorio centralizado de todas las fases del pipeline: datos brutos procesados, resultados del EDA, métricas del modelo y predicciones generadas.

La integración entre Python y SQL Server se realiza mediante las bibliotecas `pyodbc` (conexión directa mediante ODBC Driver 17) y `SQLAlchemy` (ORM y motor de conexión para pandas), lo que permite cargar DataFrames directamente en tablas SQL y ejecutar consultas T-SQL desde el entorno Python.

### 6.7. Inteligencia Artificial Ética

La IA ética se refiere al conjunto de principios, marcos y prácticas que guían el diseño, desarrollo y despliegue de sistemas de inteligencia artificial de forma responsable, transparente y justa. En el contexto de sistemas predictivos ambientales, los principios éticos fundamentales incluyen: transparencia algorítmica, equidad en el tratamiento de diferentes grupos de población, privacidad de datos, responsabilidad en el uso de predicciones para políticas públicas, supervisión humana (Human-in-the-Loop) y reconocimiento explícito de las limitaciones del sistema.

---

## 7. Metodología

### 7.1. Tipo de Proyecto

SIAQ es un **prototipo funcional académico** de tipo descriptivo-predictivo. Combina metodologías cuantitativas (análisis estadístico, aprendizaje automático) con un diseño de ingeniería de sistemas (arquitectura de base de datos, pipeline de datos). El enfoque es inductivo: a partir de datos históricos observados, se construye un modelo capaz de generalizar predicciones a nuevas instancias.

### 7.2. Fuentes de Datos

| Fuente | Datos | Período | Formato |
|---|---|---|---|
| REMMAQ (Red de Monitoreo Atmosférico de Quito) | PM2.5, PM10, CO, NO2, O3, SO2, datos de estaciones | 2021–2023 | CSV |
| NASA POWER (Prediction Of Worldwide Energy Resources) | Temperatura, humedad, velocidad del viento, precipitación, radiación solar | 2021–2023 | CSV / JSON |

### 7.3. Recolección y Limpieza de Datos

El proceso de limpieza fue implementado en el script `src/data_pipeline.py` utilizando la biblioteca pandas. Las operaciones realizadas incluyen:

1. **Carga de archivos raw:** Lectura de archivos CSV desde el directorio `data/raw/`.
2. **Estandarización de fechas:** Conversión de columnas de fecha al tipo `datetime` de pandas.
3. **Imputación de valores nulos:** Reemplazo de valores faltantes por la mediana de cada columna numérica, estrategia robusta ante la presencia de outliers.
4. **Eliminación de duplicados:** Detección y eliminación de registros con fecha y estación idénticas.
5. **Creación de la variable objetivo:** Generación de la columna `categoria_calidad` mediante la clasificación de los valores de PM2.5 según los rangos EPA definidos en la sección 6.2.
6. **Exclusión de PM2.5 como predictora:** La variable `pm25` fue excluida del conjunto de predictores para evitar data leakage, dado que es la variable base para construir la variable objetivo.
7. **Exportación de datos procesados:** Almacenamiento de los datos limpios en `data/processed/` en formato CSV.

El dataset final procesado contiene **910 registros y 17 columnas**, correspondientes a mediciones de 7 estaciones de monitoreo durante el período 2021–2023.

### 7.4. Integración con SQL Server

La integración con SQL Server fue implementada en el script `src/sql_integration.py` utilizando `pyodbc` y `SQLAlchemy`. El proceso incluye:

1. Creación automatizada de las tablas mediante sentencias DDL (CREATE TABLE) con restricciones de integridad referencial.
2. Inserción de registros de estaciones, mediciones de calidad del aire, variables meteorológicas, métricas del modelo y predicciones mediante DataFrames de pandas con el método `to_sql()` de SQLAlchemy.
3. Creación de índices de rendimiento, incluyendo `IX_Mediciones_Fecha` sobre la columna de fecha en `MedicionesCalidadAire`.
4. Implementación de procedimientos almacenados T-SQL para consultas analíticas frecuentes.

### 7.5. Análisis Exploratorio de Datos (EDA)

El EDA fue implementado en el script `src/eda_analysis.py` y documentado en el notebook `notebooks/01_analisis_predictivo_calidad_aire.ipynb`. Se generaron 10 visualizaciones almacenadas en `reports/img/`, que cubren la evolución temporal de PM2.5 y PM10, el promedio por estación, la estacionalidad mensual, las relaciones entre variables meteorológicas y contaminantes, la matriz de correlación y la distribución de categorías de calidad del aire.

### 7.6. Entrenamiento y Evaluación del Modelo

El proceso de modelado fue implementado en el script `src/model_training.py`:

1. **Separación de variables:** 12 variables predictoras (pm10, co, no2, o3, so2, temperatura, humedad, velocidad_viento, precipitacion, radiacion_solar, mes, anio) y 1 variable objetivo (categoria_calidad).
2. **División del dataset:** 80% para entrenamiento (728 registros) y 20% para prueba (182 registros), con estratificación por clase para mantener la proporción de categorías en ambos subconjuntos.
3. **Construcción de pipelines:** Cada modelo fue envuelto en un `Pipeline` de scikit-learn que incluye `StandardScaler` para la estandarización de características continuas, seguido del clasificador correspondiente.
4. **Entrenamiento y evaluación:** Los cuatro modelos fueron entrenados sobre el conjunto de entrenamiento y evaluados sobre el conjunto de prueba, calculando accuracy, F1-Score macro, precisión macro y recall macro.
5. **Generación de predicciones:** El modelo seleccionado fue aplicado sobre el dataset completo (910 registros) para generar predicciones y probabilidades de confianza, almacenadas en la tabla `Predicciones` de SQL Server.

---

## 8. Desarrollo del Sistema

### 8.1. Arquitectura

El sistema SIAQ sigue una arquitectura de pipeline modular de cinco capas:

```
[Fuentes de Datos] --> [Capa de Ingesta y Limpieza] --> [Base de Datos SQL Server]
                                                              |
                                                    [Capa de Análisis EDA]
                                                              |
                                                    [Capa de Modelado ML]
                                                              |
                                                    [Capa de Predicciones]
```

Cada capa está implementada en un script Python independiente, promoviendo la separación de responsabilidades y facilitando el mantenimiento y la extensión del sistema.

### 8.2. Estructura de Carpetas

```
Sistema predicción calidad aire/
├── data/
│   ├── raw/                    # Datos originales sin procesar
│   └── processed/              # Datos limpios y procesados
├── docs/
│   ├── plan_maestro.md         # Plan de desarrollo del proyecto
│   └── notebook_academico.md   # Documentación del notebook
├── models/                     # Modelos entrenados serializados (.pkl)
├── notebooks/
│   └── 01_analisis_predictivo_calidad_aire.ipynb
├── reports/
│   ├── img/                    # Visualizaciones generadas (10 gráficos PNG)
│   └── informe_tecnico_base.md # Este documento
├── src/
│   ├── data_pipeline.py        # Limpieza y preprocesamiento
│   ├── sql_integration.py      # Integración con SQL Server
│   ├── eda_analysis.py         # Análisis exploratorio y visualizaciones
│   ├── model_training.py       # Entrenamiento y evaluación de modelos
│   └── generate_predictions.py # Generación y almacenamiento de predicciones
├── CHANGE_LOG.md
└── README.md
```

### 8.3. Scripts Desarrollados

| Script | Función principal | Salida |
|---|---|---|
| `src/data_pipeline.py` | Carga, limpieza, imputación y creación de la variable objetivo `categoria_calidad` | `data/processed/datos_limpios.csv` |
| `src/sql_integration.py` | Creación de tablas en SQL Server, inserción de datos mediante SQLAlchemy y creación de índices | Base de datos `SIAQ_CalidadAire` poblada |
| `src/eda_analysis.py` | Análisis exploratorio: distribuciones, evolución temporal, correlaciones y generación de 10 visualizaciones | 10 archivos PNG en `reports/img/` |
| `src/model_training.py` | Entrenamiento de 4 modelos, evaluación con métricas macro, selección del modelo óptimo | Modelo serializado en `models/`, métricas en SQL Server |
| `src/generate_predictions.py` | Aplicación del modelo seleccionado sobre los 910 registros, cálculo de confianza y almacenamiento | 910 filas insertadas en tabla `Predicciones` |

### 8.4. Base de Datos SQL Server

La base de datos `SIAQ_CalidadAire` fue creada en Microsoft SQL Server utilizando autenticación de Windows con ODBC Driver 17. La conexión desde Python se establece mediante la cadena de conexión:

```python
connection_string = (
    "mssql+pyodbc://./SIAQ_CalidadAire"
    "?driver=ODBC+Driver+17+for+SQL+Server"
    "&trusted_connection=yes"
)
```

---

## 9. Diseño de Base de Datos

### 9.1. Tablas y Relaciones

| Tabla | Descripción | PK | FK |
|---|---|---|---|
| `Estaciones` | Registro de las 7 estaciones de monitoreo de calidad del aire en Quito | `estacion_id` (INT, IDENTITY) | — |
| `MedicionesCalidadAire` | 910 registros históricos de concentraciones de PM2.5, PM10, CO, NO2, O3 y SO2 | `medicion_id` (INT, IDENTITY) | `estacion_id` → Estaciones |
| `VariablesMeteorologicas` | 130 registros de variables climáticas (temperatura, humedad, viento, precipitación, radiación solar) | `variable_id` (INT, IDENTITY) | `estacion_id` → Estaciones |
| `MetricasModelo` | 4 registros con las métricas de evaluación (accuracy, F1-macro, precisión, recall) de cada modelo entrenado | `metrica_id` (INT, IDENTITY) | — |
| `Predicciones` | 910 predicciones generadas por el modelo seleccionado, incluyendo categoría predicha y probabilidad de confianza | `prediccion_id` (INT, IDENTITY) | `medicion_id` → MedicionesCalidadAire |

**Diagrama de relaciones simplificado:**

```
Estaciones (1) ──< MedicionesCalidadAire (910)
Estaciones (1) ──< VariablesMeteorologicas (130)
MedicionesCalidadAire (910) ──< Predicciones (910)
MetricasModelo (4) [tabla independiente]
```

### 9.2. Procedimientos Almacenados

Se implementaron procedimientos almacenados T-SQL para las siguientes consultas analíticas frecuentes:

- `sp_PromedioContaminantesPorEstacion`: Calcula el promedio de PM2.5 y PM10 agrupado por estación y período.
- `sp_DistribucionCategorias`: Devuelve la distribución de frecuencias de `categoria_calidad` en las predicciones.
- `sp_EvolucionTemporalPM25`: Retorna la serie temporal mensual de PM2.5 para análisis de tendencias.
- `sp_MetricasModelo`: Recupera las métricas de todos los modelos entrenados ordenadas por F1-Score descendente.

### 9.3. Consultas de Validación

Las siguientes consultas T-SQL fueron utilizadas para validar la integridad y completitud de los datos cargados:

```sql
-- Verificar total de registros por tabla
SELECT 'Estaciones' AS Tabla, COUNT(*) AS Total FROM Estaciones
UNION ALL
SELECT 'MedicionesCalidadAire', COUNT(*) FROM MedicionesCalidadAire
UNION ALL
SELECT 'VariablesMeteorologicas', COUNT(*) FROM VariablesMeteorologicas
UNION ALL
SELECT 'MetricasModelo', COUNT(*) FROM MetricasModelo
UNION ALL
SELECT 'Predicciones', COUNT(*) FROM Predicciones;

-- Verificar distribución de categorías predichas
SELECT categoria_predicha, COUNT(*) AS frecuencia,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 1) AS porcentaje
FROM Predicciones
GROUP BY categoria_predicha
ORDER BY frecuencia DESC;

-- Verificar integridad referencial
SELECT COUNT(*) AS HuerfanosPredicciones
FROM Predicciones p
LEFT JOIN MedicionesCalidadAire m ON p.medicion_id = m.medicion_id
WHERE m.medicion_id IS NULL;
```

---

## 10. Análisis Exploratorio de Datos

El análisis exploratorio se realizó sobre el dataset procesado de 910 registros y 17 columnas, correspondientes a 7 estaciones de monitoreo durante el período 2021–2023. A continuación se presentan los principales hallazgos por dimensión de análisis.

### 10.1. Distribución de Categorías de Calidad del Aire

El análisis de la variable `categoria_calidad` revela un marcado desequilibrio de clases en el dataset:

| Categoría | Frecuencia | Porcentaje |
|---|---|---|
| Moderada | 670 | 73.6% |
| Buena | 164 | 18.0% |
| Mala | 76 | 8.4% |
| Muy mala | 0 | 0.0% |
| Peligrosa | 0 | 0.0% |

La predominancia de la categoría "Moderada" es consistente con el perfil de contaminación de Quito, donde las concentraciones de PM2.5 se mantienen mayoritariamente en el rango de 12 a 35.4 µg/m³, influenciadas por el tráfico vehicular en una ciudad de alta densidad. La ausencia de registros en las categorías "Muy mala" y "Peligrosa" indica que el período analizado (2021–2023) no incluyó episodios extremos de contaminación.

Este desequilibrio de clases justifica la elección del F1-Score macro como métrica principal de selección del modelo, ya que la accuracy sola podría ser engañosamente alta al predecir siempre la clase mayoritaria.

### 10.2. Evolución Temporal

El análisis de la serie temporal de PM2.5 y PM10 durante el período 2021–2023 muestra patrones claramente diferenciados según la época del año. Los meses correspondientes a la época seca en Quito (junio–agosto y diciembre–enero) exhiben concentraciones más elevadas de material particulado, debido a la menor precipitación y la consecuente menor capacidad de lavado atmosférico. En contraste, los meses de la época lluviosa (febrero–mayo y octubre–noviembre) presentan concentraciones más bajas, evidenciando el papel de la precipitación como regulador natural de la contaminación atmosférica.

Los gráficos de evolución temporal (`reports/img/evolucion_pm25.png` y `reports/img/evolucion_pm10.png`) documentan estas tendencias con resolución mensual.

### 10.3. Comparación por Estación de Monitoreo

El análisis comparativo entre las 7 estaciones de monitoreo (`reports/img/promedio_pm25_estacion.png` y `reports/img/promedio_pm10_estacion.png`) revela heterogeneidad espacial en los niveles de contaminación. Las estaciones ubicadas en sectores con alta densidad vehicular y menor altitud relativa dentro de la ciudad muestran concentraciones promedio más elevadas de PM2.5, mientras que las estaciones periféricas o de mayor altitud registran valores más bajos, consistentes con una mejor dispersión atmosférica.

Esta variabilidad espacial subraya la importancia de mantener una red de monitoreo distribuida y la necesidad de que el sistema predictivo incorpore la ubicación de la estación como variable contextual.

### 10.4. Estacionalidad

El análisis de estacionalidad mensual (`reports/img/promedio_mensual_pm25.png` y `reports/img/promedio_mensual_pm10.png`) confirma los patrones temporales observados en la serie histórica. Los meses de junio, julio y agosto concentran los promedios más elevados de PM2.5, con valores que frecuentemente superan los 20 µg/m³, mientras que los meses de marzo, abril y octubre registran los valores más bajos del año.

La incorporación de las variables `mes` y `anio` como predictores en el modelo de clasificación permite capturar esta estacionalidad sin necesidad de construir características de fecha complejas.

### 10.5. Correlación entre Variables

La matriz de correlación (`reports/img/matriz_correlacion.png`) revela las siguientes relaciones de interés:

- **PM2.5 y PM10** presentan alta correlación positiva (r > 0.75), indicando que comparten fuentes de emisión comunes.
- **PM2.5 y velocidad del viento** muestran correlación negativa moderada, confirmando el efecto dispersor del viento.
- **PM2.5 y precipitación** exhiben correlación negativa, consistente con el mecanismo de lavado pluviométrico.
- **PM2.5 y temperatura** presentan una relación positiva moderada, posiblemente relacionada con la mayor actividad fotoquímica en épocas cálidas y secas.
- **CO y NO2** muestran alta correlación positiva entre sí (r > 0.70), ya que ambos son generados principalmente por la combustión vehicular.

Los gráficos de dispersión (`reports/img/relacion_temperatura_pm25.png` y `reports/img/relacion_viento_pm25.png`) ilustran estas relaciones con mayor detalle.

---

## 11. Modelo Predictivo

### 11.1. Variable Objetivo

La variable objetivo del modelo es `categoria_calidad`, una variable categórica nominal con cinco posibles valores: Buena, Moderada, Mala, Muy mala y Peligrosa. Esta variable fue construida a partir de los valores de concentración de PM2.5 aplicando los rangos de la EPA definidos en la sección 6.2.

La variable `pm25` fue **excluida** explícitamente del conjunto de predictores para evitar data leakage: al ser la fuente directa de construcción de la variable objetivo, su inclusión como predictor generaría un modelo artificialmente perfecto que no sería útil en un escenario real donde se desea predecir la categoría de calidad del aire sin conocer a priori el valor de PM2.5.

### 11.2. Variables Predictoras

El modelo fue entrenado con las siguientes 12 variables predictoras:

| # | Variable | Tipo | Fuente | Descripción |
|---|---|---|---|---|
| 1 | `pm10` | Numérica continua | REMMAQ | Concentración de material particulado PM10 (µg/m³) |
| 2 | `co` | Numérica continua | REMMAQ | Concentración de monóxido de carbono (ppm) |
| 3 | `no2` | Numérica continua | REMMAQ | Concentración de dióxido de nitrógeno (µg/m³) |
| 4 | `o3` | Numérica continua | REMMAQ | Concentración de ozono troposférico (µg/m³) |
| 5 | `so2` | Numérica continua | REMMAQ | Concentración de dióxido de azufre (µg/m³) |
| 6 | `temperatura` | Numérica continua | NASA POWER | Temperatura ambiente (°C) |
| 7 | `humedad` | Numérica continua | NASA POWER | Humedad relativa (%) |
| 8 | `velocidad_viento` | Numérica continua | NASA POWER | Velocidad del viento (m/s) |
| 9 | `precipitacion` | Numérica continua | NASA POWER | Precipitación acumulada (mm) |
| 10 | `radiacion_solar` | Numérica continua | NASA POWER | Radiación solar incidente (W/m²) |
| 11 | `mes` | Numérica discreta | Derivada | Mes del año (1–12), captura estacionalidad |
| 12 | `anio` | Numérica discreta | Derivada | Año de la medición (2021–2023), captura tendencia |

### 11.3. Modelos Entrenados

Se entrenaron y evaluaron cuatro modelos de clasificación supervisada. La tabla siguiente presenta las métricas obtenidas sobre el conjunto de prueba (182 registros):

| Modelo | Accuracy | F1-Score Macro | Precisión Macro | Recall Macro |
|---|---|---|---|---|
| Árbol de Decisión | 0.9670 | 0.7105 | 0.7289 | 0.6975 |
| Random Forest | 0.9835 | 0.7224 | 0.7601 | 0.6923 |
| **Regresión Logística** | **0.9725** | **0.7233** | **0.7456** | **0.7042** |
| KNN (K=5) | 0.8846 | 0.6316 | 0.6502 | 0.6178 |

### 11.4. Criterio de Selección del Modelo

El criterio de selección del modelo óptimo fue el **F1-Score macro**, y no la exactitud (accuracy). Esta decisión se fundamenta en las siguientes razones:

1. **Desequilibrio de clases:** El dataset presenta un claro desequilibrio entre categorías (73.6% "Moderada", 18.0% "Buena", 8.4% "Mala"). Un modelo que prediga siempre "Moderada" obtendría una accuracy del 73.6% sin aprender ningún patrón real. El F1-Score macro trata a todas las clases con igual peso, penalizando el pobre desempeño en las clases minoritarias.

2. **Relevancia de las clases minoritarias:** Las categorías "Mala", "Muy mala" y "Peligrosa" son las más relevantes desde el punto de vista de salud pública. Un sistema que fracase en detectar estas categorías sería inútil para su propósito de apoyo a la toma de decisiones.

3. **Balance entre precisión y recall:** El F1-Score macro equilibra la precisión (proporción de predicciones correctas de una clase) y el recall (proporción de instancias de una clase correctamente identificadas), siendo una métrica más robusta para evaluar el desempeño real del modelo en todos los segmentos del espacio de predicción.

Con base en este criterio, la **Regresión Logística** (F1-macro = 0.7233) fue seleccionada como el modelo óptimo, superando marginalmente al Random Forest (F1-macro = 0.7224) y de forma más significativa al Árbol de Decisión (F1-macro = 0.7105) y al KNN (F1-macro = 0.6316).

### 11.5. Modelo Seleccionado: Regresión Logística

El modelo seleccionado es un pipeline scikit-learn compuesto por:

1. **StandardScaler:** Estandariza cada variable predictora restando la media y dividiendo por la desviación estándar, asegurando que las variables en diferentes escalas contribuyan equitativamente al modelo.
2. **LogisticRegression:** Clasificador multiclase configurado con `max_iter=2000` para garantizar la convergencia del algoritmo de optimización, y `multi_class='auto'` para seleccionar automáticamente entre OvR (One vs. Rest) y multinomial según el solver.

El modelo fue serializado con `joblib` y almacenado en el directorio `models/` para su reutilización posterior sin necesidad de reentrenamiento.

---

## 12. Resultados

### 12.1. Resultados de la Base de Datos

La base de datos `SIAQ_CalidadAire` fue implementada exitosamente en SQL Server con los siguientes volúmenes de datos:

| Tabla | Registros | Descripción |
|---|---|---|
| Estaciones | 7 | Estaciones de monitoreo de REMMAQ en Quito |
| MedicionesCalidadAire | 910 | Mediciones históricas de contaminantes (2021–2023) |
| VariablesMeteorologicas | 130 | Registros de variables climáticas de NASA POWER |
| MetricasModelo | 4 | Métricas de evaluación de los 4 modelos entrenados |
| Predicciones | 910 | Predicciones generadas por la Regresión Logística |
| **Total** | **1.961** | |

El dataset de mediciones cubre 7 estaciones geográficamente distribuidas en el Distrito Metropolitano de Quito, con 910 registros que representan el período 2021–2023, con una resolución temporal que varía entre mediciones diarias y mensuales según la estación.

### 12.2. Resultados del Modelo

Las métricas de evaluación del modelo seleccionado (Regresión Logística) sobre el conjunto de prueba (182 registros, 20% del dataset total) son:

| Métrica | Valor |
|---|---|
| Exactitud (Accuracy) | 0.9725 (97.25%) |
| F1-Score Macro | 0.7233 (72.33%) |
| Precisión Macro | 0.7456 (74.56%) |
| Recall Macro | 0.7042 (70.42%) |

La exactitud del 97.25% indica que el modelo clasifica correctamente 177 de los 182 registros del conjunto de prueba. El F1-Score macro de 0.7233 refleja un desempeño aceptable considerando el desequilibrio de clases y la ausencia de representación de las categorías "Muy mala" y "Peligrosa" en el dataset.

### 12.3. Predicciones Generadas

El modelo fue aplicado sobre la totalidad del dataset (910 registros) para generar predicciones y calcular la probabilidad de confianza para cada instancia. La distribución de las predicciones generadas es:

| Categoría Predicha | Cantidad | Porcentaje |
|---|---|---|
| Moderada | 670 | 73.6% |
| Buena | 164 | 18.0% |
| Mala | 76 | 8.4% |
| Muy mala | 0 | 0.0% |
| Peligrosa | 0 | 0.0% |
| **Total** | **910** | **100%** |

La distribución de predicciones es consistente con la distribución real de la variable objetivo en el dataset, lo que indica que el modelo no presenta sesgos sistemáticos de predicción hacia ninguna clase en particular dentro del rango observado.

### 12.4. Confianza de Predicción

La probabilidad de confianza de la predicción se calcula como la probabilidad máxima asignada por el modelo a la clase predicha para cada instancia. Los estadísticos de confianza son:

| Estadístico | Valor |
|---|---|
| Confianza promedio | 0.9365 (93.65%) |
| Confianza mínima | Variable por instancia |
| Porcentaje con confianza > 0.90 | Mayoría del dataset |

La confianza promedio del 93.65% indica que el modelo asigna, en promedio, una probabilidad superior al 93% a la clase que predice como la más probable, reflejando la solidez de la separación entre clases en el espacio de características. Este indicador fue almacenado en la columna `probabilidad_confianza` de la tabla `Predicciones` en SQL Server.

---

## 13. Reflexión Ética

El desarrollo e implementación de SIAQ exige un análisis riguroso de las implicaciones éticas del uso de inteligencia artificial para la toma de decisiones en el ámbito ambiental y de salud pública. A continuación se examinan seis dimensiones éticas fundamentales.

### 13.1. Transparencia y Explicabilidad Algorítmica

La Regresión Logística, a diferencia de modelos de mayor complejidad como las redes neuronales profundas, es un modelo inherentemente interpretable. Los coeficientes del modelo permiten identificar qué variables y en qué dirección influyen en la clasificación de la calidad del aire. Esta característica es éticamente relevante porque los responsables de políticas públicas y los técnicos ambientales pueden comprender y cuestionar las predicciones del sistema, en lugar de aceptarlas como dictámenes de una "caja negra".

Sin embargo, el pipeline con StandardScaler hace que los coeficientes estén en unidades estandarizadas, lo que requiere una capa adicional de interpretación para comunicar los resultados a audiencias no técnicas. Se recomienda complementar el sistema con herramientas de explicabilidad como SHAP (SHapley Additive exPlanations) en iteraciones futuras.

### 13.2. Equidad y No Discriminación

El sistema opera sobre datos ambientales agregados por estación geográfica, no sobre datos individuales de personas. No obstante, existe una dimensión de equidad espacial relevante: si las estaciones de monitoreo están concentradas en ciertos sectores de la ciudad (generalmente los más afluentes), el modelo podría tener menor capacidad predictiva para zonas periféricas donde la red de monitoreo es menos densa y donde residen frecuentemente los grupos socioeconómicos más vulnerables a la contaminación.

Esta limitación debe ser explícitamente reconocida al presentar los resultados del sistema, evitando que las predicciones para zonas sin cobertura de monitoreo sean extrapoladas sin la debida cautela.

### 13.3. Privacidad y Uso de Datos Públicos

SIAQ opera exclusivamente con datos de carácter público e institucional: mediciones de contaminantes publicadas por REMMAQ y datos climáticos del portal NASA POWER. No se utilizan datos personales ni información que permita identificar a individuos. Este diseño es éticamente adecuado y no genera conflictos con marcos regulatorios de protección de datos personales (como el RGPD europeo o la Ley Orgánica de Protección de Datos del Ecuador).

### 13.4. Limitaciones del Modelo y Riesgo de Sobreconfianza

La confianza promedio del 93.65% puede generar una percepción de infalibilidad que es éticamente peligrosa. El modelo fue entrenado con datos de un período específico (2021–2023) y puede no generalizar correctamente ante:

- Eventos de contaminación extraordinarios (erupciones volcánicas, incendios forestales masivos).
- Cambios estructurales en las fuentes de emisión (nuevas industrias, cambios en la flota vehicular).
- Datos de sensores mal calibrados o con fallos técnicos.
- Condiciones climáticas extremas no representadas en el dataset de entrenamiento.

Se debe documentar explícitamente que las predicciones de SIAQ son estimaciones probabilísticas basadas en patrones históricos, no certezas, y que deben ser validadas por expertos en calidad del aire antes de ser utilizadas para decisiones de política pública.

### 13.5. Supervisión Humana (Human-in-the-Loop)

Un principio ético fundamental en la aplicación de IA a decisiones de impacto público es mantener al ser humano en el centro del proceso de toma de decisiones. Las predicciones de SIAQ deben ser tratadas como una herramienta de apoyo a la decisión, no como un sustituto del juicio de técnicos especializados en calidad del aire, epidemiología ambiental o política pública.

Ningún protocolo de emergencia ambiental debería ser activado automáticamente en función exclusiva de las predicciones del sistema, sin la revisión y validación de personal técnico competente. Este principio debe ser comunicado de forma clara en toda documentación y presentación del sistema.

### 13.6. Responsabilidad y Gobernanza

El desarrollo y uso de SIAQ en un contexto real (no meramente académico) requeriría establecer mecanismos claros de gobernanza que definan: quién es responsable del mantenimiento y actualización del modelo, con qué frecuencia debe ser reentrenado con datos recientes, cómo se manejan los errores de predicción detectados y qué mecanismos existen para que ciudadanos y organizaciones cuestionen o apelen las decisiones tomadas con base en el sistema.

En su estado actual como prototipo académico, SIAQ establece los fundamentos técnicos sobre los cuales podría construirse un sistema de gobernanza responsable en un contexto de despliegue real.

---

## 14. Conclusiones

1. **Viabilidad técnica demostrada:** El proyecto SIAQ demuestra de forma concreta la viabilidad de construir un pipeline completo de análisis predictivo de la calidad del aire, integrando fuentes de datos públicos (REMMAQ, NASA POWER), procesamiento en Python, almacenamiento en SQL Server y modelos de aprendizaje automático de scikit-learn. El sistema funciona de forma modular y replicable en entornos con recursos tecnológicos estándar.

2. **La Regresión Logística como modelo óptimo:** Contrario a la intuición que sugeriría al Random Forest como el mejor modelo (por su mayor exactitud de 98.35%), el análisis basado en el F1-Score macro reveló que la Regresión Logística (F1-macro = 0.7233) supera marginalmente al Random Forest (F1-macro = 0.7224) y de forma significativa al KNN (F1-macro = 0.6316). Esta conclusión ilustra la importancia de elegir métricas de evaluación apropiadas al contexto del problema, especialmente cuando existe desequilibrio de clases.

3. **Patrones ambientales identificados:** El análisis exploratorio de los 910 registros de 7 estaciones durante 2021–2023 confirma patrones de estacionalidad en la calidad del aire de Quito: los meses de época seca (junio–agosto) concentran las mayores concentraciones de PM2.5, y existe una correlación negativa entre la velocidad del viento y la concentración de contaminantes. Estos hallazgos son consistentes con la literatura científica y avalan la calidad del dataset utilizado.

4. **Importancia del diseño de base de datos:** La implementación de `SIAQ_CalidadAire` con cinco tablas normalizadas, llaves foráneas e índices de rendimiento proporciona una infraestructura de datos robusta que garantiza la integridad, trazabilidad y escalabilidad del sistema. La capacidad de almacenar tanto los datos brutos procesados como las métricas del modelo y las predicciones generadas en un mismo repositorio centralizado facilita la auditabilidad del proceso completo.

5. **El desequilibrio de clases como desafío central:** La ausencia de registros en las categorías "Muy mala" y "Peligrosa" y la baja representación de "Mala" (8.4%) constituye el principal desafío técnico y ético del sistema. Un modelo entrenado con estos datos tiene limitada capacidad para predecir los eventos más críticos desde el punto de vista de salud pública. Esto señala la necesidad de ampliar el dataset histórico o aplicar técnicas de sobremuestreo sintético (como SMOTE) en iteraciones futuras.

6. **La dimensión ética es inseparable del diseño técnico:** El análisis ético realizado en la sección 13 revela que las decisiones técnicas de diseño del sistema (elección de modelo, métricas de evaluación, exclusión de variables, manejo del desequilibrio de clases) tienen implicaciones éticas directas. Un sistema de IA que clasifica la calidad del aire con impacto potencial en decisiones de salud pública no puede ser evaluado únicamente por sus métricas estadísticas; requiere un marco de transparencia, supervisión y responsabilidad que complemente su desempeño técnico.

---

## 15. Recomendaciones

### Corto Plazo (0–6 meses)

- **Ampliar el dataset:** Incorporar datos de años anteriores a 2021 (idealmente 2015–2020) para aumentar la representatividad del conjunto de entrenamiento, especialmente en las categorías "Mala" y "Muy mala".
- **Aplicar técnicas de balanceo de clases:** Implementar SMOTE (Synthetic Minority Over-sampling Technique) o class_weight='balanced' para mejorar el desempeño del modelo en las categorías minoritarias, que son las más relevantes desde el punto de vista de salud pública.
- **Añadir validación cruzada estratificada:** Reemplazar la división única train/test por k-fold cross-validation estratificada (k=5 o k=10) para obtener estimaciones más robustas del desempeño real del modelo.
- **Incorporar explicabilidad:** Implementar SHAP para generar explicaciones individuales de cada predicción, mejorando la transparencia del sistema.

### Mediano Plazo (6–18 meses)

- **Integración con API en tiempo real:** Evolucionar el prototipo para consumir datos de calidad del aire en tiempo real mediante la API de OpenAQ o directamente desde el portal de la Secretaría de Ambiente del DMQ, permitiendo predicciones con datos actualizados automáticamente.
- **Despliegue de interfaz de usuario:** Desarrollar un dashboard interactivo con Streamlit o Power BI que permita a técnicos y funcionarios públicos consultar predicciones, explorar tendencias históricas y recibir alertas cuando la calidad del aire predicha supere umbrales críticos.
- **Extensión geográfica:** Adaptar el sistema para cubrir otras ciudades del Ecuador (Guayaquil, Cuenca) o los valles aledaños a Quito (Calderón, Tumbaco, Los Chillos), ajustando las fuentes de datos y reentrenando el modelo con datos locales.

### Largo Plazo (18+ meses)

- **Modelos de series temporales:** Explorar arquitecturas de Deep Learning como LSTM (Long Short-Term Memory) o Transformers para realizar predicciones directamente sobre las series temporales de concentración de contaminantes, sin necesidad de construir una variable objetivo categórica.
- **Sistema de alerta temprana:** Integrar SIAQ con sistemas de comunicación institucional (correo electrónico, SMS, notificaciones push) para alertar automáticamente a autoridades de salud y ambiente ante predicciones de calidad de aire "Mala" o superior, siempre con supervisión humana en el proceso de decisión.
- **Publicación y apertura de datos:** Considerar la publicación de los datos procesados y el modelo entrenado como recursos de datos abiertos (open data), contribuyendo al ecosistema de investigación ambiental en el Ecuador y facilitando la replicación del sistema en otros contextos.

---

## 16. Bibliografía

1. Géron, A. (2022). *Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow* (3.ª ed.). O'Reilly Media.

2. Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., ... y Duchesnay, E. (2011). Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research*, 12, 2825–2830.

3. United States Environmental Protection Agency (EPA). (2024). *Air Quality Index (AQI) Basics*. Recuperado de https://www.airnow.gov/aqi/aqi-basics/

4. Secretaría de Ambiente del Municipio del Distrito Metropolitano de Quito. (2023). *Red de Monitoreo Atmosférico de Quito (REMMAQ) — Informes de Calidad del Aire*. Recuperado de https://www.quitoambiente.gob.ec/

5. NASA Langley Research Center (LaRC). (2024). *POWER (Prediction Of Worldwide Energy Resources) Data Access Viewer*. Recuperado de https://power.larc.nasa.gov/

6. Organización Mundial de la Salud (OMS). (2021). *WHO global air quality guidelines: Particulate matter (PM2.5 and PM10), ozone, nitrogen dioxide, sulfur dioxide and carbon monoxide*. World Health Organization. Recuperado de https://www.who.int/publications/i/item/9789240034228

7. Johansson, C., y Burman, L. (2021). Application of machine learning for air quality predictions and AQI classification in urban environments. *Atmospheric Environment*, 245, 117925.

8. Hagendorff, T. (2020). The Ethics of AI Ethics: An Evaluation of Guidelines. *Minds and Machines*, 30(1), 99–120. https://doi.org/10.1007/s11023-020-09517-8

9. McKinney, W. (2022). *Python for Data Analysis: Data Wrangling with pandas, NumPy & Jupyter* (3.ª ed.). O'Reilly Media.

10. Microsoft Corporation. (2024). *SQL Server Technical Documentation*. Recuperado de https://learn.microsoft.com/en-us/sql/sql-server/

---

## 17. Anexos

### Anexo A: Estructura del Repositorio

```
Sistema predicción calidad aire/
├── data/
│   ├── raw/
│   │   ├── mediciones_calidad_aire.csv
│   │   └── variables_meteorologicas.csv
│   └── processed/
│       ├── datos_limpios.csv
│       └── datos_modelo.csv
├── docs/
│   ├── plan_maestro.md
│   └── notebook_academico.md
├── models/
│   └── modelo_regresion_logistica.pkl
├── notebooks/
│   └── 01_analisis_predictivo_calidad_aire.ipynb
├── reports/
│   ├── img/
│   │   ├── evolucion_pm25.png
│   │   ├── evolucion_pm10.png
│   │   ├── promedio_pm25_estacion.png
│   │   ├── promedio_pm10_estacion.png
│   │   ├── promedio_mensual_pm25.png
│   │   ├── promedio_mensual_pm10.png
│   │   ├── relacion_temperatura_pm25.png
│   │   ├── relacion_viento_pm25.png
│   │   ├── matriz_correlacion.png
│   │   └── distribucion_categoria_calidad_aire.png
│   └── informe_tecnico_base.md
├── src/
│   ├── data_pipeline.py
│   ├── sql_integration.py
│   ├── eda_analysis.py
│   ├── model_training.py
│   └── generate_predictions.py
├── CHANGE_LOG.md
└── README.md
```

### Anexo B: Scripts del Sistema — Funciones Principales

**`src/data_pipeline.py`**
```python
# Funciones principales:
# - load_raw_data(): Carga archivos CSV desde data/raw/
# - clean_air_quality_data(df): Limpia y estandariza datos de calidad del aire
# - impute_missing_values(df): Imputación por mediana de valores nulos
# - create_quality_category(pm25_value): Asigna categoría EPA según valor PM2.5
# - save_processed_data(df, path): Exporta datos limpios a data/processed/
```

**`src/sql_integration.py`**
```python
# Funciones principales:
# - get_engine(): Crea motor SQLAlchemy para SQL Server (ODBC Driver 17)
# - create_tables(engine): Ejecuta DDL para crear las 5 tablas
# - insert_stations(df, engine): Carga tabla Estaciones
# - insert_measurements(df, engine): Carga tabla MedicionesCalidadAire
# - insert_meteorological(df, engine): Carga tabla VariablesMeteorologicas
# - create_indexes(engine): Crea índices de rendimiento
```

**`src/model_training.py`**
```python
# Funciones principales:
# - prepare_features(df): Selecciona las 12 variables predictoras
# - train_models(X_train, y_train): Entrena los 4 modelos con pipelines
# - evaluate_model(model, X_test, y_test): Calcula accuracy, F1-macro, precisión, recall
# - select_best_model(metrics_dict): Selecciona modelo por F1-macro
# - save_model(model, path): Serializa modelo con joblib
# - save_metrics_to_sql(metrics_df, engine): Inserta métricas en MetricasModelo
```

### Anexo C: Consultas SQL de Validación

```sql
-- 1. Conteo total por tabla
SELECT 'Estaciones' AS Tabla, COUNT(*) AS Registros FROM Estaciones
UNION ALL SELECT 'MedicionesCalidadAire', COUNT(*) FROM MedicionesCalidadAire
UNION ALL SELECT 'VariablesMeteorologicas', COUNT(*) FROM VariablesMeteorologicas
UNION ALL SELECT 'MetricasModelo', COUNT(*) FROM MetricasModelo
UNION ALL SELECT 'Predicciones', COUNT(*) FROM Predicciones;

-- 2. Distribución de predicciones con porcentaje
SELECT
    categoria_predicha,
    COUNT(*) AS frecuencia,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM Predicciones), 1) AS porcentaje
FROM Predicciones
GROUP BY categoria_predicha
ORDER BY frecuencia DESC;

-- 3. Promedio de PM2.5 por estación
SELECT e.nombre_estacion,
       ROUND(AVG(m.pm25), 2) AS promedio_pm25,
       ROUND(AVG(m.pm10), 2) AS promedio_pm10
FROM MedicionesCalidadAire m
INNER JOIN Estaciones e ON m.estacion_id = e.estacion_id
GROUP BY e.nombre_estacion
ORDER BY promedio_pm25 DESC;

-- 4. Métricas de los modelos ordenadas por F1-macro
SELECT nombre_modelo, accuracy, f1_macro, precision_macro, recall_macro
FROM MetricasModelo
ORDER BY f1_macro DESC;

-- 5. Confianza promedio de predicciones
SELECT
    ROUND(AVG(probabilidad_confianza), 4) AS confianza_promedio,
    ROUND(MIN(probabilidad_confianza), 4) AS confianza_minima,
    ROUND(MAX(probabilidad_confianza), 4) AS confianza_maxima
FROM Predicciones;

-- 6. Verificar integridad referencial
SELECT COUNT(*) AS HuerfanosPredicciones
FROM Predicciones p
LEFT JOIN MedicionesCalidadAire m ON p.medicion_id = m.medicion_id
WHERE m.medicion_id IS NULL;
```

### Anexo D: Gráficos Generados

Los siguientes 10 gráficos fueron generados por el script `src/eda_analysis.py` y se encuentran en el directorio `reports/img/`:

| Archivo | Descripción | Tipo |
|---|---|---|
| `evolucion_pm25.png` | Serie temporal mensual de concentración de PM2.5 (2021–2023) | Gráfico de líneas |
| `evolucion_pm10.png` | Serie temporal mensual de concentración de PM10 (2021–2023) | Gráfico de líneas |
| `promedio_pm25_estacion.png` | Concentración promedio de PM2.5 por estación de monitoreo | Gráfico de barras |
| `promedio_pm10_estacion.png` | Concentración promedio de PM10 por estación de monitoreo | Gráfico de barras |
| `promedio_mensual_pm25.png` | Promedio mensual de PM2.5 agregado sobre todos los años (estacionalidad) | Gráfico de barras |
| `promedio_mensual_pm10.png` | Promedio mensual de PM10 agregado sobre todos los años (estacionalidad) | Gráfico de barras |
| `relacion_temperatura_pm25.png` | Diagrama de dispersión entre temperatura y concentración de PM2.5 | Scatter plot con línea de tendencia |
| `relacion_viento_pm25.png` | Diagrama de dispersión entre velocidad del viento y concentración de PM2.5 | Scatter plot con línea de tendencia |
| `matriz_correlacion.png` | Mapa de calor de la matriz de correlación de Pearson entre todas las variables numéricas | Heatmap |
| `distribucion_categoria_calidad_aire.png` | Distribución de frecuencias de la variable `categoria_calidad` | Gráfico de barras |

### Anexo E: Repositorio del Proyecto

**Enlace al repositorio de GitHub:** [Insertar URL del repositorio público]

El repositorio contiene el código fuente completo del sistema SIAQ, incluyendo todos los scripts de Python, el notebook de análisis, los archivos de documentación y las visualizaciones generadas. Los datos brutos no se incluyen en el repositorio por razones de tamaño, pero se documentan las fuentes y el proceso de descarga en el archivo `README.md`.

---

*Documento generado como parte del desarrollo del Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito (SIAQ) — Prototipo Funcional Académico.*

*Fecha de última actualización: Mayo 2026.*
