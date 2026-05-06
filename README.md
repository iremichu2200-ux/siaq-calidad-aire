# SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito

**Estado actual del proyecto:** Fase 7 completada — Notebook académico  
**Tipo:** Prototipo funcional académico  
**Horas planificadas:** 340 horas  
**Última actualización:** 2026-05-05

---

## Descripción

SIAQ es un sistema de análisis predictivo y ético de la calidad del aire en Quito, Ecuador.
Utiliza datos históricos de contaminantes atmosféricos (PM2.5, PM10, CO, NO2, O3, SO2) y
variables meteorológicas (temperatura, humedad, viento, precipitación, radiación solar) para
predecir la categoría de calidad del aire mediante aprendizaje automático.

El sistema integra Python, SQL Server y Jupyter Notebook como herramientas principales,
y aplica un modelo Random Forest Classifier como modelo predictivo central.

---

## Objetivo general

Desarrollar un prototipo funcional de análisis predictivo de la calidad del aire en Quito
mediante inteligencia artificial, integrando datos históricos ambientales y variables
meteorológicas en una base de datos SQL Server para visualizar patrones, generar predicciones
y apoyar la toma de decisiones socioambientales desde una perspectiva ética.

---

## Tecnologías principales

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.9+ |
| Análisis de datos | Pandas, NumPy |
| Visualización | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn |
| Base de datos | SQL Server (SIAQ_CalidadAire) |
| Conexión Python-SQL | SQLAlchemy + pyodbc |
| Notebook | Jupyter Notebook |
| Variables de entorno | python-dotenv |
| Control de versiones | Git + GitHub |
| Documentación | Markdown |

---

## Estructura del proyecto

```
siaq-calidad-aire-sqlserver/
│
├── .claude/
│   ├── agents/              # Agentes especializados del proyecto
│   └── skills/              # Guías operativas por área técnica
│
├── data/
│   ├── raw/                 # Datos originales sin modificar (no versionados)
│   ├── processed/           # Datos limpios y transformados (no versionados)
│   └── sample/              # Dataset de ejemplo simulado (versionado)
│
├── database/
│   ├── 01_crear_base_datos.sql
│   ├── 02_crear_tablas.sql
│   ├── 03_indices.sql
│   ├── 04_procedimientos.sql
│   ├── 05_consultas_validacion.sql
│   └── README_DATABASE.md
│
├── notebooks/
│   └── 01_analisis_predictivo_calidad_aire.ipynb
│
├── scripts/
│   ├── 01_configuracion.py
│   ├── 02_recoleccion_datos.py
│   ├── 03_limpieza_datos.py
│   ├── 04_integracion_sql_server.py
│   ├── 05_entrenamiento_modelo.py
│   ├── 06_generar_predicciones.py
│   └── 07_visualizaciones.py
│
├── models/                  # Modelos entrenados (.pkl — no versionados)
├── reports/
│   ├── img/                 # Gráficos generados (no versionados)
│   ├── informe_tecnico_base.md
│   └── guia_presentacion_video.md
│
├── docs/
│   ├── plan_maestro.md
│   ├── backlog.md
│   ├── arquitectura.md
│   ├── fuentes_datos.md
│   ├── guia_instalacion.md
│   └── criterios_aceptacion.md
│
├── contexto_proyecto_siaq_sqlserver.md
├── README.md
├── CHANGE_LOG.md
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Instalación rápida

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/siaq-calidad-aire-sqlserver.git
cd siaq-calidad-aire-sqlserver
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate      # macOS/Linux

pip install -r requirements.txt
```

### 3. Configurar variables de entorno

```bash
copy .env.example .env       # Windows
cp .env.example .env          # macOS/Linux
```

Editar `.env` con los datos de conexión a SQL Server:

```env
SQL_SERVER=localhost
SQL_DATABASE=SIAQ_CalidadAire
SQL_USER=tu_usuario
SQL_PASSWORD=tu_contraseña
SQL_DRIVER=ODBC Driver 17 for SQL Server
```

### 4. Crear la base de datos SQL Server

Ejecutar en SQL Server Management Studio, en orden:

```
database/01_crear_base_datos.sql
database/02_crear_tablas.sql
database/03_indices.sql
database/04_procedimientos.sql
```

Ver `docs/guia_instalacion.md` para instrucciones detalladas.

---

## Integración con SQL Server

### 1. Configurar el archivo `.env`

Copiar `.env.example` a `.env` y completar con los datos de tu instancia de SQL Server:

```env
SQL_SERVER=localhost\SQLEXPRESS   # O el nombre de tu servidor
SQL_DATABASE=SIAQ_CalidadAire
SQL_USER=tu_usuario               # Dejar vacío para autenticación Windows
SQL_PASSWORD=tu_contrasena        # Dejar vacío para autenticación Windows
SQL_DRIVER=ODBC Driver 17 for SQL Server
SQL_TRUST_SERVER_CERTIFICATE=yes
SQL_ENCRYPT=no
```

> Para autenticación Windows integrada (sin usuario/contraseña), dejar `SQL_USER` y `SQL_PASSWORD` vacíos. El driver usará las credenciales del sistema operativo.

### 2. Ejecutar los scripts SQL Server en orden

Abrir SQL Server Management Studio (SSMS) y ejecutar en este orden:

```
database/01_crear_base_datos.sql   → Crea la base de datos SIAQ_CalidadAire
database/02_crear_tablas.sql       → Crea las 6 tablas con PK, FK y constraints
database/03_indices.sql            → Crea 16 índices de rendimiento
database/04_procedimientos.sql     → Crea 10 stored procedures con TRY/CATCH
```

### 3. Generar el dataset procesado y ejecutar la integración

```bash
# Paso 1: Generar dataset limpio (si no existe aún)
python scripts/03_limpieza_datos.py --solo-ejemplo

# Paso 2: Verificar conexión sin insertar datos
python scripts/04_integracion_sql_server.py --solo-validar

# Paso 3: Cargar datos en SQL Server
python scripts/04_integracion_sql_server.py
```

El script `04_integracion_sql_server.py`:
- Inserta las 7 estaciones REMMAQ con coordenadas y altitud.
- Carga 910 mediciones de calidad del aire en `MedicionesCalidadAire`.
- Carga 130 registros meteorológicos en `VariablesMeteorologicas`.
- Registra cada ejecución en `EjecucionesProceso` para auditoría.
- Evita duplicados si se ejecuta más de una vez.

### 4. Validar que los datos fueron cargados

Ejecutar en SSMS la **Sección G** de `database/05_consultas_validacion.sql`:

```sql
-- Conteo esperado después de la carga del dataset de ejemplo:
-- Estaciones              : 7
-- MedicionesCalidadAire   : 910
-- VariablesMeteorologicas : 130
-- EjecucionesProceso      : >= 1
```

O desde Python:

```python
import pandas as pd
from scripts.configuracion import crear_engine

engine = crear_engine(validar=True)
with engine.connect() as conn:
    print(pd.read_sql("SELECT COUNT(*) AS Total FROM dbo.MedicionesCalidadAire", conn))
engine.dispose()
```

---

## Análisis exploratorio y visualizaciones

### Ejecutar el script de visualizaciones

```bash
# Asegurarse de tener el dataset procesado (si aún no existe)
python scripts/03_limpieza_datos.py --solo-ejemplo

# Generar las 10 visualizaciones
python scripts/07_visualizaciones.py
```

### Dónde se guardan los gráficos

Todos los archivos PNG se guardan en `reports/img/`. Si la carpeta no existe, el script la crea automáticamente.

### Gráficos generados

| Archivo | Descripción | Uso en el informe |
|---|---|---|
| `evolucion_pm25.png` | Evolución temporal del PM2.5 con umbrales EPA | Sección análisis temporal |
| `evolucion_pm10.png` | Evolución temporal del PM10 con guía OMS | Sección análisis temporal |
| `promedio_pm25_estacion.png` | Promedio de PM2.5 por estación REMMAQ | Sección comparación espacial |
| `promedio_pm10_estacion.png` | Promedio de PM10 por estación REMMAQ | Sección comparación espacial |
| `promedio_mensual_pm25.png` | Promedio mensual de PM2.5 (todo el período) | Sección estacionalidad |
| `promedio_mensual_pm10.png` | Promedio mensual de PM10 (todo el período) | Sección estacionalidad |
| `relacion_temperatura_pm25.png` | Scatter temperatura vs PM2.5 por categoría | Sección variables meteorológicas |
| `relacion_viento_pm25.png` | Scatter velocidad del viento vs PM2.5 | Sección variables meteorológicas |
| `matriz_correlacion.png` | Heatmap de correlación entre variables numéricas | Sección selección de features |
| `distribucion_categoria_calidad_aire.png` | Distribución de categorías de calidad | Sección balance del dataset |

### Para qué sirven dentro del informe

Los gráficos del análisis exploratorio cumplen tres funciones clave en el proyecto:

1. **Describir los datos:** permiten mostrar la distribución, variación temporal y diferencias espaciales de los contaminantes sin necesidad de leer las tablas numéricas.
2. **Apoyar decisiones de modelado:** la matriz de correlación y el gráfico de distribución de categorías informan la selección de features y la elección de la métrica de evaluación del modelo.
3. **Comunicar resultados:** son las imágenes principales del informe técnico y del notebook académico, y permiten a audiencias no técnicas entender el impacto ambiental del proyecto.

Ver `docs/analisis_exploratorio.md` para interpretaciones detalladas de cada gráfico.

---

## Modelo predictivo

### Ejecutar el entrenamiento

```bash
# Paso previo: asegurarse de tener el dataset procesado
python scripts/03_limpieza_datos.py --solo-ejemplo

# Entrenar y comparar los 4 modelos
python scripts/05_entrenamiento_modelo.py
```

### Modelos comparados

| Modelo | Accuracy | F1 Macro |
|---|---:|---:|
| Árbol de Decisión | 0.9670 | 0.7105 |
| Random Forest | 0.9835 | 0.7224 |
| **Regresión Logística** | 0.9725 | **0.7233** |
| KNN | 0.8846 | 0.6316 |

**Modelo seleccionado:** Regresión Logística (F1-score macro más alto = 0.7233)

### Archivos generados

| Archivo | Descripción |
|---|---|
| `models/modelo_calidad_aire.pkl` | Modelo guardado con joblib (Pipeline + imputer) |
| `models/metadata_modelo_calidad_aire.json` | Metadatos: nombre, métricas, variables, distribución de clases |
| `reports/img/matriz_confusion_modelo.png` | Evaluación del mejor modelo por clase |
| `reports/img/comparacion_modelos_accuracy.png` | Comparación visual de accuracy entre modelos |
| `reports/img/comparacion_modelos_f1.png` | Comparación visual de F1-score entre modelos |
| `reports/img/importancia_variables.png` | Importancia de variables (solo para árbol/Random Forest) |

### Métricas en SQL Server

Las métricas de los 4 modelos se registran automáticamente en la tabla `dbo.MetricasModelo`.
Consulta desde SSMS:

```sql
SELECT NombreModelo, Accuracy, F1ScoreMacro, EsModeloActivo
FROM dbo.MetricasModelo
ORDER BY F1ScoreMacro DESC;
```

Ver `docs/modelo_predictivo.md` para documentación completa: variables, métricas, limitaciones y consideraciones éticas.

---

## Predicciones y almacenamiento de resultados

### Ejecutar el script de predicciones

```bash
# Paso previo: asegurarse de tener el modelo entrenado
python scripts/05_entrenamiento_modelo.py

# Generar predicciones y guardar en CSV + SQL Server
python scripts/06_generar_predicciones.py
```

### Dónde se guarda el CSV de predicciones

El CSV se guarda en `data/processed/predicciones_generadas.csv` con las columnas:

| Columna | Descripción |
|---|---|
| `fecha` | Fecha de la medición |
| `estacion` | Nombre de la estación de monitoreo |
| `categoria_real` | Categoría observada en los datos reales |
| `categoria_predicha` | Categoría estimada por el modelo |
| `confianza_prediccion` | Probabilidad máxima asignada por predict_proba |
| `modelo_utilizado` | Nombre del modelo que generó la predicción |
| `fecha_generacion` | Timestamp de cuándo se generó la predicción |
| `pm25` | Valor de PM2.5 del registro original |
| `pm10` | Valor de PM10 del registro original |
| `temperatura` | Temperatura del día |
| `humedad` | Humedad relativa del día |
| `velocidad_viento` | Velocidad del viento del día |

### Tabla SQL Server donde se guardan

Las predicciones se insertan en `dbo.Predicciones` con deduplicación automática.

```sql
-- Consultar en SSMS
SELECT COUNT(*) AS TotalPredicciones FROM dbo.Predicciones;

SELECT CategoriaPredicha, COUNT(*) AS Total,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS Porcentaje
FROM dbo.Predicciones
GROUP BY CategoriaPredicha
ORDER BY Total DESC;
```

### Resultados del dataset de ejemplo (910 predicciones)

| Categoría | Total | % |
|---|---:|---:|
| Moderada | 670 | 73.6% |
| Buena | 164 | 18.0% |
| Mala | 76 | 8.4% |

Confianza promedio: **0.9365** (el modelo es altamente seguro en la mayoría de predicciones).

### Cómo interpretar los resultados

- **`categoria_predicha`**: La clase que el modelo estima para esa fecha/estación.
- **`confianza_prediccion`**: Valores ≥ 0.90 indican alta certeza; valores cercanos a 0.50 indican predicción en el límite entre categorías adyacentes.
- **`categoria_real`** vs **`categoria_predicha`**: Comparar estas columnas permite calcular el accuracy real del modelo sobre todo el dataset histórico.

Ver `docs/predicciones.md` para documentación completa: variables de entrada, significado de confianza, limitaciones y consideraciones éticas.

---

## Notebook académico

El notebook `notebooks/01_analisis_predictivo_calidad_aire.ipynb` es el entregable académico
principal del proyecto. Integra en un solo documento reproducible todas las fases del pipeline:
análisis exploratorio, entrenamiento de modelos, evaluación y reflexión ética.

### Abrir el notebook

```bash
# Desde la raíz del proyecto
jupyter notebook

# O directamente
jupyter notebook notebooks/01_analisis_predictivo_calidad_aire.ipynb
```

### Contenido del notebook (22 secciones)

| Sección | Tipo | Descripción |
|---|---|---|
| 1. Introducción | Markdown | Contexto de calidad del aire en Quito y motivación |
| 2. Objetivos | Markdown | Objetivo general y 7 objetivos específicos |
| 3. Flujo del sistema | Markdown | Diagrama del pipeline de 9 etapas + tabla SQL Server |
| 4. Importación de librerías | Código | pandas, numpy, matplotlib, seaborn, sklearn, joblib |
| 5. Carga del dataset | Código | Carga de `dataset_modelo.csv`, validación, distribución |
| 6. Descripción del dataset | Markdown | Tabla de variables por categoría |
| 7. Limpieza y procesamiento | Código | Resumen del pipeline de transformaciones |
| 8. Análisis exploratorio (AED) | Código | 15 gráficos inline: temporal, estacional, correlación |
| 9. Interpretación del AED | Markdown | Análisis por figura con hallazgos clave |
| 10. Preparación del modelo | Código | Selección de features, split 80/20, imputación |
| 11. Entrenamiento de modelos | Código | 4 modelos (DT, RF, LR, KNN) con mismos params que script 05 |
| 12. Evaluación de modelos | Código | Tabla comparativa, gráficos accuracy/F1, matriz de confusión |
| 13. Selección del mejor modelo | Código | Justificación del criterio F1-macro sobre accuracy |
| 14. Carga del modelo guardado | Código | Carga de `.pkl` y display de metadata JSON |
| 15. Generación de predicciones | Código | Carga de CSV, distribución de categorías, confianza |
| 16. Integración SQL Server | Markdown | Consultas de validación, estructura de la BD |
| 17. Resultados principales | Markdown | Tabla de resultados del pipeline completo |
| 18. Reflexión ética | Markdown | 6 dimensiones éticas: datos, sesgo, supervisión, privacidad |
| 19. Limitaciones | Markdown | 8 limitaciones con implicaciones |
| 20. Conclusiones | Markdown | 5 conclusiones académicas |
| 21. Recomendaciones | Markdown | 9 recomendaciones (corto/mediano/largo plazo) |
| 22. Anexos | Markdown | Estructura del repo, tabla de scripts, métricas, referencias |

### Prerrequisitos para ejecutar el notebook

Antes de ejecutar el notebook, verificar que existan los archivos:
- `data/processed/dataset_modelo.csv` (ejecutar `python scripts/03_limpieza_datos.py --solo-ejemplo`)
- `models/modelo_calidad_aire.pkl` (ejecutar `python scripts/05_entrenamiento_modelo.py`)
- `data/processed/predicciones_generadas.csv` (ejecutar `python scripts/06_generar_predicciones.py`)

Ver `docs/notebook_academico.md` para detalles sobre la estructura y uso del notebook.

---

## Ejecución por fases

```bash
# Fase 2: Pipeline de datos
python scripts/01_configuracion.py
python scripts/02_recoleccion_datos.py
python scripts/03_limpieza_datos.py

# Fase 3: Integración SQL Server
python scripts/04_integracion_sql_server.py

# Fase 4-5: Análisis y modelo
python scripts/07_visualizaciones.py
python scripts/05_entrenamiento_modelo.py

# Fase 6: Predicciones
python scripts/06_generar_predicciones.py

# Notebook académico
jupyter notebook
# Abrir: notebooks/01_analisis_predictivo_calidad_aire.ipynb
```

---

## Categorías de calidad del aire

| Categoría | PM2.5 (µg/m³) | Descripción |
|---|---|---|
| Buena | ≤ 12.0 | Bajo nivel de contaminación |
| Moderada | 12.1 – 35.4 | Riesgo para personas sensibles |
| Mala | 35.5 – 55.4 | Riesgo para grupos sensibles |
| Muy mala | 55.5 – 150.4 | Riesgo alto para la población |
| Peligrosa | > 150.4 | Riesgo grave para la salud |

---

## Fases de desarrollo

| Fase | Descripción | Estado |
|---|---|---|
| Fase 0 | Preparación del entorno y trazabilidad | ✅ Completado |
| Fase 1 | Diseño técnico y base de datos SQL Server | ✅ Completado |
| Fase 2 | Pipeline de datos | ✅ Completado |
| Fase 3 | Integración con SQL Server | ✅ Completado |
| Fase 4 | Análisis exploratorio y visualizaciones | ✅ Completado |
| Fase 5 | Modelo predictivo | ✅ Completado |
| Fase 6 | Predicciones y almacenamiento | ✅ Completado |
| Fase 7 | Notebook académico | ✅ Completado |
| Fase 8 | Documentación final | ⬜ Pendiente |
| Fase 9 | Revisión QA y cierre | ⬜ Pendiente |

---

## Conectar a GitHub (si el repositorio es nuevo)

Si acabas de clonar localmente, conecta al remoto con:

```bash
git remote add origin https://github.com/TU_USUARIO/siaq-calidad-aire-sqlserver.git
git branch -M main
git push -u origin main
```

---

## Consideraciones éticas

Este sistema trabaja con datos ambientales públicos. Sus predicciones son estimaciones
estadísticas basadas en datos históricos y **no deben usarse como única fuente de decisión**
en situaciones de emergencia ambiental o políticas públicas. Se recomienda supervisión
humana de cualquier resultado generado por el sistema.

Ver la sección de reflexión ética en el notebook para un análisis detallado.

---

## Fuentes de datos

- **REMMAQ Quito** — Red Metropolitana de Monitoreo Atmosférico.
- **NASA POWER** — Variables meteorológicas históricas.
- **Dataset de ejemplo** — Datos simulados para demostración del sistema (`data/sample/`).

---

## Créditos

Proyecto desarrollado como prototipo funcional académico para demostrar la aplicación
de ciencia de datos e inteligencia artificial en problemas socioambientales reales.

Sistema: SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito
