# Manual Técnico — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Versión:** 1.0  
**Fecha:** Mayo 2026  
**Audiencia:** Desarrolladores, técnicos, ingenieros de datos

---

## 1. Dependencias del proyecto

Todas las dependencias están listadas en `requirements.txt`:

```
pandas>=1.5.0
numpy>=1.23.0
matplotlib>=3.6.0
seaborn>=0.12.0
scikit-learn>=1.1.0
sqlalchemy>=1.4.0
pyodbc>=4.0.35
python-dotenv>=0.21.0
joblib>=1.2.0
jupyter>=1.0.0
notebook>=6.5.0
openpyxl>=3.0.10
```

Instalación:
```bash
pip install -r requirements.txt
```

---

## 2. Configuración central

### 2.1. Variables de entorno (`.env`)

El archivo `.env` (no versionado) debe crearse a partir de `.env.example`:

```env
# SQL Server
SQL_SERVER=(localdb)\MSSQLLocalDB
SQL_DATABASE=SIAQ_CalidadAire
SQL_USER=
SQL_PASSWORD=
SQL_DRIVER=ODBC Driver 17 for SQL Server
SQL_TRUST_SERVER_CERTIFICATE=yes
SQL_ENCRYPT=no

# Rutas del proyecto
DATA_RAW=data/raw
DATA_PROCESSED=data/processed
DATA_SAMPLE=data/sample
MODELS_DIR=models
REPORTS_DIR=reports/img

# Archivos clave
ARCHIVO_MODELO=modelo_calidad_aire.pkl
```

Para autenticación Windows (LocalDB), dejar `SQL_USER` y `SQL_PASSWORD` vacíos.

### 2.2. Módulo de configuración (`scripts/01_configuracion.py`)

Este módulo es importado por todos los demás scripts. Expone:

```python
from scripts.configuracion import CONFIG, crear_engine

# CONFIG: dict con todas las rutas y parámetros del .env
# crear_engine(): retorna SQLAlchemy Engine listo para usar
```

La cadena de conexión para Windows Authentication con LocalDB:
```python
connection_string = (
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER=(localdb)\\MSSQLLocalDB;"
    f"DATABASE=SIAQ_CalidadAire;"
    f"Trusted_Connection=yes;"
    f"TrustServerCertificate=yes;"
)
```

---

## 3. Estructura de scripts

| Script | Responsabilidad | Entrada | Salida |
|---|---|---|---|
| `01_configuracion.py` | Carga `.env`, crea engine SQLAlchemy | `.env` | `CONFIG` dict, `engine` |
| `02_recoleccion_datos.py` | Lee CSVs de muestra | `data/sample/*.csv` | DataFrames en memoria |
| `03_limpieza_datos.py` | Limpieza, imputación, categorización | CSVs sample | `data/processed/dataset_modelo.csv` |
| `04_integracion_sql_server.py` | Inserta datos en SQL Server | dataset_modelo.csv | Tablas Estaciones, MedicionesCalidadAire, VariablesMeteorologicas |
| `05_entrenamiento_modelo.py` | Entrena y evalúa 4 modelos | dataset_modelo.csv | `.pkl`, `.json`, MetricasModelo SQL |
| `06_generar_predicciones.py` | Genera predicciones batch | `.pkl`, dataset_modelo.csv | predicciones_generadas.csv, tabla Predicciones SQL |
| `07_visualizaciones.py` | Genera 10 gráficos | dataset_modelo.csv | `reports/img/*.png` |

### Patrón de ejecución de stored procedures

Todos los scripts que llaman stored procedures usan el patrón `raw_connection`:

```python
def _llamar_sp(engine, sql, *params):
    with engine.raw_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        result = cursor.fetchone()
        conn.commit()
        return result
```

Este patrón es necesario porque SQLAlchemy `text()` no soporta `EXEC sp_nombre` con
múltiples parámetros OUT de forma nativa en pyodbc.

---

## 4. Variables de entorno

| Variable | Tipo | Descripción | Valor por defecto |
|---|---|---|---|
| `SQL_SERVER` | string | Instancia SQL Server | `(localdb)\MSSQLLocalDB` |
| `SQL_DATABASE` | string | Nombre de la base de datos | `SIAQ_CalidadAire` |
| `SQL_USER` | string | Usuario SQL (vacío = Windows Auth) | `""` |
| `SQL_PASSWORD` | string | Contraseña SQL (vacío = Windows Auth) | `""` |
| `SQL_DRIVER` | string | Driver ODBC | `ODBC Driver 17 for SQL Server` |
| `SQL_TRUST_SERVER_CERTIFICATE` | string | Trust certificate | `yes` |
| `SQL_ENCRYPT` | string | Cifrado de conexión | `no` |
| `DATA_SAMPLE` | path | Directorio de datos de muestra | `data/sample` |
| `DATA_PROCESSED` | path | Directorio de datos procesados | `data/processed` |
| `MODELS_DIR` | path | Directorio de modelos | `models` |
| `REPORTS_DIR` | path | Directorio de gráficos | `reports/img` |
| `ARCHIVO_MODELO` | string | Nombre del archivo `.pkl` | `modelo_calidad_aire.pkl` |

---

## 5. Conexión SQL Server

### 5.1. Cadena de conexión para LocalDB

```python
from sqlalchemy import create_engine
from urllib.parse import quote_plus

# Windows Authentication (recomendado para LocalDB)
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=(localdb)\\MSSQLLocalDB;"
    "DATABASE=SIAQ_CalidadAire;"
    "Trusted_Connection=yes;"
    "TrustServerCertificate=yes;"
)
engine = create_engine(f"mssql+pyodbc:///?odbc_connect={quote_plus(conn_str)}")
```

### 5.2. Cadena de conexión para SQL Server con usuario/contraseña

```python
conn_str = (
    f"DRIVER={{ODBC Driver 17 for SQL Server}};"
    f"SERVER={server};"
    f"DATABASE={database};"
    f"UID={user};"
    f"PWD={password};"
    f"TrustServerCertificate=yes;"
)
```

### 5.3. Verificar disponibilidad de ODBC drivers

```python
import pyodbc
print(pyodbc.drivers())
# Debe incluir: ['ODBC Driver 17 for SQL Server'] o 18
```

---

## 6. Tablas principales de la base de datos

### `dbo.Estaciones`
| Columna | Tipo | Descripción |
|---|---|---|
| `IdEstacion` | INT IDENTITY PK | Clave primaria |
| `NombreEstacion` | NVARCHAR(150) | Nombre de la estación REMMAQ |
| `Ciudad` | NVARCHAR(100) | Ciudad (Quito) |
| `Latitud` | DECIMAL(10,6) | Coordenada geográfica |
| `Longitud` | DECIMAL(10,6) | Coordenada geográfica |
| `Altitud` | DECIMAL(10,2) | m.s.n.m. |
| `FechaRegistro` | DATETIME2 | Timestamp de inserción |

### `dbo.MedicionesCalidadAire`
| Columna | Tipo | Descripción |
|---|---|---|
| `IdMedicion` | BIGINT IDENTITY PK | Clave primaria |
| `Fecha` | DATE | Fecha de la medición |
| `IdEstacion` | INT FK | Referencia a Estaciones |
| `PM25`, `PM10`, `CO`, `NO2`, `O3`, `SO2` | DECIMAL(10,4) | Contaminantes en unidades estándar |
| `CategoriaCalidad` | NVARCHAR(50) | Categoría EPA para PM2.5 |

### `dbo.MetricasModelo`
| Columna | Tipo | Descripción |
|---|---|---|
| `IdMetrica` | INT IDENTITY PK | Clave primaria |
| `NombreModelo` | NVARCHAR(100) | Nombre del algoritmo |
| `Accuracy`, `Precision`, `Recall`, `F1ScoreMacro` | DECIMAL(10,4) | Métricas de evaluación |
| `EsModeloActivo` | BIT | 1 = modelo seleccionado para producción |
| `FechaEntrenamiento` | DATETIME2 | Cuándo se entrenó |

### `dbo.Predicciones`
| Columna | Tipo | Descripción |
|---|---|---|
| `IdPrediccion` | BIGINT IDENTITY PK | Clave primaria |
| `FechaPrediccion` | DATE | Fecha del registro evaluado |
| `IdEstacion` | INT FK | Referencia a Estaciones |
| `CategoriaPredicha` | NVARCHAR(50) | Categoría estimada por el modelo |
| `ValorPM25Predicho` | DECIMAL(10,4) | PM2.5 real del registro (no predicción numérica) |
| `Probabilidad` | DECIMAL(6,4) | max(predict_proba) — confianza |
| `ModeloUtilizado` | NVARCHAR(100) | Nombre del modelo |
| `VersionModelo` | NVARCHAR(50) | Versión del script |
| `IdMetrica` | INT FK | Referencia a MetricasModelo |
| `TipoPrediccion` | NVARCHAR(50) | "batch" para predicciones históricas |
| `Validada` | BIT | 0 = sin validación manual |
| `CategoriaReal` | NVARCHAR(50) | Categoría observada real |
| `FechaGeneracion` | DATETIME2 | Timestamp de generación |

---

## 7. Procedimientos almacenados

La base de datos incluye 10 stored procedures definidos en `database/04_procedimientos.sql`.
Los principales:

| Procedimiento | Función |
|---|---|
| `sp_IniciarEjecucionProceso` | Registra inicio de un script en `EjecucionesProceso` |
| `sp_FinalizarEjecucionProceso` | Actualiza estado y tiempo de ejecución |
| `sp_InsertarEstacion` | Inserta o verifica una estación (dedup por nombre) |
| `sp_InsertarMedicion` | Inserta medición con validación de rango |
| `sp_InsertarPrediccion` | Inserta predicción con dedup automático |
| `sp_RegistrarMetricaModelo` | Registra métricas del modelo entrenado |

---

## 8. Flujo del entrenamiento (`scripts/05_entrenamiento_modelo.py`)

```
1. Carga dataset_modelo.csv
2. Deriva features: mes = fecha.month, anio = fecha.year
3. Define FEATURES = [pm10, co, no2, o3, so2, temperatura, humedad,
                      velocidad_viento, precipitacion, radiacion_solar, mes, anio]
   TARGET = 'categoria_calidad'
   (pm25 excluido por data leakage)
4. Separa X, y — elimina filas con target nulo
5. train_test_split(test_size=0.2, random_state=42, stratify=y)
6. Aplica SimpleImputer(strategy='median') — fit sobre X_train únicamente
7. Entrena 4 modelos:
   - DecisionTreeClassifier(max_depth=15, random_state=42)
   - RandomForestClassifier(n_estimators=100, random_state=42)
   - Pipeline([StandardScaler, LogisticRegression(max_iter=2000, random_state=42)])
   - Pipeline([StandardScaler, KNeighborsClassifier(n_neighbors=5)])
8. Calcula accuracy, precision, recall, F1-macro (average='macro', zero_division=0)
9. Selecciona el modelo con mayor F1-macro
10. Guarda artefacto: {'modelo': Pipeline, 'imputer': SimpleImputer} → .pkl
11. Guarda metadata JSON con variables, métricas, timestamp
12. Inserta métricas en dbo.MetricasModelo
```

---

## 9. Flujo de predicción (`scripts/06_generar_predicciones.py`)

```
1. Carga artefacto .pkl → extrae modelo_pipeline e imputer
2. Lee metadata JSON → extrae variables_utilizadas
3. Carga dataset_modelo.csv
4. Deriva mes, anio desde fecha
5. Selecciona X = df[variables_utilizadas]
6. Filtra filas con target nulo → X_valido, indices_validos
7. Aplica imputer.transform(X_valido) — NO fit (evita leakage)
8. Llama modelo.predict(X_imp) → categorias
9. Llama modelo.predict_proba(X_imp).max(axis=1) → confianzas
10. Construye DataFrame de predicciones (fecha, estacion, categoria_predicha, etc.)
11. Guarda predicciones_generadas.csv
12. Consulta mapa de estaciones {nombre: id} desde dbo.Estaciones
13. Consulta predicciones existentes → set de tuplas (fecha, id_estacion, modelo) para dedup
14. Filtra nuevas predicciones → inserta en dbo.Predicciones
15. Registra auditoría en EjecucionesProceso
```

---

## 10. Archivos generados

| Archivo | Generado por | Descripción |
|---|---|---|
| `data/processed/dataset_modelo.csv` | `03_limpieza_datos.py` | Dataset limpio (910 × 17) |
| `data/processed/predicciones_generadas.csv` | `06_generar_predicciones.py` | 910 predicciones con confianza |
| `models/modelo_calidad_aire.pkl` | `05_entrenamiento_modelo.py` | Artefacto joblib: `{'modelo', 'imputer'}` |
| `models/metadata_modelo_calidad_aire.json` | `05_entrenamiento_modelo.py` | Metadata: variables, métricas, timestamp |
| `reports/img/*.png` | `07_visualizaciones.py` | 10 gráficos del AED |

---

## 11. Buenas prácticas aplicadas

| Práctica | Implementación |
|---|---|
| **No data leakage** | `pm25` excluido de features; imputer fit solo en train |
| **Reproducibilidad** | `random_state=42` en todos los modelos |
| **Deduplicación** | Verificación por clave natural antes de insertar en SQL |
| **Trazabilidad** | `EjecucionesProceso` registra cada ejecución con timestamps |
| **Variables de entorno** | Credenciales en `.env` (nunca hardcodeadas) |
| **Pipeline de sklearn** | StandardScaler encapsulado en Pipeline para prevenir leakage en escala |
| **Imputación segura** | `SimpleImputer` entrenado solo con datos de entrenamiento |
| **Metadatos del modelo** | JSON con variables, versión, métricas y timestamp |
| **Separación de responsabilidades** | Un script por fase del pipeline |
| **Estratificación del split** | `stratify=y` para preservar distribución de clases |

---

## 12. Consideraciones de mantenimiento

### Reentrenamiento del modelo
Para reentrenar el modelo con nuevos datos:
1. Agregar nuevos registros a `data/sample/` (o actualizar `dataset_modelo.csv`).
2. Ejecutar `python scripts/03_limpieza_datos.py --solo-ejemplo` para regenerar el dataset.
3. Ejecutar `python scripts/05_entrenamiento_modelo.py` para entrenar el nuevo modelo.
4. El nuevo `.pkl` reemplaza automáticamente al anterior.
5. Ejecutar `python scripts/06_generar_predicciones.py` para generar predicciones con el nuevo modelo.

### Actualizar umbrales EPA
Los umbrales EPA para PM2.5 están definidos en `scripts/03_limpieza_datos.py` en la
función `_asignar_categoria()`. Para modificarlos:

```python
def _asignar_categoria(pm25):
    if pm25 <= 12.0:     return 'Buena'
    elif pm25 <= 35.4:   return 'Moderada'
    elif pm25 <= 55.4:   return 'Mala'
    elif pm25 <= 150.4:  return 'Muy mala'
    else:                return 'Peligrosa'
```

### Agregar nuevas estaciones
1. Agregar la estación en los CSVs de muestra.
2. Ejecutar el pipeline desde el script 03.
3. El script 04 insertará la nueva estación automáticamente.

### Versionar el modelo
El archivo `models/metadata_modelo_calidad_aire.json` incluye:
- `version_script`: versión del script de entrenamiento
- `fecha_entrenamiento`: timestamp
- `accuracy`, `f1_score_macro`, `precision_macro`, `recall_macro`

Mantenga esta información actualizada en cada reentrenamiento.

### Limitar el crecimiento de la tabla Predicciones
Si genera predicciones periódicamente, la tabla `dbo.Predicciones` crecerá. Considere:
- Crear un proceso de archivado mensual (`dbo.Predicciones_Historico`)
- Agregar un índice en `FechaGeneracion` para consultas recientes
- El mecanismo de deduplicación por `(FechaPrediccion, IdEstacion, ModeloUtilizado)` ya
  previene duplicados pero no elimina registros históricos

---

## 13. Diagnóstico de problemas comunes

| Error | Causa probable | Solución |
|---|---|---|
| `[28000] Login failed` | Credenciales incorrectas | Verificar `.env`, usar Windows Auth |
| `Can't open lib 'ODBC Driver 17'` | Driver no instalado | Instalar ODBC Driver 17 for SQL Server |
| `FileNotFoundError: dataset_modelo.csv` | Script 03 no ejecutado | `python scripts/03_limpieza_datos.py` |
| `FileNotFoundError: modelo_calidad_aire.pkl` | Script 05 no ejecutado | `python scripts/05_entrenamiento_modelo.py` |
| `ModuleNotFoundError: No module named 'pyodbc'` | pip incompleto | `pip install pyodbc` |
| `KeyError: 'mes'` | Feature no derivado | Verificar que el dataset tiene columna `fecha` |
| `OperationalError: Cannot open database` | BD no creada | Ejecutar scripts SQL 01-04 en SSMS |
