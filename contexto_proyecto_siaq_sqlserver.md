# Contexto Maestro del Proyecto  
## SIAQ: Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito con IA y SQL Server

**Proyecto:** Sistema de análisis predictivo y ético de datos socioambientales con inteligencia artificial  
**Tema específico:** Predicción de la calidad del aire en Quito usando datos históricos ambientales y variables meteorológicas  
**Base de datos obligatoria:** SQL Server  
**Lenguaje principal:** Python  
**Entorno de análisis:** Jupyter Notebook o Google Colab  
**Modelo recomendado:** Random Forest Classifier  
**Tipo de proyecto:** Prototipo funcional académico  
**Horas aplicables:** 340 horas  
**Área:** Ciencia de datos, aprendizaje automático, bases de datos, visualización y ética de IA  

---

# 1. Metaprompt maestro del proyecto

Use este metaprompt cada vez que desee pedir ayuda para generar código, documentación, informe, notebook, base de datos, presentación o explicación del proyecto.

```text
Actúa como un experto en ciencia de datos, aprendizaje automático, SQL Server, Python, visualización de datos y redacción técnica académica.

Estoy desarrollando un proyecto llamado:

“SIAQ: Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito mediante Inteligencia Artificial y SQL Server”.

El objetivo del proyecto es desarrollar un prototipo funcional que permita recolectar, limpiar, almacenar, analizar, visualizar y predecir datos históricos de calidad del aire en Quito, usando datos públicos ambientales y variables meteorológicas. El sistema debe integrar una perspectiva ética sobre el uso de inteligencia artificial en problemas socioambientales.

El proyecto debe cumplir con los siguientes entregables:

1. Notebook principal en Jupyter:
   - Carga de datos.
   - Limpieza de datos.
   - Análisis exploratorio.
   - Visualizaciones.
   - Preparación de variables.
   - Entrenamiento de modelo predictivo.
   - Evaluación del modelo.
   - Interpretación de resultados.
   - Reflexión ética.

2. Script Python de integración con base de datos SQL Server:
   - Conexión a SQL Server usando pyodbc o SQLAlchemy.
   - Creación o uso de tablas.
   - Inserción de datos limpios.
   - Consulta de datos almacenados.
   - Registro de predicciones y métricas del modelo.

3. Base de datos SQL Server:
   - Tabla de estaciones.
   - Tabla de mediciones de calidad del aire.
   - Tabla de variables meteorológicas.
   - Tabla de predicciones.
   - Tabla de métricas del modelo.
   - Consultas SQL útiles.
   - Procedimientos almacenados si es necesario.

4. Informe final técnico:
   - Introducción.
   - Planteamiento del problema.
   - Objetivos.
   - Justificación.
   - Marco teórico.
   - Metodología.
   - Desarrollo del sistema.
   - Diseño de base de datos.
   - Análisis de datos.
   - Modelo predictivo.
   - Resultados.
   - Reflexión ética.
   - Conclusiones.
   - Recomendaciones.
   - Bibliografía y anexos.

5. Presentación oral o video explicativo de 5 a 7 minutos.

6. Repositorio GitHub:
   - Código organizado.
   - README.
   - Notebook.
   - Scripts.
   - Dataset limpio.
   - Script SQL.
   - Informe y presentación.

Requisitos técnicos:
- La base de datos debe ser SQL Server, no SQLite.
- El lenguaje principal debe ser Python.
- El análisis debe realizarse con Pandas, NumPy, Matplotlib, Seaborn o Plotly.
- El modelo debe implementarse con Scikit-learn.
- El modelo principal recomendado es Random Forest Classifier.
- El sistema debe predecir una categoría de calidad del aire: Buena, Moderada, Mala, Muy mala o Peligrosa.
- Se debe trabajar con datos reales, preferiblemente de REMMAQ Quito y NASA POWER.
- Se debe incluir una reflexión ética, considerando transparencia, sesgos, limitaciones, supervisión humana y uso responsable de datos públicos.
- La respuesta debe estar redactada en español, con tono académico, claro y ordenado.

Cuando genere código:
- Use buenas prácticas.
- Comente el código.
- Separe responsabilidades por archivos.
- Use nombres claros de variables.
- Incluya validaciones básicas.
- No invente datos.
- Si se usan datos de ejemplo, indique que son simulados.
- Para SQL Server, use sintaxis T-SQL.
- Para conexión a SQL Server desde Python, proponga pyodbc o SQLAlchemy.

Cuando genere documentos:
- Use estructura académica.
- Mantenga coherencia con el tema.
- Redacte de forma clara y técnica.
- Incluya tablas cuando ayuden.
- Incluya explicación de cada gráfico, tabla o resultado.
- Integre reflexión ética.
```

---

# 2. Descripción general del proyecto

El proyecto **SIAQ** consiste en el diseño y desarrollo de un sistema basado en ciencia de datos e inteligencia artificial para analizar y predecir la calidad del aire en Quito. El sistema toma como punto de partida datos históricos de contaminación atmosférica, tales como PM2.5, PM10, CO, NO2, O3 y SO2, y los complementa con variables meteorológicas como temperatura, humedad, velocidad del viento, precipitación y radiación solar.

La finalidad del sistema es construir un prototipo funcional que permita procesar datos ambientales reales, almacenarlos en SQL Server, generar visualizaciones, entrenar un modelo predictivo y producir una categoría estimada de calidad del aire. Además, el proyecto incorpora una dimensión ética, debido a que la inteligencia artificial aplicada a fenómenos socioambientales puede apoyar la toma de decisiones, pero también puede generar interpretaciones incorrectas si no se comprende su alcance y sus limitaciones.

---

# 3. Nombre del sistema

## Nombre principal recomendado

**SIAQ: Sistema Inteligente de Análisis Predictivo de la Calidad del Aire**

## Variantes posibles

- AireQuito IA
- EcoAire Predictivo
- AireData IA
- Quito AirPredict
- EcoPredict Quito

Para fines académicos, se recomienda usar **SIAQ**, porque suena formal, técnico y fácil de defender.

---

# 4. Tema formal del proyecto

**Diseño de un sistema de análisis predictivo y ético de la calidad del aire en Quito mediante inteligencia artificial y SQL Server para la toma de decisiones socioambientales.**

---

# 5. Pregunta guía del proyecto

**¿Cómo puede un sistema basado en inteligencia artificial analizar y predecir la calidad del aire en Quito a partir de datos históricos ambientales y meteorológicos, considerando criterios éticos en el uso de la información?**

---

# 6. Objetivo general

**Desarrollar un prototipo funcional de análisis predictivo de la calidad del aire en Quito mediante inteligencia artificial, integrando datos históricos ambientales y variables meteorológicas en una base de datos SQL Server para visualizar patrones, generar predicciones y apoyar la toma de decisiones socioambientales desde una perspectiva ética.**

---

# 7. Objetivos específicos

1. **Recolectar** datos históricos de calidad del aire y variables meteorológicas desde fuentes públicas confiables.

2. **Procesar y limpiar** los datos obtenidos para corregir valores nulos, duplicados, inconsistencias y formatos incorrectos.

3. **Diseñar e implementar** una base de datos en SQL Server para almacenar estaciones, mediciones ambientales, variables meteorológicas, métricas del modelo y predicciones.

4. **Analizar y visualizar** los patrones de contaminación según fecha, estación, contaminante y condiciones climáticas.

5. **Aplicar** modelos de aprendizaje automático para clasificar o predecir el nivel de calidad del aire.

6. **Evaluar** el desempeño del modelo predictivo mediante métricas como accuracy, precision, recall, F1-score y matriz de confusión.

7. **Interpretar** los resultados obtenidos y relacionarlos con el contexto socioambiental de la ciudad.

8. **Reflexionar** sobre los aspectos éticos del uso de inteligencia artificial en el análisis de datos ambientales.

---

# 8. Alcance del sistema

## 8.1. El sistema sí realizará

- Recolección de datos desde archivos CSV, Excel o APIs.
- Limpieza y transformación de datos.
- Almacenamiento de información en SQL Server.
- Diseño de tablas relacionales.
- Integración entre Python y SQL Server.
- Análisis exploratorio de datos.
- Visualizaciones estadísticas.
- Entrenamiento de modelos predictivos.
- Evaluación del modelo.
- Generación de predicciones.
- Registro de resultados en base de datos.
- Elaboración de informe técnico.
- Organización del código en GitHub.
- Reflexión ética sobre el uso de IA.

## 8.2. El sistema no realizará en la primera versión

- Predicción en tiempo real.
- Aplicación móvil.
- Integración con sensores físicos.
- Alertas automáticas por correo, WhatsApp o SMS.
- Dashboard web empresarial avanzado.
- Sistema de autenticación de usuarios.
- Despliegue en nube obligatorio.

El sistema debe considerarse como un **prototipo funcional académico**, no como una plataforma productiva completa.

---

# 9. Fuentes de datos recomendadas

## 9.1. REMMAQ Quito

Fuente principal recomendada para datos históricos de calidad del aire en Quito.

Datos posibles:

- PM2.5
- PM10
- CO
- NO2
- O3
- SO2
- Fecha
- Estación de monitoreo
- Ubicación de estación

## 9.2. NASA POWER

Fuente complementaria para variables meteorológicas.

Datos posibles:

- Temperatura
- Humedad
- Velocidad del viento
- Precipitación
- Radiación solar

## 9.3. OpenAQ

Fuente internacional alternativa para consultar datos de calidad del aire mediante API.

## 9.4. Kaggle

Fuente complementaria para pruebas rápidas o datasets de respaldo. Se recomienda usar Kaggle solo como apoyo, no como fuente principal si se puede trabajar con datos oficiales.

---

# 10. Variables principales del proyecto

## 10.1. Variables ambientales

| Variable | Descripción |
|---|---|
| fecha | Fecha de la medición |
| estacion | Estación de monitoreo ambiental |
| ciudad | Ciudad analizada |
| pm25 | Material particulado fino |
| pm10 | Material particulado grueso |
| co | Monóxido de carbono |
| no2 | Dióxido de nitrógeno |
| o3 | Ozono |
| so2 | Dióxido de azufre |

## 10.2. Variables meteorológicas

| Variable | Descripción |
|---|---|
| temperatura | Temperatura diaria |
| humedad | Humedad relativa |
| velocidad_viento | Velocidad del viento |
| precipitacion | Lluvia registrada |
| radiacion_solar | Radiación solar |

## 10.3. Variable objetivo

El proyecto puede manejar una de estas dos opciones:

| Opción | Variable objetivo | Tipo de modelo |
|---|---|---|
| Opción 1 | Categoría de calidad del aire: Buena, Moderada, Mala, Muy mala, Peligrosa | Clasificación |
| Opción 2 | Valor futuro de PM2.5 o PM10 | Regresión |

Para un proyecto académico claro, se recomienda trabajar principalmente con la **Opción 1: clasificación de calidad del aire**.

---

# 11. Categorías sugeridas de calidad del aire

Las categorías pueden construirse a partir del contaminante PM2.5 o PM10, según la disponibilidad y calidad de los datos. La clasificación debe ser justificada en el informe.

Ejemplo de categorías:

| Categoría | Interpretación |
|---|---|
| Buena | Bajo nivel de contaminación |
| Moderada | Contaminación aceptable, pero con posible riesgo para personas sensibles |
| Mala | Riesgo para grupos sensibles |
| Muy mala | Riesgo alto para la población |
| Peligrosa | Riesgo grave para la salud |

---

# 12. Flujo general del sistema

```text
Fuentes de datos
        ↓
Recolección de datos
        ↓
Limpieza y procesamiento
        ↓
Almacenamiento en SQL Server
        ↓
Análisis exploratorio
        ↓
Visualización de datos
        ↓
Entrenamiento del modelo IA
        ↓
Evaluación del modelo
        ↓
Predicción de calidad del aire
        ↓
Registro de resultados
        ↓
Interpretación técnica y ética
```

---

# 13. Arquitectura funcional del sistema

```text
┌──────────────────────────────┐
│ 1. Fuentes de datos           │
│ REMMAQ / NASA POWER / CSV/API │
└──────────────┬───────────────┘
               ↓
┌──────────────────────────────┐
│ 2. Módulo de recolección      │
│ Python + Pandas + Requests    │
└──────────────┬───────────────┘
               ↓
┌──────────────────────────────┐
│ 3. Módulo de limpieza         │
│ Tratamiento de nulos, fechas, │
│ duplicados y normalización    │
└──────────────┬───────────────┘
               ↓
┌──────────────────────────────┐
│ 4. Base de datos SQL Server   │
│ Tablas, consultas y métricas  │
└──────────────┬───────────────┘
               ↓
┌──────────────────────────────┐
│ 5. Análisis exploratorio      │
│ Estadísticas y visualizaciones│
└──────────────┬───────────────┘
               ↓
┌──────────────────────────────┐
│ 6. Modelo predictivo IA       │
│ Random Forest / Árbol / KNN   │
└──────────────┬───────────────┘
               ↓
┌──────────────────────────────┐
│ 7. Resultados                 │
│ Predicciones, métricas,       │
│ gráficos e interpretación     │
└──────────────────────────────┘
```

---

# 14. Herramientas tecnológicas recomendadas

| Área | Herramienta recomendada |
|---|---|
| Lenguaje de programación | Python |
| Notebook | Jupyter Notebook o Google Colab |
| Limpieza de datos | Pandas, NumPy |
| Visualización | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn |
| Base de datos | SQL Server |
| Conexión Python-SQL Server | pyodbc o SQLAlchemy |
| Control de versiones | GitHub |
| Informe | Word o PDF |
| Presentación | PowerPoint, Canva o video grabado |
| Editor de código | Visual Studio Code |

---

# 15. Estructura recomendada del repositorio GitHub

```text
siaq-calidad-aire-sqlserver/
│
├── data/
│   ├── raw/
│   │   ├── calidad_aire_original.csv
│   │   └── clima_original.csv
│   │
│   ├── processed/
│   │   ├── calidad_aire_limpio.csv
│   │   └── dataset_modelo.csv
│
├── database/
│   ├── 01_crear_base_datos.sql
│   ├── 02_crear_tablas.sql
│   ├── 03_consultas_validacion.sql
│   ├── 04_procedimientos.sql
│   └── diagrama_base_datos.png
│
├── notebooks/
│   └── 01_analisis_predictivo_calidad_aire.ipynb
│
├── scripts/
│   ├── 01_recoleccion_datos.py
│   ├── 02_limpieza_datos.py
│   ├── 03_integracion_sqlserver.py
│   ├── 04_entrenamiento_modelo.py
│   ├── 05_generar_predicciones.py
│   └── 06_visualizaciones.py
│
├── models/
│   └── modelo_calidad_aire.pkl
│
├── reports/
│   ├── img/
│   │   ├── grafico_pm25_fecha.png
│   │   ├── grafico_pm10_fecha.png
│   │   ├── grafico_contaminacion_estacion.png
│   │   └── matriz_confusion.png
│   │
│   ├── informe_final.docx
│   └── informe_final.pdf
│
├── presentation/
│   └── presentacion_calidad_aire.pptx
│
├── README.md
├── requirements.txt
├── .env.example
└── .gitignore
```

---

# 16. Diseño de base de datos en SQL Server

## 16.1. Base de datos

Nombre sugerido:

```sql
SIAQ_CalidadAire
```

## 16.2. Modelo lógico

Tablas principales:

1. `Estaciones`
2. `MedicionesCalidadAire`
3. `VariablesMeteorologicas`
4. `Predicciones`
5. `MetricasModelo`

---

# 17. Script base para SQL Server

```sql
CREATE DATABASE SIAQ_CalidadAire;
GO

USE SIAQ_CalidadAire;
GO

CREATE TABLE Estaciones (
    IdEstacion INT IDENTITY(1,1) PRIMARY KEY,
    NombreEstacion NVARCHAR(150) NOT NULL,
    Ciudad NVARCHAR(100) NOT NULL,
    Latitud DECIMAL(10,6) NULL,
    Longitud DECIMAL(10,6) NULL,
    FechaRegistro DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO

CREATE TABLE MedicionesCalidadAire (
    IdMedicion BIGINT IDENTITY(1,1) PRIMARY KEY,
    Fecha DATE NOT NULL,
    IdEstacion INT NOT NULL,
    PM25 DECIMAL(10,4) NULL,
    PM10 DECIMAL(10,4) NULL,
    CO DECIMAL(10,4) NULL,
    NO2 DECIMAL(10,4) NULL,
    O3 DECIMAL(10,4) NULL,
    SO2 DECIMAL(10,4) NULL,
    CategoriaCalidad NVARCHAR(50) NULL,
    FechaCarga DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT FK_Mediciones_Estaciones
        FOREIGN KEY (IdEstacion) REFERENCES Estaciones(IdEstacion)
);
GO

CREATE TABLE VariablesMeteorologicas (
    IdClima BIGINT IDENTITY(1,1) PRIMARY KEY,
    Fecha DATE NOT NULL,
    Ciudad NVARCHAR(100) NOT NULL,
    Temperatura DECIMAL(10,4) NULL,
    Humedad DECIMAL(10,4) NULL,
    VelocidadViento DECIMAL(10,4) NULL,
    Precipitacion DECIMAL(10,4) NULL,
    RadiacionSolar DECIMAL(10,4) NULL,
    FechaCarga DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO

CREATE TABLE MetricasModelo (
    IdMetrica INT IDENTITY(1,1) PRIMARY KEY,
    Modelo NVARCHAR(100) NOT NULL,
    Accuracy DECIMAL(10,4) NULL,
    PrecisionScore DECIMAL(10,4) NULL,
    Recall DECIMAL(10,4) NULL,
    F1Score DECIMAL(10,4) NULL,
    Observacion NVARCHAR(MAX) NULL,
    FechaEntrenamiento DATETIME2 NOT NULL DEFAULT SYSDATETIME()
);
GO

CREATE TABLE Predicciones (
    IdPrediccion BIGINT IDENTITY(1,1) PRIMARY KEY,
    FechaPrediccion DATE NOT NULL,
    IdEstacion INT NOT NULL,
    CategoriaPredicha NVARCHAR(50) NOT NULL,
    ValorPM25Predicho DECIMAL(10,4) NULL,
    ModeloUtilizado NVARCHAR(100) NOT NULL,
    IdMetrica INT NULL,
    FechaGeneracion DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT FK_Predicciones_Estaciones
        FOREIGN KEY (IdEstacion) REFERENCES Estaciones(IdEstacion),
    CONSTRAINT FK_Predicciones_MetricasModelo
        FOREIGN KEY (IdMetrica) REFERENCES MetricasModelo(IdMetrica)
);
GO
```

---

# 18. Índices recomendados en SQL Server

```sql
USE SIAQ_CalidadAire;
GO

CREATE INDEX IX_Mediciones_Fecha
ON MedicionesCalidadAire(Fecha);
GO

CREATE INDEX IX_Mediciones_Estacion_Fecha
ON MedicionesCalidadAire(IdEstacion, Fecha);
GO

CREATE INDEX IX_Clima_Fecha_Ciudad
ON VariablesMeteorologicas(Fecha, Ciudad);
GO

CREATE INDEX IX_Predicciones_Fecha
ON Predicciones(FechaPrediccion);
GO
```

---

# 19. Consultas SQL útiles

## 19.1. Promedio de PM2.5 por estación

```sql
SELECT 
    e.NombreEstacion,
    AVG(m.PM25) AS PromedioPM25
FROM MedicionesCalidadAire m
INNER JOIN Estaciones e
    ON m.IdEstacion = e.IdEstacion
GROUP BY e.NombreEstacion
ORDER BY PromedioPM25 DESC;
```

## 19.2. Evolución mensual de PM2.5

```sql
SELECT 
    YEAR(Fecha) AS Anio,
    MONTH(Fecha) AS Mes,
    AVG(PM25) AS PromedioPM25
FROM MedicionesCalidadAire
GROUP BY YEAR(Fecha), MONTH(Fecha)
ORDER BY Anio, Mes;
```

## 19.3. Conteo de categorías de calidad del aire

```sql
SELECT 
    CategoriaCalidad,
    COUNT(*) AS TotalRegistros
FROM MedicionesCalidadAire
GROUP BY CategoriaCalidad
ORDER BY TotalRegistros DESC;
```

## 19.4. Últimas predicciones generadas

```sql
SELECT TOP 20
    p.FechaPrediccion,
    e.NombreEstacion,
    p.CategoriaPredicha,
    p.ValorPM25Predicho,
    p.ModeloUtilizado,
    p.FechaGeneracion
FROM Predicciones p
INNER JOIN Estaciones e
    ON p.IdEstacion = e.IdEstacion
ORDER BY p.FechaGeneracion DESC;
```

---

# 20. Procedimiento almacenado sugerido

```sql
CREATE OR ALTER PROCEDURE sp_RegistrarPrediccionCalidadAire
    @FechaPrediccion DATE,
    @IdEstacion INT,
    @CategoriaPredicha NVARCHAR(50),
    @ValorPM25Predicho DECIMAL(10,4),
    @ModeloUtilizado NVARCHAR(100),
    @IdMetrica INT = NULL
AS
BEGIN
    SET NOCOUNT ON;

    INSERT INTO Predicciones (
        FechaPrediccion,
        IdEstacion,
        CategoriaPredicha,
        ValorPM25Predicho,
        ModeloUtilizado,
        IdMetrica
    )
    VALUES (
        @FechaPrediccion,
        @IdEstacion,
        @CategoriaPredicha,
        @ValorPM25Predicho,
        @ModeloUtilizado,
        @IdMetrica
    );

    SELECT SCOPE_IDENTITY() AS IdPrediccionGenerada;
END;
GO
```

---

# 21. Conexión Python con SQL Server

## 21.1. Librerías recomendadas

```text
pandas
numpy
matplotlib
seaborn
plotly
scikit-learn
pyodbc
sqlalchemy
python-dotenv
joblib
jupyter
```

## 21.2. Ejemplo de `.env.example`

```env
SQLSERVER_HOST=localhost
SQLSERVER_DATABASE=SIAQ_CalidadAire
SQLSERVER_USER=usuario
SQLSERVER_PASSWORD=clave
SQLSERVER_DRIVER=ODBC Driver 17 for SQL Server
SQLSERVER_TRUST_CERTIFICATE=yes
```

## 21.3. Ejemplo de conexión con SQLAlchemy

```python
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from urllib.parse import quote_plus

load_dotenv()

host = os.getenv("SQLSERVER_HOST")
database = os.getenv("SQLSERVER_DATABASE")
user = os.getenv("SQLSERVER_USER")
password = os.getenv("SQLSERVER_PASSWORD")
driver = os.getenv("SQLSERVER_DRIVER", "ODBC Driver 17 for SQL Server")

connection_string = (
    f"DRIVER={{{driver}}};"
    f"SERVER={host};"
    f"DATABASE={database};"
    f"UID={user};"
    f"PWD={password};"
    f"TrustServerCertificate=yes;"
)

params = quote_plus(connection_string)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")

print("Conexión creada correctamente.")
```

---

# 22. Scripts Python del sistema

## 22.1. `01_recoleccion_datos.py`

Función:

- Leer datos desde CSV, Excel o API.
- Guardar copia original en `data/raw`.

Resultado esperado:

```text
calidad_aire_original.csv
clima_original.csv
```

## 22.2. `02_limpieza_datos.py`

Función:

- Limpiar nombres de columnas.
- Convertir fechas.
- Eliminar duplicados.
- Tratar valores nulos.
- Normalizar datos.
- Crear variable objetivo.
- Generar archivo limpio.

Resultado esperado:

```text
calidad_aire_limpio.csv
dataset_modelo.csv
```

## 22.3. `03_integracion_sqlserver.py`

Función:

- Conectarse a SQL Server.
- Insertar estaciones.
- Insertar mediciones.
- Insertar variables meteorológicas.
- Validar registros insertados.

Resultado esperado:

```text
Datos integrados correctamente en SQL Server.
```

## 22.4. `04_entrenamiento_modelo.py`

Función:

- Leer dataset desde SQL Server o CSV.
- Separar datos de entrenamiento y prueba.
- Entrenar modelo.
- Evaluar modelo.
- Guardar métricas en SQL Server.
- Guardar modelo en `.pkl`.

Resultado esperado:

```text
modelo_calidad_aire.pkl
```

## 22.5. `05_generar_predicciones.py`

Función:

- Cargar modelo entrenado.
- Recibir datos nuevos.
- Generar predicción.
- Guardar predicción en SQL Server.

Resultado esperado:

```text
Predicción generada y almacenada correctamente.
```

## 22.6. `06_visualizaciones.py`

Función:

- Consultar datos desde SQL Server.
- Generar gráficos principales.
- Exportar imágenes para el informe.

Resultado esperado:

```text
grafico_pm25_fecha.png
grafico_contaminacion_estacion.png
matriz_confusion.png
```

---

# 23. Estructura del Notebook principal

Archivo:

```text
notebooks/01_analisis_predictivo_calidad_aire.ipynb
```

## Secciones recomendadas

### 1. Introducción

Explicar el problema de la contaminación del aire, la importancia del monitoreo ambiental y el objetivo del proyecto.

### 2. Importación de librerías

```python
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
```

### 3. Carga de datos

```python
datos_aire = pd.read_csv("../data/raw/calidad_aire_original.csv")
datos_clima = pd.read_csv("../data/raw/clima_original.csv")
```

### 4. Exploración inicial

```python
datos_aire.head()
datos_aire.info()
datos_aire.describe()
datos_aire.isnull().sum()
```

### 5. Limpieza de datos

Acciones:

- Conversión de fechas.
- Eliminación de duplicados.
- Tratamiento de valores nulos.
- Corrección de nombres de columnas.
- Conversión de datos numéricos.
- Unión entre datos ambientales y meteorológicos.

### 6. Análisis exploratorio

Gráficos sugeridos:

- Evolución de PM2.5 por fecha.
- Evolución de PM10 por fecha.
- Promedio de contaminación por estación.
- Relación entre temperatura y PM2.5.
- Relación entre viento y contaminación.
- Comparación mensual de contaminantes.
- Matriz de correlación.

### 7. Creación de variable objetivo

Ejemplo:

```text
Buena: PM2.5 bajo
Moderada: PM2.5 medio
Mala: PM2.5 alto
Muy mala: PM2.5 muy alto
Peligrosa: PM2.5 extremo
```

### 8. Preparación del dataset

```python
X = dataset[["pm10", "co", "no2", "o3", "temperatura", "humedad", "velocidad_viento"]]
y = dataset["categoria_calidad"]
```

### 9. Entrenamiento del modelo

```python
modelo = RandomForestClassifier(random_state=42)
modelo.fit(X_train, y_train)
```

### 10. Evaluación del modelo

Usar:

- Accuracy.
- Precision.
- Recall.
- F1-score.
- Matriz de confusión.

### 11. Predicciones

Ejemplo conceptual:

```text
Para una temperatura de 20°C, humedad de 65%, PM10 de 40 y NO2 de 15, el sistema predice una calidad del aire MODERADA.
```

### 12. Interpretación de resultados

Explicar qué variables influyen más en la calidad del aire.

### 13. Reflexión ética

Incluir:

- Uso de datos públicos.
- No uso de datos personales.
- Riesgo de decisiones automatizadas sin supervisión humana.
- Importancia de transparencia del modelo.
- Limitaciones del sistema.
- Responsabilidad institucional en el uso de predicciones ambientales.

### 14. Conclusiones

Cerrar con los hallazgos principales.

---

# 24. Modelo predictivo recomendado

## Modelo principal

**Random Forest Classifier**

## Justificación

Se recomienda este modelo porque:

- Es fácil de explicar.
- Funciona bien con datos tabulares.
- Permite trabajar con varias variables.
- No exige una relación lineal entre las variables.
- Puede entregar importancia de variables.
- Es defendible en un proyecto académico.
- Suele tener buen desempeño en clasificación.

## Modelos alternativos para comparación

| Modelo | Uso |
|---|---|
| Árbol de decisión | Modelo simple y fácil de explicar |
| Random Forest | Modelo principal recomendado |
| Regresión logística | Modelo base para comparación |
| KNN | Modelo alternativo sencillo |

## Tabla de comparación esperada

| Modelo | Accuracy | F1-score | Observación |
|---|---:|---:|---|
| Árbol de decisión | Valor calculado | Valor calculado | Fácil de interpretar |
| Regresión logística | Valor calculado | Valor calculado | Modelo base |
| Random Forest | Valor calculado | Valor calculado | Mejor desempeño esperado |
| KNN | Valor calculado | Valor calculado | Resultado de comparación |

---

# 25. Visualizaciones mínimas recomendadas

El proyecto debe incluir como mínimo:

1. Evolución temporal de PM2.5.
2. Evolución temporal de PM10.
3. Promedio de contaminación por estación.
4. Promedio mensual de contaminación.
5. Relación entre temperatura y PM2.5.
6. Relación entre velocidad del viento y contaminación.
7. Matriz de correlación entre variables.
8. Matriz de confusión del modelo predictivo.
9. Importancia de variables del modelo.
10. Conteo de categorías de calidad del aire.

---

# 26. Planificación general de 340 horas

| Fase | Actividad | Horas |
|---|---|---:|
| Fase 1 | Planificación e investigación inicial | 30 |
| Fase 2 | Recolección de datos | 35 |
| Fase 3 | Limpieza y procesamiento de datos | 45 |
| Fase 4 | Diseño e implementación de base de datos SQL Server | 40 |
| Fase 5 | Análisis exploratorio y visualización | 45 |
| Fase 6 | Desarrollo del modelo predictivo | 55 |
| Fase 7 | Evaluación e interpretación de resultados | 35 |
| Fase 8 | Reflexión ética y validación del sistema | 20 |
| Fase 9 | Informe técnico, presentación y GitHub | 35 |
| **Total** |  | **340** |

---

# 27. Cronograma sugerido por semanas

## Semana 1: Definición del proyecto

| Actividad | Resultado |
|---|---|
| Definir tema | Tema aprobado |
| Definir problema | Planteamiento inicial |
| Formular objetivos | Objetivo general y específicos |
| Revisar fuentes de datos | Lista de fuentes posibles |

## Semana 2: Recolección de datos

| Actividad | Resultado |
|---|---|
| Descargar datos históricos de calidad del aire | Archivo CSV/Excel |
| Descargar datos meteorológicos | Archivo CSV/JSON |
| Revisar estructura de datos | Diccionario de datos inicial |
| Guardar datos originales | Carpeta `data/raw` |

## Semana 3: Limpieza inicial

| Actividad | Resultado |
|---|---|
| Revisar valores nulos | Reporte de nulos |
| Estandarizar fechas | Fechas corregidas |
| Estandarizar columnas | Dataset ordenado |
| Eliminar duplicados | Datos depurados |

## Semana 4: Procesamiento y dataset final

| Actividad | Resultado |
|---|---|
| Unir datos de aire y clima | Dataset integrado |
| Crear variable objetivo | Categoría de calidad del aire |
| Exportar dataset limpio | `dataset_modelo.csv` |
| Documentar transformaciones | Descripción metodológica |

## Semana 5: Diseño de base de datos SQL Server

| Actividad | Resultado |
|---|---|
| Diseñar tablas | Modelo lógico |
| Crear base de datos | Base SQL Server |
| Crear relaciones | Llaves primarias y foráneas |
| Crear índices | Optimización básica |

## Semana 6: Integración Python con SQL Server

| Actividad | Resultado |
|---|---|
| Crear conexión con SQL Server | Conexión funcional |
| Insertar datos limpios | Datos almacenados |
| Crear consultas de validación | Consultas SQL |
| Probar lectura desde Python | Dataset consultado |

## Semana 7: Análisis exploratorio

| Actividad | Resultado |
|---|---|
| Calcular estadísticas descriptivas | Tablas resumen |
| Analizar contaminantes | Gráficos iniciales |
| Analizar comportamiento mensual | Visualizaciones |
| Analizar estaciones | Comparaciones |

## Semana 8: Visualizaciones avanzadas

| Actividad | Resultado |
|---|---|
| Crear gráficos finales | Imágenes para informe |
| Crear matriz de correlación | Relación entre variables |
| Interpretar patrones | Texto de análisis |
| Guardar visualizaciones | Carpeta `reports/img` |

## Semana 9: Modelo predictivo inicial

| Actividad | Resultado |
|---|---|
| Preparar variables X e y | Dataset de entrenamiento |
| Dividir entrenamiento y prueba | Train/Test |
| Entrenar modelo base | Primer modelo |
| Evaluar resultados iniciales | Métricas preliminares |

## Semana 10: Comparación de modelos

| Actividad | Resultado |
|---|---|
| Entrenar árbol de decisión | Métricas |
| Entrenar Random Forest | Métricas |
| Entrenar regresión logística | Métricas |
| Comparar modelos | Tabla comparativa |

## Semana 11: Predicciones y almacenamiento

| Actividad | Resultado |
|---|---|
| Seleccionar mejor modelo | Modelo final |
| Generar predicciones | Resultados |
| Guardar modelo `.pkl` | Archivo del modelo |
| Insertar predicciones en SQL Server | Tabla `Predicciones` |

## Semana 12: Evaluación, ética e interpretación

| Actividad | Resultado |
|---|---|
| Analizar métricas finales | Evaluación técnica |
| Interpretar variables importantes | Explicación del modelo |
| Redactar reflexión ética | Sección ética |
| Identificar limitaciones | Limitaciones del sistema |

## Semana 13: Informe, presentación y GitHub

| Actividad | Resultado |
|---|---|
| Redactar informe técnico | Word/PDF |
| Preparar presentación | Diapositivas |
| Organizar repositorio | GitHub completo |
| Grabar video explicativo | Video 5–7 minutos |

---

# 28. Backlog del proyecto

## Épica 1: Planificación del proyecto

| Historia | Descripción | Prioridad |
|---|---|---|
| HU-01 | Como estudiante, necesito definir el problema para orientar el sistema | Alta |
| HU-02 | Como estudiante, necesito formular objetivos para delimitar el alcance | Alta |
| HU-03 | Como estudiante, necesito identificar fuentes de datos confiables | Alta |

## Épica 2: Recolección y limpieza de datos

| Historia | Descripción | Prioridad |
|---|---|---|
| HU-04 | Como sistema, necesito cargar datos históricos de calidad del aire | Alta |
| HU-05 | Como sistema, necesito cargar datos meteorológicos complementarios | Alta |
| HU-06 | Como sistema, necesito limpiar valores nulos e inconsistentes | Alta |
| HU-07 | Como sistema, necesito generar un dataset final para análisis | Alta |

## Épica 3: Base de datos SQL Server

| Historia | Descripción | Prioridad |
|---|---|---|
| HU-08 | Como sistema, necesito crear tablas en SQL Server para almacenar mediciones | Alta |
| HU-09 | Como sistema, necesito insertar datos limpios en SQL Server | Alta |
| HU-10 | Como usuario, necesito consultar registros almacenados desde SQL Server | Media |
| HU-11 | Como sistema, necesito guardar métricas y predicciones en SQL Server | Alta |

## Épica 4: Análisis y visualización

| Historia | Descripción | Prioridad |
|---|---|---|
| HU-12 | Como usuario, necesito visualizar la evolución de contaminantes | Alta |
| HU-13 | Como usuario, necesito comparar estaciones de monitoreo | Alta |
| HU-14 | Como usuario, necesito identificar patrones temporales | Alta |

## Épica 5: Modelo predictivo

| Historia | Descripción | Prioridad |
|---|---|---|
| HU-15 | Como sistema, necesito entrenar un modelo de clasificación | Alta |
| HU-16 | Como sistema, necesito evaluar el desempeño del modelo | Alta |
| HU-17 | Como sistema, necesito generar predicciones nuevas | Alta |
| HU-18 | Como sistema, necesito guardar predicciones en SQL Server | Alta |

## Épica 6: Informe y presentación

| Historia | Descripción | Prioridad |
|---|---|---|
| HU-19 | Como estudiante, necesito redactar la metodología del proyecto | Alta |
| HU-20 | Como estudiante, necesito presentar resultados con gráficos | Alta |
| HU-21 | Como estudiante, necesito explicar la reflexión ética | Alta |
| HU-22 | Como estudiante, necesito organizar el repositorio GitHub | Alta |

---

# 29. Estructura del informe final técnico

## Portada

Debe incluir:

- Universidad.
- Carrera.
- Asignatura.
- Tema.
- Autor.
- Docente.
- Fecha.

## Resumen

Breve descripción del problema, metodología, modelo usado y principales resultados.

## 1. Introducción

Explicar la importancia de la calidad del aire y cómo la IA puede ayudar a analizar fenómenos socioambientales.

## 2. Planteamiento del problema

Describir el problema de contaminación ambiental, necesidad de análisis predictivo y utilidad del sistema.

## 3. Objetivos

- Objetivo general.
- Objetivos específicos.

## 4. Justificación

Explicar la importancia social, ambiental, tecnológica y ética del proyecto.

## 5. Marco teórico

Temas recomendados:

- Calidad del aire.
- Contaminación atmosférica.
- Material particulado PM2.5 y PM10.
- Ciencia de datos.
- Aprendizaje automático.
- Modelos predictivos.
- Bases de datos SQL Server.
- Inteligencia artificial ética.
- Visualización de datos.

## 6. Metodología

Explicar:

- Tipo de proyecto.
- Fuentes de datos.
- Proceso de limpieza.
- Diseño de base de datos.
- Técnicas de análisis.
- Modelo de machine learning.
- Métricas de evaluación.

## 7. Desarrollo del sistema

Incluir:

- Arquitectura.
- Estructura de carpetas.
- Scripts desarrollados.
- Diseño de base de datos.
- Flujo del sistema.
- Integración Python-SQL Server.

## 8. Análisis de datos

Incluir:

- Estadísticas descriptivas.
- Tablas resumen.
- Gráficos.
- Interpretación de patrones.

## 9. Modelo predictivo

Incluir:

- Variables usadas.
- Modelo aplicado.
- División de datos.
- Entrenamiento.
- Evaluación.
- Resultados.

## 10. Resultados

Incluir:

- Métricas del modelo.
- Predicciones generadas.
- Visualizaciones principales.
- Interpretación técnica.

## 11. Reflexión ética

Analizar:

- Uso responsable de datos.
- Transparencia del modelo.
- Sesgos o limitaciones.
- Riesgos de mala interpretación.
- Supervisión humana.
- Beneficio social y ambiental.

## 12. Conclusiones

Responder a los objetivos planteados.

## 13. Recomendaciones

Sugerir mejoras futuras.

## 14. Bibliografía

Fuentes usadas.

## 15. Anexos

- Código.
- Capturas.
- Tablas.
- Enlace a GitHub.
- Evidencias del sistema.

---

# 30. Estructura de la presentación o video

Para el video de 5 a 7 minutos:

| Tiempo | Contenido |
|---|---|
| 0:00 - 0:40 | Presentación del tema |
| 0:40 - 1:20 | Problema y objetivo |
| 1:20 - 2:00 | Fuentes de datos |
| 2:00 - 3:00 | Limpieza y SQL Server |
| 3:00 - 4:20 | Análisis y visualizaciones |
| 4:20 - 5:30 | Modelo predictivo y resultados |
| 5:30 - 6:30 | Reflexión ética |
| 6:30 - 7:00 | Conclusiones |

---

# 31. Producto mínimo viable

Para que el proyecto cumpla correctamente, el producto mínimo debe tener:

1. Dataset real descargado.
2. Dataset limpio.
3. Base de datos SQL Server con mínimo 5 tablas.
4. Notebook con análisis completo.
5. Modelo Random Forest entrenado.
6. Métricas del modelo.
7. Gráficos de resultados.
8. Script Python de integración con SQL Server.
9. Registro de predicciones en SQL Server.
10. Informe técnico.
11. Presentación o video.
12. Repositorio GitHub organizado.

---

# 32. Reflexión ética del proyecto

La reflexión ética debe considerar que el sistema trabaja con datos públicos ambientales y no con datos personales. Esto reduce riesgos de privacidad, pero no elimina la responsabilidad sobre el uso de la información. Un modelo predictivo ambiental puede influir en decisiones institucionales, planificación urbana o acciones preventivas; por ello, sus resultados no deben asumirse como verdades absolutas, sino como estimaciones basadas en datos históricos.

También se debe explicar que el sistema puede tener limitaciones si los datos son incompletos, si hay estaciones con fallas de medición o si las condiciones ambientales cambian de forma inesperada. Por esta razón, se recomienda que las predicciones sean interpretadas por personas con criterio técnico y no se usen como única base para decisiones críticas.

La ética del proyecto se fundamenta en:

- Transparencia del proceso.
- Uso de datos públicos.
- Protección de la privacidad.
- Explicación de limitaciones.
- Supervisión humana.
- No manipulación de resultados.
- Interpretación responsable.
- Beneficio social y ambiental.

---

# 33. Ruta final de ejecución

```text
1. Definir tema, problema y objetivos.
2. Descargar datos de calidad del aire.
3. Descargar datos meteorológicos.
4. Guardar datos originales.
5. Limpiar datos.
6. Crear dataset integrado.
7. Crear base de datos SQL Server.
8. Crear tablas, relaciones e índices.
9. Insertar datos limpios desde Python.
10. Realizar análisis exploratorio.
11. Crear visualizaciones.
12. Crear variable objetivo.
13. Entrenar modelos predictivos.
14. Comparar modelos.
15. Seleccionar mejor modelo.
16. Guardar métricas en SQL Server.
17. Generar predicciones.
18. Guardar predicciones en SQL Server.
19. Interpretar resultados.
20. Redactar reflexión ética.
21. Elaborar informe técnico.
22. Crear presentación o video.
23. Organizar repositorio GitHub.
24. Entregar proyecto final.
```

---

# 34. Recomendación final

El proyecto debe desarrollarse primero en Jupyter Notebook para demostrar el proceso completo de ciencia de datos. Luego, debe separarse en scripts Python para evidenciar una estructura técnica organizada. La base de datos debe implementarse en SQL Server para cumplir con el requisito tecnológico y fortalecer el componente de gestión de datos. Finalmente, el informe y la presentación deben mostrar no solo el funcionamiento técnico del sistema, sino también la utilidad socioambiental y la reflexión ética sobre el uso de inteligencia artificial.

