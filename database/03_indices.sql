-- ============================================================
-- SIAQ: Sistema Inteligente de Análisis Predictivo de la
--       Calidad del Aire en Quito
-- ============================================================
-- Script  : 03_indices.sql
-- Propósito: Crear índices de rendimiento para optimizar las
--            consultas más frecuentes del sistema SIAQ
-- Motor   : SQL Server 2017 o superior
-- Autor   : SIAQ Project — sql-server-architect
-- Fecha   : 2026-05-05
-- ============================================================
-- ESTRATEGIA DE ÍNDICES:
--   Los índices se diseñan para optimizar:
--   a) Consultas por rango de fechas (análisis temporal)
--   b) Consultas por estación de monitoreo
--   c) Consultas de categoría de calidad del aire
--   d) Joins entre tablas relacionadas
--   e) Consultas del modelo predictivo
-- ============================================================
-- INSTRUCCIÓN DE EJECUCIÓN:
--   Ejecutar después de 02_crear_tablas.sql
--   Requiere que las tablas ya estén creadas.
-- ============================================================

USE SIAQ_CalidadAire;
GO

-- ============================================================
-- ÍNDICES SOBRE MedicionesCalidadAire
-- Tabla más consultada: análisis temporal, por estación y
-- por categoría de calidad del aire.
-- ============================================================

-- IX-01: Índice por Fecha — para consultas de evolución temporal
-- Usado en: promedios diarios, tendencias, gráficos de línea
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.MedicionesCalidadAire')
    AND name = N'IX_Mediciones_Fecha'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Mediciones_Fecha
    ON dbo.MedicionesCalidadAire(Fecha ASC)
    INCLUDE (PM25, PM10, CO, NO2, O3, SO2, CategoriaCalidad);

    PRINT 'Índice IX_Mediciones_Fecha creado.';
END
GO

-- IX-02: Índice compuesto por Estación y Fecha — para análisis por estación
-- Usado en: comparaciones entre estaciones, reportes por ubicación
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.MedicionesCalidadAire')
    AND name = N'IX_Mediciones_Estacion_Fecha'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Mediciones_Estacion_Fecha
    ON dbo.MedicionesCalidadAire(IdEstacion ASC, Fecha ASC)
    INCLUDE (PM25, PM10, CO, NO2, O3, SO2, CategoriaCalidad);

    PRINT 'Índice IX_Mediciones_Estacion_Fecha creado.';
END
GO

-- IX-03: Índice por CategoriaCalidad — para consultas de distribución
-- Usado en: conteo por categoría, filtros del dashboard
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.MedicionesCalidadAire')
    AND name = N'IX_Mediciones_CategoriaCalidad'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Mediciones_CategoriaCalidad
    ON dbo.MedicionesCalidadAire(CategoriaCalidad ASC)
    INCLUDE (Fecha, IdEstacion, PM25);

    PRINT 'Índice IX_Mediciones_CategoriaCalidad creado.';
END
GO

-- IX-04: Índice por PM25 — para análisis de contaminante principal
-- Usado en: umbralización, detección de picos, variable objetivo del modelo
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.MedicionesCalidadAire')
    AND name = N'IX_Mediciones_PM25'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Mediciones_PM25
    ON dbo.MedicionesCalidadAire(PM25 ASC)
    INCLUDE (Fecha, IdEstacion, PM10, CategoriaCalidad);

    PRINT 'Índice IX_Mediciones_PM25 creado.';
END
GO

-- IX-05: Índice por FechaCarga — para auditoría de cargas de datos
-- Usado en: verificar cuándo se insertaron datos, detectar duplicados
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.MedicionesCalidadAire')
    AND name = N'IX_Mediciones_FechaCarga'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Mediciones_FechaCarga
    ON dbo.MedicionesCalidadAire(FechaCarga DESC);

    PRINT 'Índice IX_Mediciones_FechaCarga creado.';
END
GO

-- ============================================================
-- ÍNDICES SOBRE VariablesMeteorologicas
-- Consultas frecuentes: por fecha y ciudad, correlaciones
-- con los datos de calidad del aire.
-- ============================================================

-- IX-06: Índice compuesto por Fecha y Ciudad — columnas del UNIQUE ya creado
-- Refuerza el rendimiento en joins con MedicionesCalidadAire
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.VariablesMeteorologicas')
    AND name = N'IX_Clima_Fecha_Ciudad'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Clima_Fecha_Ciudad
    ON dbo.VariablesMeteorologicas(Fecha ASC, Ciudad ASC)
    INCLUDE (Temperatura, Humedad, VelocidadViento, Precipitacion, RadiacionSolar);

    PRINT 'Índice IX_Clima_Fecha_Ciudad creado.';
END
GO

-- IX-07: Índice por Ciudad — para análisis por ubicación geográfica
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.VariablesMeteorologicas')
    AND name = N'IX_Clima_Ciudad'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Clima_Ciudad
    ON dbo.VariablesMeteorologicas(Ciudad ASC)
    INCLUDE (Fecha, Temperatura, Humedad, Precipitacion);

    PRINT 'Índice IX_Clima_Ciudad creado.';
END
GO

-- ============================================================
-- ÍNDICES SOBRE Predicciones
-- Consultas frecuentes: últimas predicciones, por estación,
-- por período de tiempo.
-- ============================================================

-- IX-08: Índice por FechaPrediccion — para consultas de últimas predicciones
-- Usado en: dashboard, reporte de predicciones recientes
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.Predicciones')
    AND name = N'IX_Predicciones_FechaPrediccion'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Predicciones_FechaPrediccion
    ON dbo.Predicciones(FechaPrediccion DESC)
    INCLUDE (IdEstacion, CategoriaPredicha, ModeloUtilizado, Probabilidad);

    PRINT 'Índice IX_Predicciones_FechaPrediccion creado.';
END
GO

-- IX-09: Índice compuesto por Estación y FechaPrediccion
-- Usado en: historial de predicciones por estación específica
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.Predicciones')
    AND name = N'IX_Predicciones_Estacion_Fecha'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Predicciones_Estacion_Fecha
    ON dbo.Predicciones(IdEstacion ASC, FechaPrediccion DESC)
    INCLUDE (CategoriaPredicha, ModeloUtilizado, Probabilidad);

    PRINT 'Índice IX_Predicciones_Estacion_Fecha creado.';
END
GO

-- IX-10: Índice por FechaGeneracion — para auditoría de predicciones
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.Predicciones')
    AND name = N'IX_Predicciones_FechaGeneracion'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Predicciones_FechaGeneracion
    ON dbo.Predicciones(FechaGeneracion DESC)
    INCLUDE (FechaPrediccion, IdEstacion, CategoriaPredicha);

    PRINT 'Índice IX_Predicciones_FechaGeneracion creado.';
END
GO

-- ============================================================
-- ÍNDICES SOBRE Estaciones
-- Tabla pequeña, pero consultada frecuentemente en JOINs.
-- ============================================================

-- IX-11: Índice por Ciudad — para filtrar estaciones por ciudad
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.Estaciones')
    AND name = N'IX_Estaciones_Ciudad'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Estaciones_Ciudad
    ON dbo.Estaciones(Ciudad ASC)
    INCLUDE (NombreEstacion, Zona, Latitud, Longitud, Activa);

    PRINT 'Índice IX_Estaciones_Ciudad creado.';
END
GO

-- IX-12: Índice por NombreEstacion — para búsquedas por nombre exacto
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.Estaciones')
    AND name = N'IX_Estaciones_Nombre'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Estaciones_Nombre
    ON dbo.Estaciones(NombreEstacion ASC)
    INCLUDE (Ciudad, Zona, Activa);

    PRINT 'Índice IX_Estaciones_Nombre creado.';
END
GO

-- ============================================================
-- ÍNDICES SOBRE MetricasModelo
-- Tabla pequeña pero importante para el pipeline de ML.
-- ============================================================

-- IX-13: Índice por Modelo y EsModeloActivo — para obtener el modelo vigente
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.MetricasModelo')
    AND name = N'IX_Metricas_Modelo_Activo'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Metricas_Modelo_Activo
    ON dbo.MetricasModelo(EsModeloActivo DESC, Modelo ASC)
    INCLUDE (Accuracy, F1Score, FechaEntrenamiento);

    PRINT 'Índice IX_Metricas_Modelo_Activo creado.';
END
GO

-- IX-14: Índice por FechaEntrenamiento — para historial de entrenamientos
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.MetricasModelo')
    AND name = N'IX_Metricas_FechaEntrenamiento'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Metricas_FechaEntrenamiento
    ON dbo.MetricasModelo(FechaEntrenamiento DESC)
    INCLUDE (Modelo, Accuracy, F1Score, EsModeloActivo);

    PRINT 'Índice IX_Metricas_FechaEntrenamiento creado.';
END
GO

-- ============================================================
-- ÍNDICES SOBRE EjecucionesProceso
-- Para auditoría y monitoreo del pipeline.
-- ============================================================

-- IX-15: Índice por Estado y FechaInicio — para monitoreo de procesos activos
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.EjecucionesProceso')
    AND name = N'IX_Ejecuciones_Estado_Fecha'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Ejecuciones_Estado_Fecha
    ON dbo.EjecucionesProceso(Estado ASC, FechaInicio DESC)
    INCLUDE (NombreProceso, FaseProceso, DuracionSegundos, RegistrosProcesados);

    PRINT 'Índice IX_Ejecuciones_Estado_Fecha creado.';
END
GO

-- IX-16: Índice por NombreProceso — para historial de un proceso específico
IF NOT EXISTS (
    SELECT 1 FROM sys.indexes
    WHERE object_id = OBJECT_ID(N'dbo.EjecucionesProceso')
    AND name = N'IX_Ejecuciones_NombreProceso'
)
BEGIN
    CREATE NONCLUSTERED INDEX IX_Ejecuciones_NombreProceso
    ON dbo.EjecucionesProceso(NombreProceso ASC, FechaInicio DESC)
    INCLUDE (Estado, RegistrosProcesados, DuracionSegundos);

    PRINT 'Índice IX_Ejecuciones_NombreProceso creado.';
END
GO

-- ============================================================
-- VERIFICACIÓN: Listar todos los índices creados
-- ============================================================

SELECT
    t.name                  AS Tabla,
    i.name                  AS Indice,
    i.type_desc             AS TipoIndice,
    i.is_unique             AS EsUnico,
    c.name                  AS ColumnaLlave
FROM sys.indexes i
INNER JOIN sys.tables t
    ON i.object_id = t.object_id
INNER JOIN sys.index_columns ic
    ON i.object_id = ic.object_id
    AND i.index_id = ic.index_id
    AND ic.is_included_column = 0     -- Solo columnas llave, no INCLUDE
INNER JOIN sys.columns c
    ON ic.object_id = c.object_id
    AND ic.column_id = c.column_id
WHERE t.type = N'U'
    AND i.type > 0                    -- Excluir heap (sin índice)
    AND i.is_primary_key = 0          -- Excluir PK (ya documentado en tablas)
ORDER BY t.name, i.name, ic.key_ordinal;
GO

PRINT '========================================================';
PRINT 'Script 03 completado: 16 índices creados correctamente.';
PRINT 'Siguiente paso: Ejecutar 04_procedimientos.sql';
PRINT '========================================================';
GO
