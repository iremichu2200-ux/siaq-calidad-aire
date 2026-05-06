# SIAQ: Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito mediante IA

**Estado actual del proyecto:** Fase 8 completada — Documentación final  
**Tipo:** Prototipo funcional académico  
**Horas planificadas:** 340 horas  
**Última actualización:** 2026-05-06

---

## 1. Descripción

SIAQ (Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito) es un prototipo funcional académico que aplica técnicas de ciencia de datos e inteligencia artificial para analizar y predecir la calidad del aire en la ciudad de Quito, Ecuador.

El sistema integra datos históricos de contaminantes atmosféricos (PM2.5, PM10, CO, NO2, O3, SO2) y variables meteorológicas (temperatura, humedad relativa, velocidad del viento, precipitación y radiación solar) de las 7 estaciones de monitoreo de la Red Metropolitana de Monitoreo Atmosférico de Quito (REMMAQ), correspondientes al período 2021–2023.

Mediante un pipeline estructurado de 7 scripts Python y un notebook académico reproducible, SIAQ ejecuta las etapas de recolección, limpieza, integración en SQL Server, análisis exploratorio, entrenamiento de modelos de clasificación, generación de predicciones y visualización de resultados. El modelo seleccionado (Regresión Logística) alcanza un F1-score macro de 0.7233 y una exactitud del 97.25%, generando 910 predicciones categorizadas según los umbrales EPA para PM2.5.

El proyecto se enmarca en el contexto académico de inteligencia artificial aplicada a problemas socioambientales, y está diseñado para ser completamente reproducible a partir del dataset de ejemplo incluido en el repositorio.

---

## 2. Objetivo general

Desarrollar un prototipo funcional de análisis predictivo de la calidad del aire en Quito mediante inteligencia artificial, integrando datos históricos ambientales y variables meteorológicas en una base de datos SQL Server para visualizar patrones, generar predicciones categorizadas y apoyar la comprensión del fenómeno de contaminación atmosférica desde una perspectiva técnica y ética.

---

## 3. Objetivos específicos

1. Diseñar y construir una base de datos relacional en SQL Server (SIAQ_CalidadAire) con tablas normalizadas para estaciones, mediciones, variables meteorológicas, métricas de modelo, predicciones y auditoría de ejecuciones.
2. Implementar un pipeline de recolección y limpieza de datos que procese registros de contaminantes atmosféricos y variables meteorológicas de 7 estaciones REMMAQ del período 2021–2023.
3. Realizar un análisis exploratorio de datos (AED) completo que identifique patrones temporales, estacionales y espaciales en los contaminantes PM2.5 y PM10, apoyado en al menos 10 visualizaciones.
4. Entrenar y comparar cuatro modelos de clasificación supervisada (Árbol de Decisión, Random Forest, Regresión Logística y KNN) para predecir la categoría de calidad del aire, evaluados mediante accuracy y F1-score macro.
5. Seleccionar el modelo con mejor F1-score macro, guardarlo con metadatos en formato joblib/JSON y registrar las métricas de todos los modelos en la tabla SQL Server correspondiente.
6. Generar 910 predicciones categorizadas sobre el dataset histórico y almacenarlas en la tabla SQL Server `dbo.Predicciones`, incluyendo la confianza de predicción por registro.
7. Documentar el proyecto completo en un notebook académico Jupyter reproducible que integre análisis exploratorio, entrenamiento, evaluación, reflexión ética, conclusiones y recomendaciones.

---

## 4. Problema abordado

La calidad del aire es uno de los principales desafíos ambientales y de salud pública en ciudades latinoamericanas de alta densidad y altitud, como Quito. La exposición crónica a PM2.5 se asocia con enfermedades respiratorias, cardiovasculares y mortalidad prematura, según la Organización Mundial de la Salud (OMS).

A pesar de contar con una red de monitoreo continuo (REMMAQ), los datos disponibles históricamente no han sido procesados de forma sistemática para generar modelos predictivos accesibles y reproducibles que puedan apoyar la comprensión del fenómeno y la toma de decisiones.

SIAQ aborda este problema construyendo un pipeline de extremo a extremo —desde la ingesta de datos hasta la predicción y visualización— utilizando herramientas de código abierto ampliamente adoptadas en la industria y la academia (Python, scikit-learn, SQL Server), con énfasis en la transparencia metodológica y la consideración de las limitaciones éticas del sistema.

---

## 5. Alcance del sistema (versión 1)

### Lo que hace SIAQ v1

- Ingesta, limpia y almacena en SQL Server datos históricos de 7 estaciones de monitoreo (2021–2023).
- Realiza análisis exploratorio con 10 visualizaciones sobre contaminantes y variables meteorológicas.
- Entrena y compara 4 modelos de clasificación supervisada para predecir la categoría de calidad del aire (PM2.5) según umbrales EPA.
- Genera 910 predicciones sobre el dataset histórico con confianza estimada y las almacena en SQL Server.
- Produce un notebook académico reproducible con 22 secciones que documenta el pipeline completo.
- Registra métricas de los modelos y ejecuciones del proceso en tablas de auditoría SQL Server.

### Lo que NO hace SIAQ v1

- No realiza predicciones en tiempo real ni consume APIs de datos en vivo.
- No conecta directamente a sensores físicos ni a la API pública de REMMAQ.
- No despliega un servicio web, API REST ni interfaz gráfica de usuario (GUI).
- No modela contaminantes distintos a PM2.5 como variable objetivo (aunque PM10, CO, NO2, O3 y SO2 se incluyen como features).
- No realiza predicciones para fechas futuras (trabaja sobre datos históricos).
- No garantiza exactitud operacional para uso en políticas públicas o emergencias ambientales.

---

## 6. Tecnologías utilizadas

| Componente | Tecnología |
|---|---|
| Lenguaje de programación | Python 3.9+ |
| Análisis y manipulación de datos | Pandas, NumPy |
| Aprendizaje automático | Scikit-learn |
| Serialización de modelos | Joblib |
| Visualización de datos | Matplotlib, Seaborn |
| Base de datos relacional | SQL Server LocalDB (localdb\MSSQLLocalDB) |
| Conexión Python–SQL Server | SQLAlchemy + pyodbc |
| Driver de base de datos | ODBC Driver 17 for SQL Server |
| Entorno de notebook | Jupyter Notebook |
| Variables de entorno | python-dotenv |
| Control de versiones | Git + GitHub |
| Editor de código | Visual Studio Code |
| Documentación | Markdown |

---

## 7. Arquitectura general del sistema

```
┌─────────────────────────────────────────────────────────────────┐
│                        SIAQ — PIPELINE                          │
└─────────────────────────────────────────────────────────────────┘

  [Datos REMMAQ / Dataset de ejemplo]
           │
           ▼
  ┌─────────────────┐
  │  01_configuracion│  → Valida entorno, dependencias y .env
  └────────┬────────┘
           │
           ▼
  ┌──────────────────────┐
  │  02_recoleccion_datos │  → Genera/carga dataset histórico (910 filas × 17 cols)
  └────────┬─────────────┘
           │
           ▼
  ┌──────────────────────┐
  │  03_limpieza_datos    │  → Imputa nulos, normaliza, categoriza PM2.5
  └────────┬─────────────┘
           │
           ▼
  ┌────────────────────────────┐
  │  04_integracion_sql_server  │  → Inserta Estaciones, Mediciones,
  └────────┬───────────────────┘     VariablesMeteo, EjecucionesProceso
           │
           ▼
  ┌─────────────────────────┐
  │  05_entrenamiento_modelo │  → Entrena DT, RF, LR, KNN
  └────────┬────────────────┘     Guarda .pkl + JSON + MetricasModelo
           │
           ▼
  ┌──────────────────────────┐
  │  06_generar_predicciones  │  → 910 predicciones → CSV + dbo.Predicciones
  └────────┬─────────────────┘
           │
           ▼
  ┌───────────────────┐
  │  07_visualizaciones│  → 10 gráficos PNG → reports/img/
  └────────┬──────────┘
           │
           ▼
  ┌────────────────────────────────────────┐
  │  Notebook académico (Jupyter)           │
  │  01_analisis_predictivo_calidad_aire    │
  │  .ipynb — 22 secciones reproducibles   │
  └────────────────────────────────────────┘

           ┌─────────────────────────────────┐
           │    SQL Server: SIAQ_CalidadAire  │
           ├─────────────────────────────────┤
           │  dbo.Estaciones                  │  7 registros
           │  dbo.MedicionesCalidadAire        │  910 registros
           │  dbo.VariablesMeteorologicas      │  130 registros
           │  dbo.MetricasModelo               │  4 registros
           │  dbo.Predicciones                 │  910 registros
           │  dbo.EjecucionesProceso           │  auditoría
           └─────────────────────────────────┘
```

---

## 8. Flujo del sistema

1. **Configuración:** El script `01_configuracion.py` valida que el entorno Python, las dependencias y el archivo `.env` estén correctamente configurados.
2. **Recolección de datos:** `02_recoleccion_datos.py` carga o genera el dataset histórico de 910 registros con 17 variables (contaminantes + meteorológicas).
3. **Limpieza y transformación:** `03_limpieza_datos.py` imputa valores faltantes, normaliza variables y asigna la categoría de calidad del aire según umbrales EPA para PM2.5.
4. **Integración SQL Server:** `04_integracion_sql_server.py` inserta los datos limpios en las tablas relacionales de SQL Server, registrando cada ejecución para auditoría.
5. **Entrenamiento del modelo:** `05_entrenamiento_modelo.py` entrena y evalúa 4 clasificadores, selecciona el de mayor F1-score macro (Regresión Logística), lo guarda en formato `.pkl` con metadatos JSON y registra las métricas de todos los modelos en SQL Server.
6. **Generación de predicciones:** `06_generar_predicciones.py` aplica el modelo entrenado sobre el dataset histórico completo, genera 910 predicciones con confianza estimada y las almacena en CSV y en la tabla `dbo.Predicciones`.
7. **Visualización:** `07_visualizaciones.py` produce 10 gráficos PNG sobre contaminantes, variables meteorológicas y distribución de categorías, guardados en `reports/img/`.
8. **Notebook académico:** El notebook Jupyter integra y documenta de forma reproducible todas las etapas anteriores, incluyendo análisis exploratorio, evaluación de modelos, reflexión ética y conclusiones.
9. **Documentación final:** El informe técnico, el notebook y la documentación del repositorio conforman el entregable académico del proyecto.

---

## 9. Estructura del proyecto

```
siaq-calidad-aire-sqlserver/
│
├── .claude/
│   ├── agents/              # Agentes especializados del proyecto
│   └── skills/              # Guías operativas por área técnica
│
├── data/
│   ├── raw/                 # Datos originales sin modificar (no versionados)
│   ├── processed/           # Datos limpios, modelo y predicciones (no versionados)
│   └── sample/              # Dataset de ejemplo simulado (versionado)
│
├── database/
│   ├── 01_crear_base_datos.sql     # Crea SIAQ_CalidadAire
│   ├── 02_crear_tablas.sql         # Define 6 tablas con PK, FK y constraints
│   ├── 03_indices.sql              # 16 índices de rendimiento
│   ├── 04_procedimientos.sql       # 10 stored procedures con TRY/CATCH
│   ├── 05_consultas_validacion.sql # Validaciones post-carga
│   └── README_DATABASE.md          # Documentación del esquema
│
├── notebooks/
│   └── 01_analisis_predictivo_calidad_aire.ipynb  # Notebook académico (22 secciones)
│
├── scripts/
│   ├── 01_configuracion.py         # Validación de entorno y dependencias
│   ├── 02_recoleccion_datos.py     # Carga y generación del dataset
│   ├── 03_limpieza_datos.py        # Limpieza, imputación y categorización
│   ├── 04_integracion_sql_server.py# Carga a SQL Server con auditoría
│   ├── 05_entrenamiento_modelo.py  # Entrenamiento y selección del modelo
│   ├── 06_generar_predicciones.py  # Predicciones sobre el dataset histórico
│   └── 07_visualizaciones.py       # Generación de 10 gráficos PNG
│
├── models/                         # Modelos entrenados (no versionados)
│   ├── modelo_calidad_aire.pkl     # Pipeline entrenado (joblib)
│   └── metadata_modelo_calidad_aire.json  # Metadatos del modelo
│
├── reports/
│   ├── img/                        # Gráficos PNG generados (no versionados)
│   └── informe_tecnico_base.md     # Informe técnico del proyecto
│
├── docs/
│   ├── plan_maestro.md             # Plan de trabajo por fases
│   ├── notebook_academico.md       # Documentación del notebook
│   ├── backlog.md                  # Backlog de tareas
│   ├── arquitectura.md             # Diseño técnico del sistema
│   ├── fuentes_datos.md            # Descripción de fuentes de datos
│   ├── guia_instalacion.md         # Guía detallada de instalación
│   └── criterios_aceptacion.md     # Criterios de aceptación por fase
│
├── contexto_proyecto_siaq_sqlserver.md  # Contexto narrativo del proyecto
├── README.md                       # Este archivo
├── CHANGE_LOG.md                   # Historial de cambios por fase
├── requirements.txt                # Dependencias Python del proyecto
├── .env.example                    # Plantilla de variables de entorno
└── .gitignore                      # Archivos excluidos del repositorio
```

---

## 10. Requisitos de instalación

### Requisitos previos del sistema

| Herramienta | Versión mínima | Notas |
|---|---|---|
| Python | 3.9+ | Se recomienda 3.10 o 3.11 |
| SQL Server | LocalDB 2019+ | `localdb\MSSQLLocalDB` incluido con Visual Studio o instalable por separado |
| ODBC Driver 17 for SQL Server | 17.x | Disponible en [Microsoft](https://learn.microsoft.com/es-es/sql/connect/odbc/download-odbc-driver-for-sql-server) |
| Git | 2.30+ | Para clonar el repositorio y gestionar versiones |
| Visual Studio Code | Última versión | Recomendado; con extensión Python y Jupyter |
| Jupyter Notebook | Incluido en requirements.txt | O instalar con `pip install notebook` |

### Verificar SQL Server LocalDB

```powershell
# Verificar instancia disponible
sqllocaldb info

# Si no existe MSSQLLocalDB, crearla
sqllocaldb create MSSQLLocalDB

# Iniciar la instancia
sqllocaldb start MSSQLLocalDB
```

---

## 11. Configuración del archivo .env

Copiar la plantilla e ingresar los valores de tu entorno:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Contenido del archivo `.env` para SQL Server LocalDB (configuración por defecto del proyecto):

```env
# Conexión a SQL Server LocalDB
SQL_SERVER=(localdb)\MSSQLLocalDB
SQL_DATABASE=SIAQ_CalidadAire
SQL_USER=
SQL_PASSWORD=
SQL_DRIVER=ODBC Driver 17 for SQL Server
SQL_TRUST_SERVER_CERTIFICATE=yes
SQL_ENCRYPT=no

# Rutas del proyecto
DATA_RAW_PATH=data/raw
DATA_PROCESSED_PATH=data/processed
MODELS_PATH=models
REPORTS_PATH=reports/img
```

> **Nota:** Para SQL Server LocalDB con autenticación Windows integrada, dejar `SQL_USER` y `SQL_PASSWORD` vacíos. El driver utilizará las credenciales del sistema operativo.

> **Seguridad:** El archivo `.env` contiene credenciales locales y está incluido en `.gitignore`. Nunca subir este archivo al repositorio.

---

## 12. Instalación de dependencias

```bash
# 1. Clonar el repositorio
git clone https://github.com/TU_USUARIO/siaq-calidad-aire-sqlserver.git
cd siaq-calidad-aire-sqlserver

# 2. Crear entorno virtual
python -m venv venv

# 3. Activar el entorno virtual
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

# 4. Instalar dependencias
pip install -r requirements.txt
```

Dependencias principales declaradas en `requirements.txt`:

```
pandas>=1.5.0
numpy>=1.23.0
scikit-learn>=1.1.0
SQLAlchemy>=1.4.0
pyodbc>=4.0.35
joblib>=1.2.0
matplotlib>=3.6.0
seaborn>=0.12.0
python-dotenv>=0.21.0
notebook>=6.5.0
```

---

## 13. Creación de la base de datos SQL Server

Los scripts SQL deben ejecutarse en SQL Server Management Studio (SSMS) o mediante `sqlcmd`, en el siguiente orden:

```sql
-- Paso 1: Crear la base de datos
-- Abrir: database/01_crear_base_datos.sql
-- Crea: SIAQ_CalidadAire con configuración de collation y filegroup

-- Paso 2: Crear las tablas
-- Abrir: database/02_crear_tablas.sql
-- Crea: Estaciones, MedicionesCalidadAire, VariablesMeteorologicas,
--        MetricasModelo, Predicciones, EjecucionesProceso

-- Paso 3: Crear índices
-- Abrir: database/03_indices.sql
-- Crea: 16 índices de rendimiento sobre claves foráneas y columnas de filtro frecuente

-- Paso 4: Crear procedimientos almacenados
-- Abrir: database/04_procedimientos.sql
-- Crea: 10 stored procedures con manejo de errores TRY/CATCH
```

### Ejecutar desde línea de comandos (alternativa)

```powershell
# Con sqlcmd (requiere SQL Server Tools instaladas)
sqlcmd -S "(localdb)\MSSQLLocalDB" -i database\01_crear_base_datos.sql
sqlcmd -S "(localdb)\MSSQLLocalDB" -i database\02_crear_tablas.sql
sqlcmd -S "(localdb)\MSSQLLocalDB" -i database\03_indices.sql
sqlcmd -S "(localdb)\MSSQLLocalDB" -i database\04_procedimientos.sql
```

---

## 14. Ejecución de scripts Python en orden

Una vez configurado el entorno y la base de datos, ejecutar los scripts en el siguiente orden:

```bash
# Paso 1: Validar el entorno y las dependencias
python scripts/01_configuracion.py

# Paso 2: Generar o cargar el dataset histórico
python scripts/02_recoleccion_datos.py

# Paso 3: Limpiar, imputar y categorizar los datos
python scripts/03_limpieza_datos.py

# Paso 4: Integrar los datos en SQL Server
python scripts/04_integracion_sql_server.py

# Paso 5: Entrenar y evaluar los modelos predictivos
python scripts/05_entrenamiento_modelo.py

# Paso 6: Generar predicciones y almacenarlas en SQL Server
python scripts/06_generar_predicciones.py

# Paso 7: Generar las visualizaciones (gráficos PNG)
python scripts/07_visualizaciones.py
```

### Opciones adicionales

```bash
# Limpieza con dataset de ejemplo (sin datos reales)
python scripts/03_limpieza_datos.py --solo-ejemplo

# Validar conexión a SQL Server sin insertar datos
python scripts/04_integracion_sql_server.py --solo-validar
```

---

## 15. Integración SQL Server

### Estructura de la base de datos

| Tabla | Descripción | Registros |
|---|---|---:|
| `dbo.Estaciones` | 7 estaciones REMMAQ con coordenadas y altitud | 7 |
| `dbo.MedicionesCalidadAire` | Mediciones de contaminantes por estación y fecha | 910 |
| `dbo.VariablesMeteorologicas` | Variables meteorológicas por fecha | 130 |
| `dbo.MetricasModelo` | Métricas de los 4 modelos entrenados | 4 |
| `dbo.Predicciones` | Predicciones generadas con confianza estimada | 910 |
| `dbo.EjecucionesProceso` | Registro de auditoría de cada ejecución del pipeline | Variable |

### Validación de carga

Ejecutar en SSMS la sección de validación de `database/05_consultas_validacion.sql`:

```sql
-- Conteo esperado por tabla
SELECT 'Estaciones'             AS Tabla, COUNT(*) AS Total FROM dbo.Estaciones
UNION ALL
SELECT 'MedicionesCalidadAire', COUNT(*) FROM dbo.MedicionesCalidadAire
UNION ALL
SELECT 'VariablesMeteorologicas', COUNT(*) FROM dbo.VariablesMeteorologicas
UNION ALL
SELECT 'MetricasModelo',        COUNT(*) FROM dbo.MetricasModelo
UNION ALL
SELECT 'Predicciones',          COUNT(*) FROM dbo.Predicciones;
```

### Consulta de métricas de modelos

```sql
SELECT NombreModelo, Accuracy, F1ScoreMacro, EsModeloActivo
FROM dbo.MetricasModelo
ORDER BY F1ScoreMacro DESC;
```

---

## 16. Generación de visualizaciones

```bash
python scripts/07_visualizaciones.py
```

Los archivos PNG se guardan automáticamente en `reports/img/`:

| Archivo | Descripción |
|---|---|
| `evolucion_pm25.png` | Evolución temporal del PM2.5 con umbrales EPA |
| `evolucion_pm10.png` | Evolución temporal del PM10 con guía OMS |
| `promedio_pm25_estacion.png` | Promedio de PM2.5 por estación REMMAQ |
| `promedio_pm10_estacion.png` | Promedio de PM10 por estación REMMAQ |
| `promedio_mensual_pm25.png` | Promedio mensual de PM2.5 (2021–2023) |
| `promedio_mensual_pm10.png` | Promedio mensual de PM10 (2021–2023) |
| `relacion_temperatura_pm25.png` | Dispersión temperatura vs PM2.5 por categoría |
| `relacion_viento_pm25.png` | Dispersión velocidad del viento vs PM2.5 |
| `matriz_correlacion.png` | Heatmap de correlación entre variables numéricas |
| `distribucion_categoria_calidad_aire.png` | Distribución de categorías de calidad del aire |

---

## 17. Entrenamiento del modelo predictivo

```bash
# Requisito previo: dataset procesado
python scripts/03_limpieza_datos.py --solo-ejemplo

# Entrenar y comparar los 4 modelos
python scripts/05_entrenamiento_modelo.py
```

### Modelos comparados

| Modelo | Accuracy | F1 Macro | Estado |
|---|---:|---:|---|
| Árbol de Decisión | 0.9670 | 0.7105 | Entrenado |
| Random Forest | 0.9835 | 0.7224 | Entrenado |
| **Regresión Logística** | **0.9725** | **0.7233** | **Seleccionado** |
| KNN | 0.8846 | 0.6316 | Entrenado |

**Criterio de selección:** F1-score macro. La Regresión Logística fue seleccionada por obtener el F1-score macro más alto (0.7233), lo que refleja mejor desempeño balanceado entre las categorías de calidad del aire, incluyendo las clases minoritarias.

### Archivos generados por el entrenamiento

| Archivo | Descripción |
|---|---|
| `models/modelo_calidad_aire.pkl` | Modelo guardado con joblib (Pipeline + imputador) |
| `models/metadata_modelo_calidad_aire.json` | Metadatos: nombre, métricas, variables, distribución de clases |
| `reports/img/matriz_confusion_modelo.png` | Matriz de confusión del modelo seleccionado |
| `reports/img/comparacion_modelos_accuracy.png` | Gráfico comparativo de accuracy |
| `reports/img/comparacion_modelos_f1.png` | Gráfico comparativo de F1-score macro |
| `reports/img/importancia_variables.png` | Importancia de variables (Árbol de Decisión / Random Forest) |

---

## 18. Generación de predicciones

```bash
# Requisito previo: modelo entrenado
python scripts/05_entrenamiento_modelo.py

# Generar predicciones y almacenar en CSV + SQL Server
python scripts/06_generar_predicciones.py
```

### Resultados del dataset de ejemplo (910 predicciones)

| Categoría | Total | Porcentaje |
|---|---:|---:|
| Moderada | 670 | 73.6% |
| Buena | 164 | 18.0% |
| Mala | 76 | 8.4% |

**Confianza promedio del modelo:** 0.9365 (el modelo asigna alta certeza a la mayoría de predicciones).

### Columnas del CSV de predicciones (`data/processed/predicciones_generadas.csv`)

| Columna | Descripción |
|---|---|
| `fecha` | Fecha de la medición |
| `estacion` | Nombre de la estación de monitoreo |
| `categoria_real` | Categoría observada en los datos reales |
| `categoria_predicha` | Categoría estimada por el modelo |
| `confianza_prediccion` | Probabilidad máxima asignada por `predict_proba` |
| `modelo_utilizado` | Nombre del modelo que generó la predicción |
| `fecha_generacion` | Timestamp de generación de la predicción |
| `pm25` | Valor de PM2.5 del registro original (µg/m³) |
| `pm10` | Valor de PM10 del registro original (µg/m³) |
| `temperatura` | Temperatura del día (°C) |
| `humedad` | Humedad relativa del día (%) |
| `velocidad_viento` | Velocidad del viento del día (m/s) |

### Consulta de predicciones en SQL Server

```sql
SELECT CategoriaPredicha,
       COUNT(*) AS Total,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS Porcentaje
FROM dbo.Predicciones
GROUP BY CategoriaPredicha
ORDER BY Total DESC;
```

---

## 19. Uso del notebook académico

El notebook `notebooks/01_analisis_predictivo_calidad_aire.ipynb` es el entregable académico principal del proyecto. Integra en un documento reproducible las etapas de análisis exploratorio, entrenamiento, evaluación y reflexión ética.

### Prerrequisitos del notebook

Antes de abrir el notebook, verificar que existan los siguientes archivos generados por los scripts:

```bash
data/processed/dataset_modelo.csv         # script 03
models/modelo_calidad_aire.pkl            # script 05
data/processed/predicciones_generadas.csv # script 06
```

Si no existen, ejecutar primero:

```bash
python scripts/03_limpieza_datos.py --solo-ejemplo
python scripts/05_entrenamiento_modelo.py
python scripts/06_generar_predicciones.py
```

### Abrir el notebook

```bash
# Desde la raíz del proyecto
jupyter notebook

# O directamente
jupyter notebook notebooks/01_analisis_predictivo_calidad_aire.ipynb
```

### Contenido del notebook (22 secciones)

| # | Sección | Tipo |
|---|---|---|
| 1 | Introducción y contexto | Markdown |
| 2 | Objetivos del proyecto | Markdown |
| 3 | Flujo del sistema | Markdown |
| 4 | Importación de librerías | Código |
| 5 | Carga del dataset | Código |
| 6 | Descripción del dataset | Markdown |
| 7 | Limpieza y procesamiento | Código |
| 8 | Análisis exploratorio (AED) — 15 gráficos inline | Código |
| 9 | Interpretación del AED | Markdown |
| 10 | Preparación del modelo | Código |
| 11 | Entrenamiento de 4 modelos | Código |
| 12 | Evaluación comparativa | Código |
| 13 | Selección del mejor modelo | Código |
| 14 | Carga del modelo guardado (.pkl + JSON) | Código |
| 15 | Generación de predicciones | Código |
| 16 | Integración SQL Server | Markdown |
| 17 | Resultados principales | Markdown |
| 18 | Reflexión ética | Markdown |
| 19 | Limitaciones | Markdown |
| 20 | Conclusiones | Markdown |
| 21 | Recomendaciones | Markdown |
| 22 | Anexos y referencias | Markdown |

---

## 20. Resultados principales

### Resumen del pipeline

| Indicador | Valor |
|---|---|
| Estaciones de monitoreo | 7 (REMMAQ, Quito) |
| Período cubierto | 2021 – 2023 |
| Registros de mediciones | 910 |
| Variables por registro | 17 |
| Registros meteorológicos | 130 |
| Modelos entrenados | 4 |
| Modelo seleccionado | Regresión Logística |
| Accuracy del modelo seleccionado | 97.25% |
| F1-score macro del modelo seleccionado | 0.7233 |
| Predicciones generadas | 910 |
| Confianza promedio de predicción | 0.9365 |

### Categorías de calidad del aire (umbrales EPA para PM2.5)

| Categoría | PM2.5 (µg/m³) | Descripción |
|---|---|---|
| Buena | ≤ 12.0 | Nivel de contaminación bajo; riesgo mínimo |
| Moderada | 12.01 – 35.4 | Riesgo moderado para personas muy sensibles |
| Mala | 35.41 – 55.4 | Riesgo para grupos sensibles (niños, adultos mayores) |
| Muy mala | 55.41 – 150.4 | Riesgo alto para la población general |
| Peligrosa | > 150.4 | Emergencia de salud pública |

### Distribución de predicciones por estación

| Estación | Mediciones | Categoría predominante |
|---|---:|---|
| Centro | ~130 | Moderada |
| Norte | ~130 | Moderada |
| Sur | ~130 | Moderada |
| Valle de los Chillos | ~130 | Buena / Moderada |
| Carapungo | ~130 | Moderada |
| Belisario | ~130 | Moderada |
| Tumbaco | ~130 | Buena |

---

## 21. Consideraciones éticas

SIAQ incorpora una perspectiva ética en todas sus fases de desarrollo:

**1. Transparencia metodológica:** Todos los algoritmos, datos de entrenamiento, métricas y limitaciones del sistema son documentados de forma explícita en el notebook académico y en la documentación del repositorio.

**2. Limitaciones del dataset:** El dataset de ejemplo es simulado y no reemplaza los datos oficiales de REMMAQ. Las predicciones generadas sobre este dataset tienen valor demostrativo y no constituyen información ambiental oficial.

**3. Sesgo en clases minoritarias:** El dataset tiene desbalance de clases (73.6% Moderada, 18.0% Buena, 8.4% Mala). El modelo puede subestimar las categorías de riesgo alto (Muy mala, Peligrosa). Se recomienda validar con datos reales balanceados antes de cualquier uso operacional.

**4. Supervisión humana obligatoria:** Las predicciones del sistema son estimaciones estadísticas basadas en datos históricos. No deben usarse como única fuente de decisión en situaciones de emergencia ambiental, políticas públicas de salud o alertas ciudadanas. Toda predicción requiere validación y supervisión por parte de expertos ambientales.

**5. Privacidad de datos:** El proyecto trabaja exclusivamente con datos ambientales agregados por estación. No procesa información personal, geolocalización individual ni datos sensibles de ningún tipo.

**6. Uso responsable:** El sistema está diseñado para fines académicos y de investigación. Cualquier adaptación para uso operacional debe ser validada con datos reales, revisada por profesionales del área ambiental y aprobada por las autoridades competentes.

---

## 22. Limitaciones

1. **Dataset simulado:** El dataset de ejemplo (910 registros) es generado sintéticamente para demostración. Los resultados del modelo no pueden extrapolarse directamente a la realidad ambiental de Quito sin validación con datos oficiales de REMMAQ.
2. **Sin predicción en tiempo real:** SIAQ v1 no consume datos en tiempo real ni tiene capacidad de predicción prospectiva. Opera únicamente sobre datos históricos ya disponibles.
3. **Desbalance de clases:** Las categorías Muy mala y Peligrosa no están representadas en el dataset de ejemplo, lo que limita la capacidad del modelo para reconocerlas en escenarios reales de alta contaminación.
4. **Cobertura geográfica limitada:** El sistema cubre únicamente las 7 estaciones REMMAQ del Distrito Metropolitano de Quito. No es generalizable a otras ciudades sin re-entrenamiento con datos locales.
5. **Variable objetivo única:** El modelo predice exclusivamente la categoría de PM2.5. No modela directamente PM10, CO, NO2, O3 ni SO2 como variables objetivo.
6. **Sin interface de usuario:** SIAQ v1 no dispone de interfaz gráfica, API REST ni dashboard interactivo. La interacción se realiza íntegramente desde línea de comandos y Jupyter Notebook.
7. **Dependencia de SQL Server local:** El sistema requiere SQL Server LocalDB instalado localmente. No está preparado para despliegue en la nube o en contenedores sin adaptación adicional.
8. **Validación cruzada limitada:** Los modelos se evalúan con una partición 80/20 sin validación cruzada k-fold completa, lo que puede introducir varianza en las métricas reportadas con datasets pequeños.

---

## 23. Mejoras futuras

1. **Integración con datos en tiempo real:** Conectar el pipeline a la API pública de REMMAQ o a feeds de datos atmosféricos en tiempo real para generar predicciones prospectivas actualizadas periódicamente.
2. **Dashboard interactivo:** Desarrollar una interfaz web con Streamlit o Dash que permita a usuarios no técnicos consultar predicciones, visualizaciones y alertas de calidad del aire.
3. **Modelos de series temporales:** Incorporar modelos LSTM, Prophet o SARIMA para predicción temporal multi-paso que considere la autocorrelación en las series de contaminantes.
4. **Balanceo de clases:** Aplicar técnicas SMOTE o class weighting para mejorar el desempeño del modelo en categorías de riesgo alto (Muy mala, Peligrosa), críticas para alertas de salud pública.
5. **Validación con datos reales de REMMAQ:** Solicitar acceso formal a los datos históricos oficiales de la red REMMAQ y re-entrenar el modelo para obtener métricas representativas del ambiente real.
6. **Despliegue en la nube:** Migrar la base de datos a Azure SQL Database y el pipeline a Azure Functions o a un contenedor Docker para facilitar acceso colaborativo y escalabilidad.
7. **Modelos multivariable:** Ampliar el sistema para predecir múltiples contaminantes simultáneamente (PM10, NO2, O3) y generar un índice de calidad del aire integrado (ICA).
8. **API REST:** Exponer el modelo como un servicio REST con FastAPI o Flask para permitir integración con aplicaciones móviles, sistemas de alerta temprana o plataformas de gestión ambiental.
9. **Explicabilidad del modelo:** Incorporar SHAP values o LIME para generar explicaciones locales de cada predicción, aumentando la transparencia y la confianza del sistema ante usuarios institucionales.

---

## 24. Publicar en GitHub

Si el repositorio aún no tiene remoto configurado:

```bash
# 1. Agregar el remoto de GitHub (reemplazar TU_USUARIO con tu nombre de usuario)
git remote add origin https://github.com/TU_USUARIO/siaq-calidad-aire-sqlserver.git

# 2. Renombrar la rama principal a 'main' (si aún está en 'master')
git branch -M main

# 3. Subir el repositorio por primera vez
git push -u origin main
```

Si el remoto ya está configurado y solo necesitas subir cambios:

```bash
git add scripts/ notebooks/ docs/ database/ reports/
git commit -m "feat: descripción del cambio"
git push origin main
```

> **Archivos excluidos del repositorio (.gitignore):** `data/raw/`, `data/processed/`, `models/*.pkl`, `models/*.json`, `reports/img/`, `.env`, `venv/`, `__pycache__/`. Estos archivos se regeneran ejecutando el pipeline desde cero.

---

## 25. Estado actual del proyecto

| Fase | Descripción | Estado |
|---|---|---|
| Fase 0 | Preparación del entorno, estructura del repositorio y trazabilidad | Completado |
| Fase 1 | Diseño técnico, esquema de base de datos SQL Server y criterios de aceptación | Completado |
| Fase 2 | Pipeline de datos: recolección, limpieza y transformación | Completado |
| Fase 3 | Integración con SQL Server: carga, índices y stored procedures | Completado |
| Fase 4 | Análisis exploratorio y generación de 10 visualizaciones | Completado |
| Fase 5 | Entrenamiento y evaluación de 4 modelos predictivos | Completado |
| Fase 6 | Generación de 910 predicciones y almacenamiento en SQL Server | Completado |
| Fase 7 | Notebook académico Jupyter (22 secciones reproducibles) | Completado |
| Fase 8 | Documentación final: README, informe técnico, CHANGE_LOG | Completado |
| Fase 9 | Revisión QA, pruebas de reproducibilidad y cierre del proyecto | Pendiente |

---

## 26. Créditos

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito mediante Inteligencia Artificial

**Tipo:** Prototipo funcional académico

**Autor/a:** [Nombre del estudiante — editar este campo]  
**Institución:** [Nombre de la institución educativa — editar este campo]  
**Carrera / Programa:** [Carrera o programa académico — editar este campo]  
**Materia / Asignatura:** [Asignatura correspondiente — editar este campo]  
**Docente tutor/a:** [Nombre del docente — editar este campo]  
**Período académico:** [Período o semestre — editar este campo]

**Asistencia en desarrollo:** Claude Sonnet (Anthropic) — asistencia en codificación, documentación y revisión técnica mediante Claude Code CLI.

**Fuentes de datos:**
- REMMAQ Quito — Red Metropolitana de Monitoreo Atmosférico de Quito
- NASA POWER — Variables meteorológicas históricas
- Dataset de ejemplo sintético incluido en `data/sample/` para demostración reproducible del sistema

**Estándares de referencia:**
- Umbrales de calidad del aire: U.S. Environmental Protection Agency (EPA) — Air Quality Index (AQI) para PM2.5
- Guías de calidad del aire: Organización Mundial de la Salud (OMS) — Global Air Quality Guidelines, 2021

---

*Documento generado el 2026-05-06. Para más información, consultar `docs/plan_maestro.md` y `reports/informe_tecnico_base.md`.*
