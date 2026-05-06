-- ============================================================
-- SIAQ: Sistema Inteligente de Análisis Predictivo de la
--       Calidad del Aire en Quito
-- ============================================================
-- Script  : 05_consultas_validacion.sql
-- Propósito: Consultas de validación, análisis y control de
--            calidad del sistema de base de datos SIAQ
-- Motor   : SQL Server 2017 o superior
-- Autor   : SIAQ Project — sql-server-architect
-- Fecha   : 2026-05-05
-- ============================================================
-- SECCIONES:
--   A. Validaciones de estructura (tablas, columnas, índices)
--   B. Validaciones de integridad (FK, nulos, rangos)
--   C. Consultas analíticas principales
--   D. Consultas de auditoría del pipeline
--   E. Consultas para el modelo predictivo
--   F. Prueba de procedimientos almacenados
-- ============================================================
-- INSTRUCCIÓN DE EJECUCIÓN:
--   Ejecutar sección por sección en SSMS para verificar
--   el estado del sistema después de cada fase del proyecto.
--   Las secciones F requieren datos previos.
-- ============================================================

USE SIAQ_CalidadAire;
GO

-- ============================================================
-- SECCIÓN A: VALIDACIONES DE ESTRUCTURA
-- Verificar que el esquema fue creado correctamente
-- ============================================================

PRINT '=== SECCIÓN A: Validaciones de estructura ===';
GO

-- A-01: Verificar que las 6 tablas existen
SELECT
    t.name                  AS NombreTabla,
    t.create_date           AS FechaCreacion,
    p.rows                  AS FilasActuales,
    SUM(a.total_pages) * 8  AS TamanoKB
FROM sys.tables t
INNER JOIN sys.partitions p
    ON t.object_id = p.object_id
    AND p.index_id IN (0, 1)
INNER JOIN sys.allocation_units a
    ON p.partition_id = a.container_id
WHERE t.type = N'U'
GROUP BY t.name, t.create_date, p.rows
ORDER BY t.name;
GO

-- A-02: Verificar columnas de cada tabla con sus tipos de datos
SELECT
    t.name                  AS Tabla,
    c.column_id             AS OrdenColumna,
    c.name                  AS Columna,
    tp.name                 AS TipoDato,
    CASE
        WHEN tp.name IN ('nvarchar', 'varchar', 'char', 'nchar')
        THEN CAST(c.max_length / 2 AS VARCHAR) + ' chars'
        WHEN tp.name IN ('decimal', 'numeric')
        THEN CAST(c.precision AS VARCHAR) + ',' + CAST(c.scale AS VARCHAR)
        ELSE ''
    END                     AS Precision,
    c.is_nullable           AS Nullable,
    c.is_identity           AS EsIdentity,
    OBJECT_DEFINITION(c.default_object_id) AS ValorPorDefecto
FROM sys.columns c
INNER JOIN sys.tables t
    ON c.object_id = t.object_id
INNER JOIN sys.types tp
    ON c.user_type_id = tp.user_type_id
WHERE t.type = N'U'
ORDER BY t.name, c.column_id;
GO

-- A-03: Verificar llaves primarias y foráneas
SELECT
    kc.CONSTRAINT_TYPE      AS TipoConstraint,
    kc.CONSTRAINT_NAME      AS NombreConstraint,
    kc.TABLE_NAME           AS Tabla,
    STRING_AGG(ku.COLUMN_NAME, ', ')
        WITHIN GROUP (ORDER BY ku.ORDINAL_POSITION)
                            AS Columnas
FROM INFORMATION_SCHEMA.TABLE_CONSTRAINTS kc
INNER JOIN INFORMATION_SCHEMA.KEY_COLUMN_USAGE ku
    ON kc.CONSTRAINT_NAME = ku.CONSTRAINT_NAME
WHERE kc.CONSTRAINT_TYPE IN ('PRIMARY KEY', 'FOREIGN KEY')
GROUP BY kc.CONSTRAINT_TYPE, kc.CONSTRAINT_NAME, kc.TABLE_NAME
ORDER BY Tabla, TipoConstraint;
GO

-- A-04: Verificar índices creados
SELECT
    t.name                  AS Tabla,
    i.name                  AS Indice,
    i.type_desc             AS TipoIndice,
    i.is_unique             AS EsUnico,
    COUNT(ic.column_id)     AS CantColumnas
FROM sys.indexes i
INNER JOIN sys.tables t
    ON i.object_id = t.object_id
INNER JOIN sys.index_columns ic
    ON i.object_id = ic.object_id
    AND i.index_id = ic.index_id
WHERE t.type = N'U'
    AND i.type > 0
ORDER BY t.name, i.name;
GO

-- A-05: Verificar procedimientos almacenados
SELECT
    name                    AS NombreProcedimiento,
    create_date             AS FechaCreacion,
    modify_date             AS UltimaModificacion
FROM sys.objects
WHERE type = N'P'
    AND is_ms_shipped = 0
ORDER BY name;
GO

-- ============================================================
-- SECCIÓN B: VALIDACIONES DE INTEGRIDAD
-- Verificar calidad de los datos insertados
-- ============================================================

PRINT '=== SECCIÓN B: Validaciones de integridad ===';
GO

-- B-01: Conteo de registros por tabla (resumen rápido)
SELECT 'Estaciones'             AS Tabla, COUNT(*) AS TotalRegistros FROM dbo.Estaciones
UNION ALL
SELECT 'MedicionesCalidadAire',         COUNT(*) FROM dbo.MedicionesCalidadAire
UNION ALL
SELECT 'VariablesMeteorologicas',       COUNT(*) FROM dbo.VariablesMeteorologicas
UNION ALL
SELECT 'MetricasModelo',                COUNT(*) FROM dbo.MetricasModelo
UNION ALL
SELECT 'Predicciones',                  COUNT(*) FROM dbo.Predicciones
UNION ALL
SELECT 'EjecucionesProceso',            COUNT(*) FROM dbo.EjecucionesProceso
ORDER BY Tabla;
GO

-- B-02: Verificar valores nulos en columnas críticas de MedicionesCalidadAire
SELECT
    COUNT(*)                        AS TotalRegistros,
    SUM(CASE WHEN PM25 IS NULL              THEN 1 ELSE 0 END) AS NulosPM25,
    SUM(CASE WHEN PM10 IS NULL              THEN 1 ELSE 0 END) AS NulosPM10,
    SUM(CASE WHEN CO IS NULL                THEN 1 ELSE 0 END) AS NulosCO,
    SUM(CASE WHEN NO2 IS NULL               THEN 1 ELSE 0 END) AS NulosNO2,
    SUM(CASE WHEN CategoriaCalidad IS NULL  THEN 1 ELSE 0 END) AS NulosCategoriaCalidad,
    SUM(CASE WHEN IdEstacion IS NULL        THEN 1 ELSE 0 END) AS NulosIdEstacion
FROM dbo.MedicionesCalidadAire;
GO

-- B-03: Verificar rangos de contaminantes (detectar valores atípicos)
SELECT
    'PM25'          AS Contaminante,
    MIN(PM25)       AS Minimo,
    MAX(PM25)       AS Maximo,
    AVG(PM25)       AS Promedio,
    STDEV(PM25)     AS DesviacionEstandar,
    COUNT(*)        AS TotalNoNulos
FROM dbo.MedicionesCalidadAire WHERE PM25 IS NOT NULL
UNION ALL
SELECT 'PM10',  MIN(PM10),  MAX(PM10),  AVG(PM10),  STDEV(PM10),  COUNT(*) FROM dbo.MedicionesCalidadAire WHERE PM10 IS NOT NULL
UNION ALL
SELECT 'CO',    MIN(CO),    MAX(CO),    AVG(CO),    STDEV(CO),    COUNT(*) FROM dbo.MedicionesCalidadAire WHERE CO IS NOT NULL
UNION ALL
SELECT 'NO2',   MIN(NO2),   MAX(NO2),   AVG(NO2),   STDEV(NO2),   COUNT(*) FROM dbo.MedicionesCalidadAire WHERE NO2 IS NOT NULL
UNION ALL
SELECT 'O3',    MIN(O3),    MAX(O3),    AVG(O3),    STDEV(O3),    COUNT(*) FROM dbo.MedicionesCalidadAire WHERE O3 IS NOT NULL
UNION ALL
SELECT 'SO2',   MIN(SO2),   MAX(SO2),   AVG(SO2),   STDEV(SO2),   COUNT(*) FROM dbo.MedicionesCalidadAire WHERE SO2 IS NOT NULL;
GO

-- B-04: Detectar posibles duplicados en mediciones (misma fecha y estación)
SELECT
    Fecha,
    IdEstacion,
    COUNT(*)        AS RegistrosDuplicados
FROM dbo.MedicionesCalidadAire
GROUP BY Fecha, IdEstacion
HAVING COUNT(*) > 1
ORDER BY RegistrosDuplicados DESC;
GO

-- B-05: Verificar integridad referencial de FK (mediciones sin estación válida)
SELECT
    m.IdMedicion,
    m.Fecha,
    m.IdEstacion    AS IdEstacionEnMedicion
FROM dbo.MedicionesCalidadAire m
WHERE NOT EXISTS (
    SELECT 1 FROM dbo.Estaciones e
    WHERE e.IdEstacion = m.IdEstacion
);
-- Si esta consulta retorna 0 filas, la integridad referencial es correcta
GO

-- B-06: Verificar categorías de calidad en rangos correctos de PM2.5
SELECT
    CategoriaCalidad,
    ROUND(MIN(PM25), 4)     AS PM25Min,
    ROUND(MAX(PM25), 4)     AS PM25Max,
    COUNT(*)                AS TotalRegistros
FROM dbo.MedicionesCalidadAire
WHERE CategoriaCalidad IS NOT NULL
  AND PM25 IS NOT NULL
GROUP BY CategoriaCalidad
ORDER BY MIN(PM25);
-- Los rangos esperados: Buena ≤12, Moderada 12-35.4, Mala 35.4-55.4, etc.
GO

-- ============================================================
-- SECCIÓN C: CONSULTAS ANALÍTICAS PRINCIPALES
-- Usadas en el notebook y las visualizaciones
-- ============================================================

PRINT '=== SECCIÓN C: Consultas analíticas principales ===';
GO

-- C-01: Promedio de PM2.5 por estación (ordenado de mayor a menor)
SELECT
    e.NombreEstacion,
    e.Ciudad,
    e.Zona,
    COUNT(m.IdMedicion)         AS TotalMediciones,
    ROUND(AVG(m.PM25), 4)       AS PromedioPM25,
    ROUND(AVG(m.PM10), 4)       AS PromedioPM10,
    ROUND(MIN(m.PM25), 4)       AS MinPM25,
    ROUND(MAX(m.PM25), 4)       AS MaxPM25
FROM dbo.MedicionesCalidadAire m
INNER JOIN dbo.Estaciones e
    ON m.IdEstacion = e.IdEstacion
WHERE m.PM25 IS NOT NULL
GROUP BY e.NombreEstacion, e.Ciudad, e.Zona
ORDER BY PromedioPM25 DESC;
GO

-- C-02: Evolución mensual de PM2.5 (para gráfico de línea temporal)
SELECT
    YEAR(Fecha)                 AS Anio,
    MONTH(Fecha)                AS Mes,
    FORMAT(Fecha, 'yyyy-MM')    AS AniMes,
    ROUND(AVG(PM25), 4)         AS PromedioPM25,
    ROUND(AVG(PM10), 4)         AS PromedioPM10,
    COUNT(*)                    AS TotalMediciones
FROM dbo.MedicionesCalidadAire
WHERE PM25 IS NOT NULL
GROUP BY YEAR(Fecha), MONTH(Fecha), FORMAT(Fecha, 'yyyy-MM')
ORDER BY Anio, Mes;
GO

-- C-03: Distribución de categorías de calidad del aire
SELECT
    CategoriaCalidad,
    COUNT(*)                    AS TotalRegistros,
    ROUND(
        COUNT(*) * 100.0 /
        NULLIF(SUM(COUNT(*)) OVER (), 0),
    2)                          AS Porcentaje
FROM dbo.MedicionesCalidadAire
WHERE CategoriaCalidad IS NOT NULL
GROUP BY CategoriaCalidad
ORDER BY
    CASE CategoriaCalidad
        WHEN N'Buena'       THEN 1
        WHEN N'Moderada'    THEN 2
        WHEN N'Mala'        THEN 3
        WHEN N'Muy mala'    THEN 4
        WHEN N'Peligrosa'   THEN 5
        ELSE 6
    END;
GO

-- C-04: Correlación indirecta temperatura-PM2.5 por ciudad
-- (Join de mediciones con variables meteorológicas)
SELECT
    m.Fecha,
    e.Ciudad,
    ROUND(m.PM25, 4)            AS PM25,
    ROUND(v.Temperatura, 4)     AS Temperatura,
    ROUND(v.Humedad, 4)         AS Humedad,
    ROUND(v.VelocidadViento, 4) AS VelocidadViento,
    ROUND(v.Precipitacion, 4)   AS Precipitacion,
    m.CategoriaCalidad
FROM dbo.MedicionesCalidadAire m
INNER JOIN dbo.Estaciones e
    ON m.IdEstacion = e.IdEstacion
LEFT JOIN dbo.VariablesMeteorologicas v
    ON m.Fecha = v.Fecha
    AND e.Ciudad = v.Ciudad
WHERE m.PM25 IS NOT NULL
ORDER BY m.Fecha;
GO

-- C-05: Promedio diario de PM2.5 para todas las estaciones
-- (Dataset para gráfico de evolución temporal)
SELECT
    Fecha,
    ROUND(AVG(PM25), 4)         AS PromedioDiarioPM25,
    ROUND(AVG(PM10), 4)         AS PromedioDiarioPM10,
    COUNT(DISTINCT IdEstacion)  AS EstacionesActivas
FROM dbo.MedicionesCalidadAire
WHERE PM25 IS NOT NULL
GROUP BY Fecha
ORDER BY Fecha;
GO

-- C-06: Comparación de contaminantes entre estaciones (análisis de barras)
SELECT
    e.NombreEstacion,
    e.Ciudad,
    ROUND(AVG(m.PM25), 4)   AS PromPM25,
    ROUND(AVG(m.PM10), 4)   AS PromPM10,
    ROUND(AVG(m.CO), 4)     AS PromCO,
    ROUND(AVG(m.NO2), 4)    AS PromNO2,
    ROUND(AVG(m.O3), 4)     AS PromO3,
    ROUND(AVG(m.SO2), 4)    AS PromSO2,
    COUNT(*)                AS TotalMediciones
FROM dbo.MedicionesCalidadAire m
INNER JOIN dbo.Estaciones e ON m.IdEstacion = e.IdEstacion
GROUP BY e.NombreEstacion, e.Ciudad
ORDER BY PromPM25 DESC;
GO

-- ============================================================
-- SECCIÓN D: CONSULTAS DE AUDITORÍA DEL PIPELINE
-- Monitoreo de ejecuciones del proceso Python
-- ============================================================

PRINT '=== SECCIÓN D: Consultas de auditoría del pipeline ===';
GO

-- D-01: Últimas 20 ejecuciones del pipeline
SELECT TOP 20
    IdEjecucion,
    NombreProceso,
    FaseProceso,
    Estado,
    FechaInicio,
    FechaFin,
    ROUND(DuracionSegundos, 2)  AS DuracionSeg,
    RegistrosProcesados,
    RegistrosInsertados,
    RegistrosError,
    LEFT(Mensaje, 100)          AS MensajeResumen
FROM dbo.EjecucionesProceso
ORDER BY FechaInicio DESC;
GO

-- D-02: Resumen de ejecuciones por estado
SELECT
    Estado,
    COUNT(*)                        AS Total,
    ROUND(AVG(DuracionSegundos), 2) AS DuracionPromSeg,
    SUM(RegistrosInsertados)        AS TotalInsertados
FROM dbo.EjecucionesProceso
GROUP BY Estado
ORDER BY Total DESC;
GO

-- D-03: Ejecuciones con errores (para diagnóstico)
SELECT
    IdEjecucion,
    NombreProceso,
    FaseProceso,
    FechaInicio,
    Mensaje,
    LEFT(DetalleError, 200)     AS ErrorResumen
FROM dbo.EjecucionesProceso
WHERE Estado = N'Error'
ORDER BY FechaInicio DESC;
GO

-- ============================================================
-- SECCIÓN E: CONSULTAS PARA EL MODELO PREDICTIVO
-- Datos que consume el pipeline Python de ML
-- ============================================================

PRINT '=== SECCIÓN E: Consultas para el modelo predictivo ===';
GO

-- E-01: Dataset completo para entrenamiento del modelo
-- (Mediciones + Variables meteorológicas + Variable objetivo)
SELECT
    m.Fecha,
    e.NombreEstacion        AS Estacion,
    e.Ciudad,
    m.PM25,
    m.PM10,
    m.CO,
    m.NO2,
    m.O3,
    m.SO2,
    v.Temperatura,
    v.Humedad,
    v.VelocidadViento,
    v.Precipitacion,
    v.RadiacionSolar,
    m.CategoriaCalidad      AS CategoriaCalidad   -- Variable objetivo
FROM dbo.MedicionesCalidadAire m
INNER JOIN dbo.Estaciones e
    ON m.IdEstacion = e.IdEstacion
LEFT JOIN dbo.VariablesMeteorologicas v
    ON m.Fecha = v.Fecha AND e.Ciudad = v.Ciudad
WHERE m.CategoriaCalidad IS NOT NULL
ORDER BY m.Fecha, e.NombreEstacion;
GO

-- E-02: Comparativa de métricas de todos los modelos entrenados
SELECT
    IdMetrica,
    Modelo,
    VersionModelo,
    ROUND(Accuracy, 4)          AS Accuracy,
    ROUND(PrecisionScore, 4)    AS Precision,
    ROUND(Recall, 4)            AS Recall,
    ROUND(F1Score, 4)           AS F1Score,
    TotalRegistrosTrain,
    TotalRegistrosTest,
    EsModeloActivo,
    FechaEntrenamiento
FROM dbo.MetricasModelo
ORDER BY F1Score DESC, FechaEntrenamiento DESC;
GO

-- E-03: Modelo actualmente activo (para predicciones nuevas)
SELECT
    IdMetrica,
    Modelo,
    VersionModelo,
    ROUND(Accuracy, 4)          AS Accuracy,
    ROUND(F1Score, 4)           AS F1Score,
    RutaArchivoModelo,
    FeaturesUsadas,
    FechaEntrenamiento
FROM dbo.MetricasModelo
WHERE EsModeloActivo = 1;
GO

-- E-04: Últimas 20 predicciones con información de estación
SELECT TOP 20
    p.FechaPrediccion,
    e.NombreEstacion,
    e.Ciudad,
    p.CategoriaPredicha,
    ROUND(p.ValorPM25Predicho, 4)   AS PM25Predicho,
    ROUND(p.Probabilidad, 4)        AS Probabilidad,
    p.ModeloUtilizado,
    p.TipoPrediccion,
    p.Validada,
    p.CategoriaReal,
    p.FechaGeneracion
FROM dbo.Predicciones p
INNER JOIN dbo.Estaciones e
    ON p.IdEstacion = e.IdEstacion
ORDER BY p.FechaGeneracion DESC;
GO

-- E-05: Comparación predicción vs realidad (cuando CategoriaReal está disponible)
SELECT
    p.FechaPrediccion,
    e.NombreEstacion,
    p.CategoriaPredicha,
    p.CategoriaReal,
    CASE
        WHEN p.CategoriaPredicha = p.CategoriaReal THEN 'CORRECTO'
        ELSE 'INCORRECTO'
    END                                 AS Resultado,
    p.ModeloUtilizado
FROM dbo.Predicciones p
INNER JOIN dbo.Estaciones e
    ON p.IdEstacion = e.IdEstacion
WHERE p.CategoriaReal IS NOT NULL
ORDER BY p.FechaPrediccion DESC;
GO

-- ============================================================
-- SECCIÓN F: PRUEBA DE PROCEDIMIENTOS ALMACENADOS
-- Ejecutar solo cuando se tengan datos de prueba disponibles
-- ============================================================

PRINT '=== SECCIÓN F: Pruebas de procedimientos ===';
GO

-- F-01: Probar sp_InsertarEstacion
-- (Descomenta para ejecutar en entorno de prueba)
/*
EXEC dbo.sp_InsertarEstacion
    @NombreEstacion = N'Cotocollao TEST',
    @Ciudad         = N'Quito',
    @Zona           = N'Norte',
    @Latitud        = -0.1064,
    @Longitud       = -78.5058,
    @AltitudMsnm    = 2739.0,
    @FuenteDatos    = N'REMMAQ';
*/

-- F-02: Probar sp_ObtenerResumenCalidadAire
-- (Se puede ejecutar en cualquier momento, retorna vacío si no hay datos)
EXEC dbo.sp_ObtenerResumenCalidadAire;
GO

-- F-03: Probar sp_ObtenerUltimasPredicciones
EXEC dbo.sp_ObtenerUltimasPredicciones @TopN = 10;
GO

-- ============================================================
-- VERIFICACIÓN FINAL: Estado completo del sistema
-- ============================================================

PRINT '=== VERIFICACIÓN FINAL: Estado del sistema SIAQ ===';

SELECT
    'BASE DE DATOS'             AS Componente,
    DB_NAME()                   AS Detalle,
    CAST(SYSDATETIME() AS NVARCHAR(50)) AS Timestamp
UNION ALL
SELECT 'TABLAS', CAST(COUNT(*) AS NVARCHAR(50)) + ' tablas creadas', '' FROM sys.tables WHERE type = 'U'
UNION ALL
SELECT 'ÍNDICES', CAST(COUNT(*) AS NVARCHAR(50)) + ' índices', '' FROM sys.indexes WHERE type > 0 AND object_id IN (SELECT object_id FROM sys.tables WHERE type = 'U') AND is_primary_key = 0
UNION ALL
SELECT 'PROCEDIMIENTOS', CAST(COUNT(*) AS NVARCHAR(50)) + ' stored procedures', '' FROM sys.objects WHERE type = 'P' AND is_ms_shipped = 0
UNION ALL
SELECT 'CONSTRAINTS', CAST(COUNT(*) AS NVARCHAR(50)) + ' constraints', '' FROM sys.objects WHERE type IN ('C', 'F', 'PK', 'UQ') AND is_ms_shipped = 0;
GO

PRINT '========================================================';
PRINT 'Script 05 completado.';
PRINT 'La base de datos SIAQ_CalidadAire está lista.';
PRINT '';
PRINT 'Para poblar la base de datos con datos reales:';
PRINT '  Ejecutar: python scripts/04_integracion_sql_server.py';
PRINT '';
PRINT 'Para poblar con datos de ejemplo:';
PRINT '  Primero ejecutar: python scripts/03_limpieza_datos.py';
PRINT '  Luego ejecutar:   python scripts/04_integracion_sql_server.py';
PRINT '========================================================';
GO

-- ============================================================
-- SECCIÓN G: VALIDACIÓN POST-CARGA DE DATOS
-- Ejecutar estas consultas DESPUÉS de correr el script Python
--   python scripts/04_integracion_sql_server.py
-- para verificar que los datos se cargaron correctamente.
-- ============================================================

PRINT '=== SECCIÓN G: Validación post-carga de datos ===';
GO

-- G-01: Conteo de registros por tabla (verificación rápida)
-- Resultado esperado después de cargar el dataset de ejemplo:
--   Estaciones             : 7
--   MedicionesCalidadAire  : 910
--   VariablesMeteorologicas: 130
--   EjecucionesProceso     : >= 1
SELECT
    'Estaciones'             AS Tabla, COUNT(*) AS TotalRegistros FROM dbo.Estaciones
UNION ALL
SELECT 'MedicionesCalidadAire',         COUNT(*) FROM dbo.MedicionesCalidadAire
UNION ALL
SELECT 'VariablesMeteorologicas',       COUNT(*) FROM dbo.VariablesMeteorologicas
UNION ALL
SELECT 'MetricasModelo',                COUNT(*) FROM dbo.MetricasModelo
UNION ALL
SELECT 'Predicciones',                  COUNT(*) FROM dbo.Predicciones
UNION ALL
SELECT 'EjecucionesProceso',            COUNT(*) FROM dbo.EjecucionesProceso
ORDER BY Tabla;
GO

-- G-02: Detalle de estaciones cargadas
-- Verifica que las 7 estaciones REMMAQ están registradas con sus metadatos.
SELECT
    IdEstacion,
    NombreEstacion,
    Ciudad,
    Zona,
    ROUND(Latitud,  6)  AS Latitud,
    ROUND(Longitud, 6)  AS Longitud,
    AltitudMsnm,
    Activa,
    FuenteDatos,
    CONVERT(VARCHAR(19), FechaRegistro, 120) AS FechaRegistro
FROM dbo.Estaciones
ORDER BY NombreEstacion;
GO

-- G-03: Distribución de registros por categoría de calidad del aire
-- Verifica la variable objetivo generada por el pipeline Python.
-- Para el dataset de ejemplo, la distribución esperada aproximada es:
--   Moderada  ~73%  (calidad aceptable pero con riesgo para sensibles)
--   Buena     ~19%  (bajo nivel de contaminación)
--   Mala       ~8%  (riesgo para grupos sensibles)
--   Muy mala   <1%  (riesgo alto para la población)
--   Peligrosa   0%  (Quito raramente llega a este nivel)
SELECT
    ISNULL(CategoriaCalidad, 'SIN CATEGORÍA') AS CategoriaCalidad,
    COUNT(*)                                   AS TotalRegistros,
    ROUND(
        COUNT(*) * 100.0 / NULLIF(SUM(COUNT(*)) OVER (), 0),
    2)                                         AS Porcentaje
FROM dbo.MedicionesCalidadAire
GROUP BY CategoriaCalidad
ORDER BY
    CASE CategoriaCalidad
        WHEN N'Buena'       THEN 1
        WHEN N'Moderada'    THEN 2
        WHEN N'Mala'        THEN 3
        WHEN N'Muy mala'    THEN 4
        WHEN N'Peligrosa'   THEN 5
        ELSE 6
    END;
GO

-- G-04: Mediciones por estación con estadísticas de PM2.5
-- Verifica que todas las estaciones tienen datos y que los valores son coherentes.
-- Orden esperado de contaminación descendente: El Camal > Guamani > Cotocollao >
--   Carapungo > Belisario > Los Chillos > Tumbaco
SELECT
    e.NombreEstacion,
    e.Ciudad,
    e.Zona,
    COUNT(m.IdMedicion)         AS TotalMediciones,
    ROUND(AVG(m.PM25), 2)       AS PM25_Promedio,
    ROUND(MIN(m.PM25), 2)       AS PM25_Minimo,
    ROUND(MAX(m.PM25), 2)       AS PM25_Maximo,
    ROUND(STDEV(m.PM25), 2)     AS PM25_DesvEst
FROM dbo.MedicionesCalidadAire m
INNER JOIN dbo.Estaciones e
    ON m.IdEstacion = e.IdEstacion
WHERE m.PM25 IS NOT NULL
GROUP BY e.NombreEstacion, e.Ciudad, e.Zona
ORDER BY PM25_Promedio DESC;
GO

-- G-05: Rango mínimo y máximo de fechas cargadas
-- Verifica el período temporal del dataset cargado.
-- Para el dataset de ejemplo: 2021-01-04 → 2023-06-26 (130 semanas)
SELECT
    'MedicionesCalidadAire'         AS Tabla,
    CONVERT(VARCHAR(10), MIN(Fecha), 23) AS FechaMinima,
    CONVERT(VARCHAR(10), MAX(Fecha), 23) AS FechaMaxima,
    DATEDIFF(DAY, MIN(Fecha), MAX(Fecha)) AS DiasEnPeriodo,
    COUNT(DISTINCT Fecha)           AS FechasDistintas
FROM dbo.MedicionesCalidadAire
UNION ALL
SELECT
    'VariablesMeteorologicas',
    CONVERT(VARCHAR(10), MIN(Fecha), 23),
    CONVERT(VARCHAR(10), MAX(Fecha), 23),
    DATEDIFF(DAY, MIN(Fecha), MAX(Fecha)),
    COUNT(DISTINCT Fecha)
FROM dbo.VariablesMeteorologicas;
GO

-- G-06: Últimas 10 ejecuciones del pipeline Python
-- Verifica la auditoría registrada por sp_IniciarEjecucionProceso
-- y sp_FinalizarEjecucionProceso.
SELECT TOP 10
    IdEjecucion,
    NombreProceso,
    FaseProceso,
    Estado,
    CONVERT(VARCHAR(19), FechaInicio, 120)  AS FechaInicio,
    CONVERT(VARCHAR(19), FechaFin,    120)  AS FechaFin,
    ROUND(DuracionSegundos, 2)              AS DuracionSeg,
    RegistrosProcesados,
    RegistrosInsertados,
    RegistrosError,
    LEFT(ISNULL(Mensaje, ''), 120)          AS Mensaje
FROM dbo.EjecucionesProceso
ORDER BY FechaInicio DESC;
GO

-- G-07: Verificar cobertura meteorológica (JOIN aire + clima)
-- Confirma que las fechas de mediciones tienen datos meteorológicos asociados.
-- Una cobertura del 100% indica que el JOIN funcionará correctamente en el modelo.
SELECT
    COUNT(*)                        AS TotalMediciones,
    SUM(CASE WHEN v.IdClima IS NOT NULL THEN 1 ELSE 0 END)
                                    AS ConDatoClima,
    SUM(CASE WHEN v.IdClima IS NULL     THEN 1 ELSE 0 END)
                                    AS SinDatoClima,
    ROUND(
        SUM(CASE WHEN v.IdClima IS NOT NULL THEN 1.0 ELSE 0.0 END)
        / NULLIF(COUNT(*), 0) * 100,
    2)                              AS PorcentajeCobertura
FROM dbo.MedicionesCalidadAire m
INNER JOIN dbo.Estaciones e
    ON m.IdEstacion = e.IdEstacion
LEFT JOIN dbo.VariablesMeteorologicas v
    ON m.Fecha = v.Fecha AND e.Ciudad = v.Ciudad;
GO

-- G-08: Dataset listo para el modelo predictivo (primeras 5 filas)
-- Esta es la consulta que usará el script de entrenamiento (05_entrenamiento_modelo.py)
-- para leer datos desde SQL Server.
SELECT TOP 5
    m.Fecha,
    e.NombreEstacion    AS Estacion,
    e.Ciudad,
    m.PM25, m.PM10, m.CO, m.NO2, m.O3, m.SO2,
    v.Temperatura,
    v.Humedad,
    v.VelocidadViento,
    v.Precipitacion,
    v.RadiacionSolar,
    m.CategoriaCalidad  AS CategoriaCalidad
FROM dbo.MedicionesCalidadAire m
INNER JOIN dbo.Estaciones e
    ON m.IdEstacion = e.IdEstacion
LEFT JOIN dbo.VariablesMeteorologicas v
    ON m.Fecha = v.Fecha AND e.Ciudad = v.Ciudad
WHERE m.CategoriaCalidad IS NOT NULL
ORDER BY m.Fecha, e.NombreEstacion;
GO

PRINT '========================================================';
PRINT 'Sección G completada.';
PRINT 'Si todos los conteos son correctos, la Fase 3 fue exitosa.';
PRINT 'Siguiente paso: Fase 4 — Análisis exploratorio.';
PRINT '  python scripts/07_visualizaciones.py';
PRINT '========================================================';
GO

-- ============================================================
-- SECCIÓN H: VALIDACIÓN DE PREDICCIONES
-- Ejecutar estas consultas DESPUÉS de correr el script Python
--   python scripts/06_generar_predicciones.py
-- para verificar que las predicciones se almacenaron correctamente.
-- ============================================================

PRINT '=== SECCIÓN H: Validación de predicciones ===';
GO

-- H-01: Total de predicciones almacenadas
-- Resultado esperado: 910 (una por cada registro del dataset de ejemplo)
SELECT COUNT(*) AS TotalPredicciones
FROM dbo.Predicciones;
GO

-- H-02: Distribución de predicciones por categoría predicha
-- Muestra cuántas veces el modelo predijo cada categoría de calidad del aire.
-- Distribución esperada aproximada (dataset ejemplo):
--   Moderada  ~73.6%  Buena  ~18.0%  Mala  ~8.4%
SELECT
    CategoriaPredicha,
    COUNT(*)                                        AS Total,
    ROUND(
        COUNT(*) * 100.0 / NULLIF(SUM(COUNT(*)) OVER (), 0),
    2)                                              AS Porcentaje
FROM dbo.Predicciones
GROUP BY CategoriaPredicha
ORDER BY Total DESC;
GO

-- H-03: Predicciones por estación de monitoreo
-- Verifica que todas las estaciones tienen predicciones.
-- Resultado esperado: 7 estaciones × 130 fechas = 910 predicciones totales.
SELECT
    e.NombreEstacion,
    e.Ciudad,
    COUNT(p.IdPrediccion)                           AS TotalPredicciones,
    ROUND(AVG(p.Probabilidad), 4)                   AS ConfianzaPromedio,
    ROUND(MIN(p.Probabilidad), 4)                   AS ConfianzaMinima,
    ROUND(MAX(p.Probabilidad), 4)                   AS ConfianzaMaxima
FROM dbo.Predicciones p
INNER JOIN dbo.Estaciones e
    ON p.IdEstacion = e.IdEstacion
GROUP BY e.NombreEstacion, e.Ciudad
ORDER BY TotalPredicciones DESC, e.NombreEstacion;
GO

-- H-04: Últimas 20 predicciones generadas (con info de estación)
-- Permite ver el resultado más reciente del modelo.
SELECT TOP 20
    p.FechaPrediccion,
    e.NombreEstacion,
    e.Ciudad,
    p.CategoriaPredicha,
    ROUND(p.ValorPM25Predicho, 4)                   AS PM25Real,
    ROUND(p.Probabilidad, 4)                        AS Confianza,
    p.CategoriaReal,
    CASE
        WHEN p.CategoriaPredicha = p.CategoriaReal THEN N'CORRECTO'
        ELSE N'INCORRECTO'
    END                                             AS Resultado,
    p.ModeloUtilizado,
    CONVERT(VARCHAR(19), p.FechaGeneracion, 120)    AS FechaGeneracion
FROM dbo.Predicciones p
INNER JOIN dbo.Estaciones e
    ON p.IdEstacion = e.IdEstacion
ORDER BY p.FechaGeneracion DESC;
GO

-- H-05: Predicciones por modelo utilizado
-- Verifica qué modelo generó qué cantidad de predicciones.
SELECT
    ModeloUtilizado,
    VersionModelo,
    TipoPrediccion,
    COUNT(*)                                        AS TotalPredicciones,
    ROUND(AVG(Probabilidad), 4)                     AS ConfianzaPromedio,
    MIN(FechaPrediccion)                            AS PrimeraFechaPrediccion,
    MAX(FechaPrediccion)                            AS UltimaFechaPrediccion,
    CONVERT(VARCHAR(19), MIN(FechaGeneracion), 120) AS FechaGeneracionMin,
    CONVERT(VARCHAR(19), MAX(FechaGeneracion), 120) AS FechaGeneracionMax
FROM dbo.Predicciones
GROUP BY ModeloUtilizado, VersionModelo, TipoPrediccion
ORDER BY TotalPredicciones DESC;
GO

-- H-06: Rango de fechas de las predicciones
-- Verifica el período temporal cubierto por las predicciones.
SELECT
    CONVERT(VARCHAR(10), MIN(FechaPrediccion), 23)  AS FechaMinima,
    CONVERT(VARCHAR(10), MAX(FechaPrediccion), 23)  AS FechaMaxima,
    DATEDIFF(DAY, MIN(FechaPrediccion), MAX(FechaPrediccion))
                                                    AS DiasEnPeriodo,
    COUNT(DISTINCT FechaPrediccion)                 AS FechasDistintas,
    COUNT(DISTINCT IdEstacion)                      AS EstacionesDistintas
FROM dbo.Predicciones;
GO

-- H-07: Accuracy de las predicciones respecto a la categoría real
-- Calcula el porcentaje de predicciones correctas en el dataset histórico.
-- NOTA: El accuracy aquí puede diferir del accuracy del test set (20%)
--       porque este calcula sobre el 100% del dataset (incluyendo el train).
SELECT
    COUNT(*)                                        AS TotalConCategoriaReal,
    SUM(CASE WHEN CategoriaPredicha = CategoriaReal THEN 1 ELSE 0 END)
                                                    AS PrediccionesCorrectas,
    ROUND(
        SUM(CASE WHEN CategoriaPredicha = CategoriaReal THEN 1.0 ELSE 0.0 END)
        / NULLIF(COUNT(*), 0),
    4)                                              AS AccuracyTotal
FROM dbo.Predicciones
WHERE CategoriaReal IS NOT NULL;
GO

-- H-08: Comparación detallada predicción vs realidad por categoría
-- Permite identificar qué categorías el modelo predice mejor.
SELECT
    p.CategoriaReal,
    p.CategoriaPredicha,
    COUNT(*)                                        AS Total,
    CASE
        WHEN p.CategoriaPredicha = p.CategoriaReal THEN N'CORRECTO'
        ELSE N'INCORRECTO'
    END                                             AS Resultado
FROM dbo.Predicciones p
WHERE p.CategoriaReal IS NOT NULL
GROUP BY p.CategoriaReal, p.CategoriaPredicha,
    CASE WHEN p.CategoriaPredicha = p.CategoriaReal THEN N'CORRECTO' ELSE N'INCORRECTO' END
ORDER BY p.CategoriaReal, Total DESC;
GO

-- H-09: Últimas 10 ejecuciones del pipeline Python
-- Verifica que el script 06_generar_predicciones.py se registró correctamente.
SELECT TOP 10
    IdEjecucion,
    NombreProceso,
    FaseProceso,
    Estado,
    CONVERT(VARCHAR(19), FechaInicio, 120)          AS FechaInicio,
    ROUND(DuracionSegundos, 2)                      AS DuracionSeg,
    RegistrosProcesados,
    RegistrosInsertados,
    LEFT(ISNULL(Mensaje, ''), 120)                  AS Mensaje
FROM dbo.EjecucionesProceso
ORDER BY FechaInicio DESC;
GO

PRINT '========================================================';
PRINT 'Sección H completada.';
PRINT 'Si las predicciones son correctas, la Fase 6 fue exitosa.';
PRINT 'Siguiente paso: Fase 7 — Notebook académico.';
PRINT '  jupyter notebook';
PRINT '  Abrir: notebooks/01_analisis_predictivo_calidad_aire.ipynb';
PRINT '========================================================';
GO
