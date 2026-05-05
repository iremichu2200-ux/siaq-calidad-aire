# Base de Datos SIAQ_CalidadAire — Documentación Técnica

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Motor:** SQL Server 2017 o superior  
**Nombre de la base de datos:** `SIAQ_CalidadAire`  
**Collation:** `Modern_Spanish_CI_AS`  
**Última actualización:** 2026-05-05  
**Fase del proyecto:** FASE 1 — Diseño técnico y base de datos

---

## Orden de ejecución de scripts

Ejecutar en SQL Server Management Studio (SSMS) **en el siguiente orden**:

| Orden | Archivo | Propósito |
|---|---|---|
| 1 | `01_crear_base_datos.sql` | Crea la base de datos `SIAQ_CalidadAire` |
| 2 | `02_crear_tablas.sql` | Crea las 6 tablas con PK, FK y CHECK constraints |
| 3 | `03_indices.sql` | Crea 16 índices de rendimiento |
| 4 | `04_procedimientos.sql` | Crea 10 stored procedures |
| 5 | `05_consultas_validacion.sql` | Consultas de validación y análisis |

---

## Modelo de relaciones

```
┌─────────────────────┐
│     Estaciones      │
│  PK: IdEstacion     │
│  NombreEstacion     │
│  Ciudad             │
│  Latitud/Longitud   │
└──────────┬──────────┘
           │ 1
           │
     ──────┴──────
    │             │
    │ *           │ *
    ▼             ▼
┌────────────────────────┐    ┌──────────────────────┐
│ MedicionesCalidadAire  │    │     Predicciones      │
│ PK: IdMedicion         │    │ PK: IdPrediccion      │
│ FK: IdEstacion ────────┤    │ FK: IdEstacion ───────┤
│ Fecha                  │    │ FK: IdMetrica ────────┤
│ PM25, PM10, CO...      │    │ FechaPrediccion       │
│ CategoriaCalidad       │    │ CategoriaPredicha     │
└────────────────────────┘    └──────────────────────┘
                                          │ *
                                          │
                                    ──────┘
                                   │ 1
                                   ▼
                      ┌─────────────────────────┐
                      │     MetricasModelo       │
                      │ PK: IdMetrica            │
                      │ Modelo                   │
                      │ Accuracy, F1Score...     │
                      │ EsModeloActivo           │
                      └─────────────────────────┘

┌───────────────────────────┐    ┌───────────────────────┐
│  VariablesMeteorologicas  │    │  EjecucionesProceso   │
│  PK: IdClima              │    │  PK: IdEjecucion      │
│  UK: Fecha + Ciudad       │    │  NombreProceso        │
│  Temperatura, Humedad...  │    │  Estado, Duracion...  │
└───────────────────────────┘    └───────────────────────┘
```

---

## Descripción de tablas

### 1. `Estaciones`

Almacena las estaciones de monitoreo ambiental de la red REMMAQ Quito u otras redes.

| Columna | Tipo | Nullable | Descripción |
|---|---|---|---|
| `IdEstacion` | `INT IDENTITY(1,1)` | NO | PK auto-incremental |
| `NombreEstacion` | `NVARCHAR(150)` | NO | Nombre de la estación (ej. "Cotocollao") |
| `Ciudad` | `NVARCHAR(100)` | NO | Ciudad donde opera |
| `Zona` | `NVARCHAR(100)` | SÍ | Sector o zona de la ciudad |
| `Latitud` | `DECIMAL(10,6)` | SÍ | Coordenada geográfica latitud |
| `Longitud` | `DECIMAL(10,6)` | SÍ | Coordenada geográfica longitud |
| `AltitudMsnm` | `DECIMAL(8,2)` | SÍ | Metros sobre el nivel del mar |
| `FuenteDatos` | `NVARCHAR(100)` | SÍ | Fuente de datos (REMMAQ, OpenAQ) |
| `Activa` | `BIT` | NO | 1 = activa, 0 = inactiva. Default: 1 |
| `FechaRegistro` | `DATETIME2` | NO | Timestamp de registro. Default: `SYSDATETIME()` |

**Estaciones esperadas de REMMAQ Quito:**
Belisario, Carapungo, Cotocollao, El Camal, Guamaní, Tumbaco, Los Chillos, Centro, Sur, Norte

---

### 2. `MedicionesCalidadAire`

Tabla principal. Almacena mediciones históricas de contaminantes por fecha y estación.

| Columna | Tipo | Nullable | Descripción |
|---|---|---|---|
| `IdMedicion` | `BIGINT IDENTITY(1,1)` | NO | PK auto-incremental |
| `Fecha` | `DATE` | NO | Fecha de la medición (sin hora) |
| `IdEstacion` | `INT` | NO | FK → `Estaciones.IdEstacion` |
| `PM25` | `DECIMAL(10,4)` | SÍ | Material particulado fino ≤2.5µm (µg/m³) |
| `PM10` | `DECIMAL(10,4)` | SÍ | Material particulado grueso ≤10µm (µg/m³) |
| `CO` | `DECIMAL(10,4)` | SÍ | Monóxido de carbono (ppm) |
| `NO2` | `DECIMAL(10,4)` | SÍ | Dióxido de nitrógeno (µg/m³) |
| `O3` | `DECIMAL(10,4)` | SÍ | Ozono troposférico (µg/m³) |
| `SO2` | `DECIMAL(10,4)` | SÍ | Dióxido de azufre (µg/m³) |
| `CategoriaCalidad` | `NVARCHAR(50)` | SÍ | Categoría calculada desde PM25 |
| `IndiceICA` | `DECIMAL(8,2)` | SÍ | Índice de Calidad del Aire numérico |
| `FuenteDatos` | `NVARCHAR(100)` | SÍ | Origen del dato |
| `FechaCarga` | `DATETIME2` | NO | Timestamp de inserción. Default: `SYSDATETIME()` |

**Categorías válidas de `CategoriaCalidad` (CHECK constraint):**

| Categoría | Rango PM2.5 (µg/m³) |
|---|---|
| `Buena` | ≤ 12.0 |
| `Moderada` | 12.1 – 35.4 |
| `Mala` | 35.5 – 55.4 |
| `Muy mala` | 55.5 – 150.4 |
| `Peligrosa` | > 150.4 |

---

### 3. `VariablesMeteorologicas`

Variables climáticas diarias por fecha y ciudad. Fuente típica: NASA POWER API.

| Columna | Tipo | Nullable | Descripción |
|---|---|---|---|
| `IdClima` | `BIGINT IDENTITY(1,1)` | NO | PK auto-incremental |
| `Fecha` | `DATE` | NO | Fecha de la observación |
| `Ciudad` | `NVARCHAR(100)` | NO | Ciudad de referencia |
| `Temperatura` | `DECIMAL(10,4)` | SÍ | Temperatura promedio (°C) |
| `TemperaturaMax` | `DECIMAL(10,4)` | SÍ | Temperatura máxima (°C) |
| `TemperaturaMin` | `DECIMAL(10,4)` | SÍ | Temperatura mínima (°C) |
| `Humedad` | `DECIMAL(10,4)` | SÍ | Humedad relativa (%) |
| `VelocidadViento` | `DECIMAL(10,4)` | SÍ | Velocidad del viento (m/s) |
| `DireccionViento` | `DECIMAL(8,2)` | SÍ | Dirección del viento (0-360°) |
| `Precipitacion` | `DECIMAL(10,4)` | SÍ | Precipitación total diaria (mm) |
| `RadiacionSolar` | `DECIMAL(10,4)` | SÍ | Radiación solar en superficie (W/m²) |
| `PresionAtmosferica` | `DECIMAL(10,4)` | SÍ | Presión atmosférica (hPa) |
| `FuenteDatos` | `NVARCHAR(100)` | SÍ | Fuente de datos (NASA POWER, INAMHI) |
| `FechaCarga` | `DATETIME2` | NO | Timestamp de inserción |

**Constraints:**
- `UQ_Clima_Fecha_Ciudad`: unicidad por fecha y ciudad.
- `CK_Clima_Humedad_Rango`: Humedad entre 0 y 100.

---

### 4. `MetricasModelo`

Métricas de evaluación de cada modelo ML entrenado. Permite auditar entrenamientos.

| Columna | Tipo | Nullable | Descripción |
|---|---|---|---|
| `IdMetrica` | `INT IDENTITY(1,1)` | NO | PK auto-incremental |
| `Modelo` | `NVARCHAR(100)` | NO | Nombre del modelo (ej. "Random Forest") |
| `VersionModelo` | `NVARCHAR(50)` | SÍ | Versión o tag del modelo |
| `Accuracy` | `DECIMAL(10,4)` | SÍ | Exactitud global (0-1) |
| `PrecisionScore` | `DECIMAL(10,4)` | SÍ | Precisión macro avg (0-1) |
| `Recall` | `DECIMAL(10,4)` | SÍ | Recall macro avg (0-1) |
| `F1Score` | `DECIMAL(10,4)` | SÍ | F1-score macro avg (0-1) |
| `TotalRegistrosTrain` | `INT` | SÍ | Registros usados en entrenamiento |
| `TotalRegistrosTest` | `INT` | SÍ | Registros usados en evaluación |
| `PorcentajeTest` | `DECIMAL(5,2)` | SÍ | % del dataset para test (ej. 20.00) |
| `FeaturesUsadas` | `NVARCHAR(MAX)` | SÍ | Lista de features separadas por coma |
| `Hiperparametros` | `NVARCHAR(MAX)` | SÍ | Hiperparámetros en texto |
| `RutaArchivoModelo` | `NVARCHAR(500)` | SÍ | Ruta relativa al archivo .pkl |
| `Observacion` | `NVARCHAR(MAX)` | SÍ | Notas del entrenamiento |
| `EsModeloActivo` | `BIT` | NO | 1 = modelo en producción. Default: 0 |
| `FechaEntrenamiento` | `DATETIME2` | NO | Timestamp del entrenamiento |

---

### 5. `Predicciones`

Predicciones de calidad del aire generadas por el modelo. FK con `Estaciones` y `MetricasModelo`.

| Columna | Tipo | Nullable | Descripción |
|---|---|---|---|
| `IdPrediccion` | `BIGINT IDENTITY(1,1)` | NO | PK auto-incremental |
| `FechaPrediccion` | `DATE` | NO | Fecha predicha |
| `IdEstacion` | `INT` | NO | FK → `Estaciones.IdEstacion` |
| `CategoriaPredicha` | `NVARCHAR(50)` | NO | Categoría predicha (CHECK válida) |
| `ValorPM25Predicho` | `DECIMAL(10,4)` | SÍ | PM2.5 predicho (µg/m³) |
| `Probabilidad` | `DECIMAL(6,4)` | SÍ | Probabilidad de la predicción (0-1) |
| `ModeloUtilizado` | `NVARCHAR(100)` | NO | Nombre del modelo |
| `VersionModelo` | `NVARCHAR(50)` | SÍ | Versión del modelo |
| `IdMetrica` | `INT` | SÍ | FK → `MetricasModelo.IdMetrica` |
| `TipoPrediccion` | `NVARCHAR(50)` | SÍ | batch / individual / backtest |
| `Validada` | `BIT` | NO | 1 = validada manualmente. Default: 0 |
| `CategoriaReal` | `NVARCHAR(50)` | SÍ | Categoría observada (para evaluación) |
| `FechaGeneracion` | `DATETIME2` | NO | Timestamp de generación |

---

### 6. `EjecucionesProceso`

Registro de cada ejecución del pipeline Python. Permite auditar el proceso de carga.

| Columna | Tipo | Nullable | Descripción |
|---|---|---|---|
| `IdEjecucion` | `INT IDENTITY(1,1)` | NO | PK auto-incremental |
| `NombreProceso` | `NVARCHAR(200)` | NO | Nombre del script ejecutado |
| `FaseProceso` | `NVARCHAR(50)` | SÍ | Fase del proyecto (ej. "Fase 3") |
| `Estado` | `NVARCHAR(50)` | NO | Iniciado/En progreso/Completado/Error |
| `FechaInicio` | `DATETIME2` | NO | Inicio de la ejecución |
| `FechaFin` | `DATETIME2` | SÍ | Fin de la ejecución |
| `DuracionSegundos` | `DECIMAL(10,2)` | SÍ | Duración calculada en segundos |
| `RegistrosProcesados` | `INT` | SÍ | Total de registros procesados |
| `RegistrosInsertados` | `INT` | SÍ | Registros insertados con éxito |
| `RegistrosError` | `INT` | SÍ | Registros rechazados |
| `Mensaje` | `NVARCHAR(MAX)` | SÍ | Descripción del resultado |
| `DetalleError` | `NVARCHAR(MAX)` | SÍ | Detalle técnico del error |
| `VersionScript` | `NVARCHAR(50)` | SÍ | Versión del script Python |
| `ParametrosEntrada` | `NVARCHAR(MAX)` | SÍ | Parámetros de entrada en texto |

---

## Índices creados (16 en total)

| Índice | Tabla | Columnas clave | Propósito |
|---|---|---|---|
| `IX_Mediciones_Fecha` | MedicionesCalidadAire | Fecha | Evolución temporal |
| `IX_Mediciones_Estacion_Fecha` | MedicionesCalidadAire | IdEstacion, Fecha | Análisis por estación |
| `IX_Mediciones_CategoriaCalidad` | MedicionesCalidadAire | CategoriaCalidad | Distribución de categorías |
| `IX_Mediciones_PM25` | MedicionesCalidadAire | PM25 | Análisis del contaminante principal |
| `IX_Mediciones_FechaCarga` | MedicionesCalidadAire | FechaCarga DESC | Auditoría de cargas |
| `IX_Clima_Fecha_Ciudad` | VariablesMeteorologicas | Fecha, Ciudad | JOIN con mediciones |
| `IX_Clima_Ciudad` | VariablesMeteorologicas | Ciudad | Filtro por ciudad |
| `IX_Predicciones_FechaPrediccion` | Predicciones | FechaPrediccion DESC | Últimas predicciones |
| `IX_Predicciones_Estacion_Fecha` | Predicciones | IdEstacion, FechaPrediccion | Por estación |
| `IX_Predicciones_FechaGeneracion` | Predicciones | FechaGeneracion DESC | Auditoría |
| `IX_Estaciones_Ciudad` | Estaciones | Ciudad | Filtro por ciudad |
| `IX_Estaciones_Nombre` | Estaciones | NombreEstacion | Búsqueda por nombre |
| `IX_Metricas_Modelo_Activo` | MetricasModelo | EsModeloActivo, Modelo | Modelo vigente |
| `IX_Metricas_FechaEntrenamiento` | MetricasModelo | FechaEntrenamiento DESC | Historial |
| `IX_Ejecuciones_Estado_Fecha` | EjecucionesProceso | Estado, FechaInicio | Monitoreo |
| `IX_Ejecuciones_NombreProceso` | EjecucionesProceso | NombreProceso, FechaInicio | Por script |

---

## Procedimientos almacenados (10 en total)

| Procedimiento | Propósito | Usado por |
|---|---|---|
| `sp_InsertarEstacion` | Insertar o actualizar estación (UPSERT por nombre+ciudad) | `04_integracion_sql_server.py` |
| `sp_InsertarMedicionCalidadAire` | Insertar medición con validación y cálculo de categoría | `04_integracion_sql_server.py` |
| `sp_InsertarVariableMeteorologica` | UPSERT de datos meteorológicos por fecha y ciudad | `04_integracion_sql_server.py` |
| `sp_RegistrarMetricaModelo` | Registrar métricas de un modelo ML entrenado | `05_entrenamiento_modelo.py` |
| `sp_RegistrarPrediccion` | Registrar predicción individual con validación | `06_generar_predicciones.py` |
| `sp_IniciarEjecucionProceso` | Registrar inicio de ejecución del pipeline | Todos los scripts Python |
| `sp_FinalizarEjecucionProceso` | Actualizar estado final y duración del proceso | Todos los scripts Python |
| `sp_ObtenerResumenCalidadAire` | Resumen analítico con filtros opcionales | Notebook, consultas analíticas |
| `sp_ObtenerUltimasPredicciones` | Últimas N predicciones con info de estación | Notebook, consultas analíticas |
| `sp_ActivarModelo` | Marcar un modelo como activo/en producción | `05_entrenamiento_modelo.py` |

---

## Convenciones de nomenclatura aplicadas

| Elemento | Convención | Ejemplo aplicado |
|---|---|---|
| Tablas | PascalCase | `MedicionesCalidadAire` |
| Columnas | PascalCase | `FechaCarga`, `PM25` |
| PK | `PK_Tabla` | `PK_Estaciones` |
| FK | `FK_TablaHijo_TablaParent` | `FK_Mediciones_Estaciones` |
| Unique | `UQ_Tabla_Columnas` | `UQ_Clima_Fecha_Ciudad` |
| Check | `CK_Tabla_Descripcion` | `CK_Mediciones_PM25_Positivo` |
| Índice | `IX_Tabla_Columna` | `IX_Mediciones_Fecha` |
| Stored Proc | `sp_AccionDescripcion` | `sp_RegistrarPrediccion` |

---

## Cómo usar desde Python

```python
# Llamar a un stored procedure desde Python con pyodbc
import pyodbc

conn = pyodbc.connect(connection_string)
cursor = conn.cursor()

# Insertar estación
cursor.execute(
    "EXEC dbo.sp_InsertarEstacion ?, ?, ?, ?, ?, ?, ?, ?",
    "Cotocollao", "Quito", "Norte", -0.1064, -78.5058, 2739.0, "REMMAQ", 1
)
conn.commit()

# Insertar medición
cursor.execute(
    "EXEC dbo.sp_InsertarMedicionCalidadAire ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?",
    "2023-06-15", 1, 18.5, 32.1, 0.8, 25.3, 40.1, 4.2, None, None, "REMMAQ"
)
conn.commit()
```

Ver `scripts/04_integracion_sql_server.py` para implementación completa.
