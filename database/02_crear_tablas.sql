-- ============================================================
-- SIAQ: Sistema Inteligente de Análisis Predictivo de la
--       Calidad del Aire en Quito
-- ============================================================
-- Script  : 02_crear_tablas.sql
-- Propósito: Crear las 6 tablas del sistema con PK, FK y
--            restricciones de integridad referencial
-- Motor   : SQL Server 2017 o superior
-- Autor   : SIAQ Project — sql-server-architect
-- Fecha   : 2026-05-05
-- ============================================================
-- TABLAS CREADAS:
--   1. Estaciones              — Estaciones de monitoreo ambiental
--   2. MedicionesCalidadAire   — Mediciones históricas de contaminantes
--   3. VariablesMeteorologicas — Variables climáticas por fecha y ciudad
--   4. MetricasModelo          — Métricas de evaluación de modelos ML
--   5. Predicciones            — Predicciones generadas por el modelo
--   6. EjecucionesProceso      — Registro de ejecuciones del pipeline Python
-- ============================================================
-- INSTRUCCIÓN DE EJECUCIÓN:
--   Ejecutar después de 01_crear_base_datos.sql
-- ============================================================

USE SIAQ_CalidadAire;
GO

-- ============================================================
-- TABLA 1: Estaciones
-- Almacena las estaciones de monitoreo ambiental de la red
-- REMMAQ Quito u otras redes de monitoreo.
-- Es la tabla padre referenciada por MedicionesCalidadAire
-- y Predicciones.
-- ============================================================

IF NOT EXISTS (
    SELECT 1 FROM sys.objects
    WHERE object_id = OBJECT_ID(N'dbo.Estaciones')
    AND type = N'U'
)
BEGIN
    CREATE TABLE dbo.Estaciones (
        -- Identificador único auto-incremental
        IdEstacion          INT             IDENTITY(1,1)   NOT NULL,
        -- Nombre completo de la estación (ej. "Cotocollao", "Belisario")
        NombreEstacion      NVARCHAR(150)                   NOT NULL,
        -- Ciudad donde opera la estación
        Ciudad              NVARCHAR(100)                   NOT NULL,
        -- Zona o sector dentro de la ciudad
        Zona                NVARCHAR(100)                   NULL,
        -- Coordenada geográfica latitud en grados decimales
        Latitud             DECIMAL(10,6)                   NULL,
        -- Coordenada geográfica longitud en grados decimales
        Longitud            DECIMAL(10,6)                   NULL,
        -- Altitud en metros sobre el nivel del mar (relevante para Quito)
        AltitudMsnm         DECIMAL(8,2)                    NULL,
        -- Fuente de los datos de esta estación (REMMAQ, OpenAQ, etc.)
        FuenteDatos         NVARCHAR(100)                   NULL,
        -- Indica si la estación está actualmente operativa
        Activa              BIT                             NOT NULL    DEFAULT 1,
        -- Fecha y hora en que se registró la estación en el sistema
        FechaRegistro       DATETIME2                       NOT NULL    DEFAULT SYSDATETIME(),

        CONSTRAINT PK_Estaciones PRIMARY KEY (IdEstacion)
    );

    PRINT 'Tabla Estaciones creada correctamente.';
END
ELSE
BEGIN
    PRINT 'Tabla Estaciones ya existe. No se realizaron cambios.';
END
GO

-- ============================================================
-- TABLA 2: MedicionesCalidadAire
-- Almacena las mediciones históricas de contaminantes
-- atmosféricos por fecha, estación y contaminante.
-- Tabla principal del análisis de calidad del aire.
-- Referencia a Estaciones mediante FK.
-- ============================================================

IF NOT EXISTS (
    SELECT 1 FROM sys.objects
    WHERE object_id = OBJECT_ID(N'dbo.MedicionesCalidadAire')
    AND type = N'U'
)
BEGIN
    CREATE TABLE dbo.MedicionesCalidadAire (
        -- Identificador único auto-incremental (BIGINT por volumen de datos)
        IdMedicion          BIGINT          IDENTITY(1,1)   NOT NULL,
        -- Fecha de la medición (solo fecha, sin hora)
        Fecha               DATE                            NOT NULL,
        -- Referencia a la estación que realizó la medición
        IdEstacion          INT                             NOT NULL,
        -- Material particulado fino ≤ 2.5 µm (µg/m³)
        PM25                DECIMAL(10,4)                   NULL,
        -- Material particulado grueso ≤ 10 µm (µg/m³)
        PM10                DECIMAL(10,4)                   NULL,
        -- Monóxido de carbono (ppm)
        CO                  DECIMAL(10,4)                   NULL,
        -- Dióxido de nitrógeno (µg/m³)
        NO2                 DECIMAL(10,4)                   NULL,
        -- Ozono troposférico (µg/m³)
        O3                  DECIMAL(10,4)                   NULL,
        -- Dióxido de azufre (µg/m³)
        SO2                 DECIMAL(10,4)                   NULL,
        -- Categoría de calidad del aire calculada según PM2.5
        -- Valores posibles: Buena, Moderada, Mala, Muy mala, Peligrosa
        CategoriaCalidad    NVARCHAR(50)                    NULL,
        -- Índice de Calidad del Aire numérico (calculado externamente)
        IndiceICA           DECIMAL(8,2)                    NULL,
        -- Fuente de los datos (REMMAQ, OpenAQ, CSV importado, etc.)
        FuenteDatos         NVARCHAR(100)                   NULL,
        -- Timestamp de cuando se insertó el registro en SQL Server
        FechaCarga          DATETIME2                       NOT NULL    DEFAULT SYSDATETIME(),

        CONSTRAINT PK_MedicionesCalidadAire
            PRIMARY KEY (IdMedicion),

        CONSTRAINT FK_Mediciones_Estaciones
            FOREIGN KEY (IdEstacion)
            REFERENCES dbo.Estaciones(IdEstacion),

        -- Restricción para que PM2.5 no sea negativo
        CONSTRAINT CK_Mediciones_PM25_Positivo
            CHECK (PM25 IS NULL OR PM25 >= 0),

        -- Restricción para que PM10 no sea negativo
        CONSTRAINT CK_Mediciones_PM10_Positivo
            CHECK (PM10 IS NULL OR PM10 >= 0),

        -- Restricción sobre categorías válidas de calidad del aire
        CONSTRAINT CK_Mediciones_CategoriaValida
            CHECK (
                CategoriaCalidad IS NULL OR
                CategoriaCalidad IN (
                    N'Buena', N'Moderada', N'Mala', N'Muy mala', N'Peligrosa'
                )
            )
    );

    PRINT 'Tabla MedicionesCalidadAire creada correctamente.';
END
ELSE
BEGIN
    PRINT 'Tabla MedicionesCalidadAire ya existe. No se realizaron cambios.';
END
GO

-- ============================================================
-- TABLA 3: VariablesMeteorologicas
-- Almacena variables climáticas diarias por fecha y ciudad.
-- Se usa para enriquecer el análisis y el modelo predictivo.
-- Fuente típica: NASA POWER API.
-- ============================================================

IF NOT EXISTS (
    SELECT 1 FROM sys.objects
    WHERE object_id = OBJECT_ID(N'dbo.VariablesMeteorologicas')
    AND type = N'U'
)
BEGIN
    CREATE TABLE dbo.VariablesMeteorologicas (
        -- Identificador único auto-incremental
        IdClima             BIGINT          IDENTITY(1,1)   NOT NULL,
        -- Fecha de la observación meteorológica
        Fecha               DATE                            NOT NULL,
        -- Ciudad de referencia para los datos meteorológicos
        Ciudad              NVARCHAR(100)                   NOT NULL,
        -- Temperatura promedio diaria en grados Celsius
        Temperatura         DECIMAL(10,4)                   NULL,
        -- Temperatura máxima del día en grados Celsius
        TemperaturaMax      DECIMAL(10,4)                   NULL,
        -- Temperatura mínima del día en grados Celsius
        TemperaturaMin      DECIMAL(10,4)                   NULL,
        -- Humedad relativa promedio (porcentaje)
        Humedad             DECIMAL(10,4)                   NULL,
        -- Velocidad del viento promedio (m/s)
        VelocidadViento     DECIMAL(10,4)                   NULL,
        -- Dirección predominante del viento (grados 0-360)
        DireccionViento     DECIMAL(8,2)                    NULL,
        -- Precipitación total diaria (mm)
        Precipitacion       DECIMAL(10,4)                   NULL,
        -- Radiación solar global en superficie (W/m²)
        RadiacionSolar      DECIMAL(10,4)                   NULL,
        -- Presión atmosférica (hPa)
        PresionAtmosferica  DECIMAL(10,4)                   NULL,
        -- Fuente de los datos meteorológicos (NASA POWER, INAMHI, etc.)
        FuenteDatos         NVARCHAR(100)                   NULL,
        -- Timestamp de inserción en SQL Server
        FechaCarga          DATETIME2                       NOT NULL    DEFAULT SYSDATETIME(),

        CONSTRAINT PK_VariablesMeteorologicas
            PRIMARY KEY (IdClima),

        -- Unicidad por fecha y ciudad para evitar duplicados
        CONSTRAINT UQ_Clima_Fecha_Ciudad
            UNIQUE (Fecha, Ciudad),

        -- Humedad no puede superar 100%
        CONSTRAINT CK_Clima_Humedad_Rango
            CHECK (Humedad IS NULL OR (Humedad >= 0 AND Humedad <= 100)),

        -- Velocidad del viento no puede ser negativa
        CONSTRAINT CK_Clima_VientoPositivo
            CHECK (VelocidadViento IS NULL OR VelocidadViento >= 0)
    );

    PRINT 'Tabla VariablesMeteorologicas creada correctamente.';
END
ELSE
BEGIN
    PRINT 'Tabla VariablesMeteorologicas ya existe. No se realizaron cambios.';
END
GO

-- ============================================================
-- TABLA 4: MetricasModelo
-- Almacena las métricas de evaluación de cada modelo de ML
-- entrenado. Permite comparar modelos y auditar el proceso
-- de entrenamiento a lo largo del tiempo.
-- ============================================================

IF NOT EXISTS (
    SELECT 1 FROM sys.objects
    WHERE object_id = OBJECT_ID(N'dbo.MetricasModelo')
    AND type = N'U'
)
BEGIN
    CREATE TABLE dbo.MetricasModelo (
        -- Identificador único auto-incremental
        IdMetrica           INT             IDENTITY(1,1)   NOT NULL,
        -- Nombre del modelo evaluado (Random Forest, Arbol Decision, etc.)
        Modelo              NVARCHAR(100)                   NOT NULL,
        -- Versión del modelo para permitir múltiples entrenamientos
        VersionModelo       NVARCHAR(50)                    NULL,
        -- Exactitud global (accuracy) del modelo — entre 0 y 1
        Accuracy            DECIMAL(10,4)                   NULL,
        -- Precisión ponderada (macro avg) — entre 0 y 1
        PrecisionScore      DECIMAL(10,4)                   NULL,
        -- Sensibilidad o recall ponderado (macro avg) — entre 0 y 1
        Recall              DECIMAL(10,4)                   NULL,
        -- F1-score ponderado (macro avg) — entre 0 y 1
        F1Score             DECIMAL(10,4)                   NULL,
        -- Total de registros usados en el entrenamiento
        TotalRegistrosTrain INT                             NULL,
        -- Total de registros usados en la evaluación (test)
        TotalRegistrosTest  INT                             NULL,
        -- Porcentaje del dataset usado para pruebas (ej. 20)
        PorcentajeTest      DECIMAL(5,2)                    NULL,
        -- Lista de features usadas separadas por coma
        FeaturesUsadas      NVARCHAR(MAX)                   NULL,
        -- Hiperparámetros del modelo en formato texto
        Hiperparametros     NVARCHAR(MAX)                   NULL,
        -- Ruta relativa al archivo .pkl del modelo guardado
        RutaArchivoModelo   NVARCHAR(500)                   NULL,
        -- Notas adicionales sobre el entrenamiento
        Observacion         NVARCHAR(MAX)                   NULL,
        -- Indica si este es el modelo activo/en producción
        EsModeloActivo      BIT                             NOT NULL    DEFAULT 0,
        -- Fecha y hora del entrenamiento
        FechaEntrenamiento  DATETIME2                       NOT NULL    DEFAULT SYSDATETIME(),

        CONSTRAINT PK_MetricasModelo
            PRIMARY KEY (IdMetrica),

        -- Accuracy debe estar entre 0 y 1
        CONSTRAINT CK_Metricas_Accuracy_Rango
            CHECK (Accuracy IS NULL OR (Accuracy >= 0 AND Accuracy <= 1)),

        -- F1Score debe estar entre 0 y 1
        CONSTRAINT CK_Metricas_F1Score_Rango
            CHECK (F1Score IS NULL OR (F1Score >= 0 AND F1Score <= 1))
    );

    PRINT 'Tabla MetricasModelo creada correctamente.';
END
ELSE
BEGIN
    PRINT 'Tabla MetricasModelo ya existe. No se realizaron cambios.';
END
GO

-- ============================================================
-- TABLA 5: Predicciones
-- Almacena las predicciones de calidad del aire generadas
-- por el modelo entrenado. Cada predicción se vincula a una
-- estación y opcionalmente a las métricas del modelo usado.
-- ============================================================

IF NOT EXISTS (
    SELECT 1 FROM sys.objects
    WHERE object_id = OBJECT_ID(N'dbo.Predicciones')
    AND type = N'U'
)
BEGIN
    CREATE TABLE dbo.Predicciones (
        -- Identificador único auto-incremental
        IdPrediccion        BIGINT          IDENTITY(1,1)   NOT NULL,
        -- Fecha para la cual se generó la predicción
        FechaPrediccion     DATE                            NOT NULL,
        -- Estación para la cual se predijo la calidad del aire
        IdEstacion          INT                             NOT NULL,
        -- Categoría predicha: Buena, Moderada, Mala, Muy mala, Peligrosa
        CategoriaPredicha   NVARCHAR(50)                   NOT NULL,
        -- Valor numérico de PM2.5 predicho (µg/m³), si el modelo lo provee
        ValorPM25Predicho   DECIMAL(10,4)                   NULL,
        -- Probabilidad de la predicción (si el modelo provee predict_proba)
        Probabilidad        DECIMAL(6,4)                    NULL,
        -- Nombre del modelo utilizado para la predicción
        ModeloUtilizado     NVARCHAR(100)                   NOT NULL,
        -- Versión del modelo para trazabilidad
        VersionModelo       NVARCHAR(50)                    NULL,
        -- Referencia a las métricas del modelo usado (opcional)
        IdMetrica           INT                             NULL,
        -- Tipo de predicción: "batch", "individual", "backtest"
        TipoPrediccion      NVARCHAR(50)                    NULL        DEFAULT N'batch',
        -- Indicador de si la predicción fue validada manualmente
        Validada            BIT                             NOT NULL    DEFAULT 0,
        -- Categoría real observada (para comparar con la predicción)
        CategoriaReal       NVARCHAR(50)                    NULL,
        -- Timestamp de generación de la predicción
        FechaGeneracion     DATETIME2                       NOT NULL    DEFAULT SYSDATETIME(),

        CONSTRAINT PK_Predicciones
            PRIMARY KEY (IdPrediccion),

        CONSTRAINT FK_Predicciones_Estaciones
            FOREIGN KEY (IdEstacion)
            REFERENCES dbo.Estaciones(IdEstacion),

        CONSTRAINT FK_Predicciones_MetricasModelo
            FOREIGN KEY (IdMetrica)
            REFERENCES dbo.MetricasModelo(IdMetrica),

        -- Restricción sobre categorías predichas válidas
        CONSTRAINT CK_Predicciones_CategoriaValida
            CHECK (
                CategoriaPredicha IN (
                    N'Buena', N'Moderada', N'Mala', N'Muy mala', N'Peligrosa'
                )
            ),

        -- Probabilidad entre 0 y 1
        CONSTRAINT CK_Predicciones_Probabilidad_Rango
            CHECK (Probabilidad IS NULL OR (Probabilidad >= 0 AND Probabilidad <= 1))
    );

    PRINT 'Tabla Predicciones creada correctamente.';
END
ELSE
BEGIN
    PRINT 'Tabla Predicciones ya existe. No se realizaron cambios.';
END
GO

-- ============================================================
-- TABLA 6: EjecucionesProceso
-- Registra cada ejecución del pipeline Python con su estado,
-- duración y estadísticas. Permite auditar el proceso de
-- carga de datos e identificar errores en el pipeline.
-- ============================================================

IF NOT EXISTS (
    SELECT 1 FROM sys.objects
    WHERE object_id = OBJECT_ID(N'dbo.EjecucionesProceso')
    AND type = N'U'
)
BEGIN
    CREATE TABLE dbo.EjecucionesProceso (
        -- Identificador único auto-incremental
        IdEjecucion         INT             IDENTITY(1,1)   NOT NULL,
        -- Nombre del script o proceso ejecutado
        NombreProceso       NVARCHAR(200)                   NOT NULL,
        -- Fase del proyecto a la que corresponde (Fase 2, Fase 3, etc.)
        FaseProceso         NVARCHAR(50)                    NULL,
        -- Estado de la ejecución: Iniciado, Completado, Error, Cancelado
        Estado              NVARCHAR(50)                    NOT NULL    DEFAULT N'Iniciado',
        -- Fecha y hora de inicio del proceso
        FechaInicio         DATETIME2                       NOT NULL    DEFAULT SYSDATETIME(),
        -- Fecha y hora de finalización (NULL si aún está en curso)
        FechaFin            DATETIME2                       NULL,
        -- Duración total en segundos (calculada al actualizar FechaFin)
        DuracionSegundos    DECIMAL(10,2)                   NULL,
        -- Cantidad de registros procesados en esta ejecución
        RegistrosProcesados INT                             NULL,
        -- Cantidad de registros insertados correctamente
        RegistrosInsertados INT                             NULL,
        -- Cantidad de registros rechazados o con error
        RegistrosError      INT                             NULL,
        -- Mensaje descriptivo del resultado (éxito o descripción del error)
        Mensaje             NVARCHAR(MAX)                   NULL,
        -- Detalle técnico del error si Estado = 'Error'
        DetalleError        NVARCHAR(MAX)                   NULL,
        -- Versión del script Python ejecutado
        VersionScript       NVARCHAR(50)                    NULL,
        -- Parámetros de entrada del proceso (en formato texto)
        ParametrosEntrada   NVARCHAR(MAX)                   NULL,

        CONSTRAINT PK_EjecucionesProceso
            PRIMARY KEY (IdEjecucion),

        -- Restricción sobre estados válidos
        CONSTRAINT CK_Ejecuciones_EstadoValido
            CHECK (
                Estado IN (
                    N'Iniciado', N'Completado', N'Error', N'Cancelado', N'En progreso'
                )
            )
    );

    PRINT 'Tabla EjecucionesProceso creada correctamente.';
END
ELSE
BEGIN
    PRINT 'Tabla EjecucionesProceso ya existe. No se realizaron cambios.';
END
GO

-- ============================================================
-- VERIFICACIÓN FINAL: Confirmar que todas las tablas existen
-- ============================================================

SELECT
    t.name                          AS NombreTabla,
    p.rows                          AS FilasAproximadas,
    t.create_date                   AS FechaCreacion
FROM sys.tables t
INNER JOIN sys.partitions p
    ON t.object_id = p.object_id
    AND p.index_id IN (0, 1)
WHERE t.type = N'U'
ORDER BY t.create_date;
GO

PRINT '========================================================';
PRINT 'Script 02 completado: Todas las tablas creadas correctamente.';
PRINT 'Tablas en SIAQ_CalidadAire:';
PRINT '  1. Estaciones';
PRINT '  2. MedicionesCalidadAire';
PRINT '  3. VariablesMeteorologicas';
PRINT '  4. MetricasModelo';
PRINT '  5. Predicciones';
PRINT '  6. EjecucionesProceso';
PRINT 'Siguiente paso: Ejecutar 03_indices.sql';
PRINT '========================================================';
GO
