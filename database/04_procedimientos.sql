-- ============================================================
-- SIAQ: Sistema Inteligente de Análisis Predictivo de la
--       Calidad del Aire en Quito
-- ============================================================
-- Script  : 04_procedimientos.sql
-- Propósito: Stored procedures para operaciones del pipeline
--            Python y consultas del sistema SIAQ
-- Motor   : SQL Server 2017 o superior
-- Autor   : SIAQ Project — sql-server-architect
-- Fecha   : 2026-05-05
-- ============================================================
-- PROCEDIMIENTOS:
--   sp_InsertarEstacion               — Insertar o actualizar estación
--   sp_InsertarMedicionCalidadAire    — Insertar medición con validación
--   sp_InsertarVariableMeteorologica  — Insertar clima con UPSERT
--   sp_RegistrarMetricaModelo         — Registrar métricas de modelo ML
--   sp_RegistrarPrediccion            — Registrar predicción individual
--   sp_IniciarEjecucionProceso        — Registrar inicio del pipeline
--   sp_FinalizarEjecucionProceso      — Actualizar estado final
--   sp_ObtenerResumenCalidadAire      — Resumen analítico del sistema
--   sp_ObtenerUltimasPredicciones     — Consulta de predicciones recientes
--   sp_ActivarModelo                  — Marcar modelo como activo
-- ============================================================
-- INSTRUCCIÓN DE EJECUCIÓN:
--   Ejecutar después de 03_indices.sql
-- ============================================================

USE SIAQ_CalidadAire;
GO

-- ============================================================
-- SP-01: sp_InsertarEstacion
-- Inserta una estación nueva o actualiza sus datos si ya
-- existe (identificada por NombreEstacion + Ciudad).
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_InsertarEstacion
    @NombreEstacion     NVARCHAR(150),
    @Ciudad             NVARCHAR(100),
    @Zona               NVARCHAR(100)   = NULL,
    @Latitud            DECIMAL(10,6)   = NULL,
    @Longitud           DECIMAL(10,6)   = NULL,
    @AltitudMsnm        DECIMAL(8,2)    = NULL,
    @FuenteDatos        NVARCHAR(100)   = NULL,
    @Activa             BIT             = 1
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        DECLARE @IdExistente INT;

        -- Verificar si la estación ya existe
        SELECT @IdExistente = IdEstacion
        FROM dbo.Estaciones
        WHERE NombreEstacion = @NombreEstacion
          AND Ciudad = @Ciudad;

        IF @IdExistente IS NULL
        BEGIN
            -- Insertar nueva estación
            INSERT INTO dbo.Estaciones (
                NombreEstacion, Ciudad, Zona,
                Latitud, Longitud, AltitudMsnm,
                FuenteDatos, Activa
            )
            VALUES (
                @NombreEstacion, @Ciudad, @Zona,
                @Latitud, @Longitud, @AltitudMsnm,
                @FuenteDatos, @Activa
            );

            SELECT
                SCOPE_IDENTITY()        AS IdEstacion,
                N'INSERTADA'            AS Accion,
                @NombreEstacion         AS NombreEstacion;
        END
        ELSE
        BEGIN
            -- Actualizar estación existente con nuevos datos si se proporcionaron
            UPDATE dbo.Estaciones
            SET
                Zona            = ISNULL(@Zona, Zona),
                Latitud         = ISNULL(@Latitud, Latitud),
                Longitud        = ISNULL(@Longitud, Longitud),
                AltitudMsnm     = ISNULL(@AltitudMsnm, AltitudMsnm),
                FuenteDatos     = ISNULL(@FuenteDatos, FuenteDatos),
                Activa          = @Activa
            WHERE IdEstacion = @IdExistente;

            SELECT
                @IdExistente            AS IdEstacion,
                N'ACTUALIZADA'          AS Accion,
                @NombreEstacion         AS NombreEstacion;
        END

    END TRY
    BEGIN CATCH
        SELECT
            -1                          AS IdEstacion,
            N'ERROR'                    AS Accion,
            ERROR_NUMBER()              AS NumeroError,
            ERROR_MESSAGE()             AS MensajeError,
            ERROR_LINE()                AS LineaError,
            ERROR_PROCEDURE()           AS Procedimiento;
    END CATCH
END;
GO

-- ============================================================
-- SP-02: sp_InsertarMedicionCalidadAire
-- Inserta una medición de calidad del aire validando que la
-- estación existe y que la categoría es válida.
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_InsertarMedicionCalidadAire
    @Fecha              DATE,
    @IdEstacion         INT,
    @PM25               DECIMAL(10,4)   = NULL,
    @PM10               DECIMAL(10,4)   = NULL,
    @CO                 DECIMAL(10,4)   = NULL,
    @NO2                DECIMAL(10,4)   = NULL,
    @O3                 DECIMAL(10,4)   = NULL,
    @SO2                DECIMAL(10,4)   = NULL,
    @CategoriaCalidad   NVARCHAR(50)    = NULL,
    @IndiceICA          DECIMAL(8,2)    = NULL,
    @FuenteDatos        NVARCHAR(100)   = NULL
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        -- Validar que la estación existe
        IF NOT EXISTS (
            SELECT 1 FROM dbo.Estaciones
            WHERE IdEstacion = @IdEstacion
        )
        BEGIN
            RAISERROR(
                N'La estación con IdEstacion = %d no existe en la tabla Estaciones.',
                16, 1, @IdEstacion
            );
            RETURN;
        END

        -- Validar categoría si se proporcionó
        IF @CategoriaCalidad IS NOT NULL
           AND @CategoriaCalidad NOT IN (
               N'Buena', N'Moderada', N'Mala', N'Muy mala', N'Peligrosa'
           )
        BEGIN
            RAISERROR(
                N'Categoría de calidad no válida: "%s". Use: Buena, Moderada, Mala, Muy mala, Peligrosa.',
                16, 1, @CategoriaCalidad
            );
            RETURN;
        END

        -- Si no se provee categoría pero sí PM25, calcularla automáticamente
        IF @CategoriaCalidad IS NULL AND @PM25 IS NOT NULL
        BEGIN
            SET @CategoriaCalidad =
                CASE
                    WHEN @PM25 <= 12.0   THEN N'Buena'
                    WHEN @PM25 <= 35.4   THEN N'Moderada'
                    WHEN @PM25 <= 55.4   THEN N'Mala'
                    WHEN @PM25 <= 150.4  THEN N'Muy mala'
                    ELSE                      N'Peligrosa'
                END;
        END

        INSERT INTO dbo.MedicionesCalidadAire (
            Fecha, IdEstacion, PM25, PM10, CO, NO2, O3, SO2,
            CategoriaCalidad, IndiceICA, FuenteDatos
        )
        VALUES (
            @Fecha, @IdEstacion, @PM25, @PM10, @CO, @NO2, @O3, @SO2,
            @CategoriaCalidad, @IndiceICA, @FuenteDatos
        );

        SELECT
            SCOPE_IDENTITY()    AS IdMedicion,
            @Fecha              AS Fecha,
            @IdEstacion         AS IdEstacion,
            @CategoriaCalidad   AS CategoriaCalidadAsignada;

    END TRY
    BEGIN CATCH
        SELECT
            -1                  AS IdMedicion,
            ERROR_NUMBER()      AS NumeroError,
            ERROR_MESSAGE()     AS MensajeError,
            ERROR_LINE()        AS LineaError,
            ERROR_PROCEDURE()   AS Procedimiento;
    END CATCH
END;
GO

-- ============================================================
-- SP-03: sp_InsertarVariableMeteorologica
-- Inserta datos meteorológicos con lógica UPSERT:
-- si ya existe un registro para la misma fecha y ciudad,
-- actualiza los valores; si no, inserta uno nuevo.
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_InsertarVariableMeteorologica
    @Fecha              DATE,
    @Ciudad             NVARCHAR(100),
    @Temperatura        DECIMAL(10,4)   = NULL,
    @TemperaturaMax     DECIMAL(10,4)   = NULL,
    @TemperaturaMin     DECIMAL(10,4)   = NULL,
    @Humedad            DECIMAL(10,4)   = NULL,
    @VelocidadViento    DECIMAL(10,4)   = NULL,
    @DireccionViento    DECIMAL(8,2)    = NULL,
    @Precipitacion      DECIMAL(10,4)   = NULL,
    @RadiacionSolar     DECIMAL(10,4)   = NULL,
    @PresionAtmosferica DECIMAL(10,4)   = NULL,
    @FuenteDatos        NVARCHAR(100)   = NULL
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        -- MERGE (UPSERT): actualiza si existe, inserta si no
        MERGE dbo.VariablesMeteorologicas AS destino
        USING (
            SELECT @Fecha AS Fecha, @Ciudad AS Ciudad
        ) AS origen
        ON (destino.Fecha = origen.Fecha AND destino.Ciudad = origen.Ciudad)

        WHEN MATCHED THEN
            UPDATE SET
                Temperatura         = ISNULL(@Temperatura, destino.Temperatura),
                TemperaturaMax      = ISNULL(@TemperaturaMax, destino.TemperaturaMax),
                TemperaturaMin      = ISNULL(@TemperaturaMin, destino.TemperaturaMin),
                Humedad             = ISNULL(@Humedad, destino.Humedad),
                VelocidadViento     = ISNULL(@VelocidadViento, destino.VelocidadViento),
                DireccionViento     = ISNULL(@DireccionViento, destino.DireccionViento),
                Precipitacion       = ISNULL(@Precipitacion, destino.Precipitacion),
                RadiacionSolar      = ISNULL(@RadiacionSolar, destino.RadiacionSolar),
                PresionAtmosferica  = ISNULL(@PresionAtmosferica, destino.PresionAtmosferica),
                FuenteDatos         = ISNULL(@FuenteDatos, destino.FuenteDatos),
                FechaCarga          = SYSDATETIME()

        WHEN NOT MATCHED THEN
            INSERT (
                Fecha, Ciudad, Temperatura, TemperaturaMax, TemperaturaMin,
                Humedad, VelocidadViento, DireccionViento, Precipitacion,
                RadiacionSolar, PresionAtmosferica, FuenteDatos
            )
            VALUES (
                @Fecha, @Ciudad, @Temperatura, @TemperaturaMax, @TemperaturaMin,
                @Humedad, @VelocidadViento, @DireccionViento, @Precipitacion,
                @RadiacionSolar, @PresionAtmosferica, @FuenteDatos
            );

        SELECT
            @@ROWCOUNT          AS FilasAfectadas,
            @Fecha              AS Fecha,
            @Ciudad             AS Ciudad;

    END TRY
    BEGIN CATCH
        SELECT
            0                   AS FilasAfectadas,
            ERROR_NUMBER()      AS NumeroError,
            ERROR_MESSAGE()     AS MensajeError,
            ERROR_LINE()        AS LineaError;
    END CATCH
END;
GO

-- ============================================================
-- SP-04: sp_RegistrarMetricaModelo
-- Registra las métricas de evaluación de un modelo de ML.
-- Si se indica @ActivarModelo = 1, desactiva los demás y
-- activa este como el modelo vigente.
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_RegistrarMetricaModelo
    @Modelo                 NVARCHAR(100),
    @VersionModelo          NVARCHAR(50)    = NULL,
    @Accuracy               DECIMAL(10,4)   = NULL,
    @PrecisionScore         DECIMAL(10,4)   = NULL,
    @Recall                 DECIMAL(10,4)   = NULL,
    @F1Score                DECIMAL(10,4)   = NULL,
    @TotalRegistrosTrain    INT             = NULL,
    @TotalRegistrosTest     INT             = NULL,
    @PorcentajeTest         DECIMAL(5,2)    = NULL,
    @FeaturesUsadas         NVARCHAR(MAX)   = NULL,
    @Hiperparametros        NVARCHAR(MAX)   = NULL,
    @RutaArchivoModelo      NVARCHAR(500)   = NULL,
    @Observacion            NVARCHAR(MAX)   = NULL,
    @ActivarModelo          BIT             = 0
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        DECLARE @NuevoIdMetrica INT;

        -- Si se activa este modelo, desactivar los anteriores del mismo tipo
        IF @ActivarModelo = 1
        BEGIN
            UPDATE dbo.MetricasModelo
            SET EsModeloActivo = 0
            WHERE Modelo = @Modelo;
        END

        INSERT INTO dbo.MetricasModelo (
            Modelo, VersionModelo, Accuracy, PrecisionScore, Recall, F1Score,
            TotalRegistrosTrain, TotalRegistrosTest, PorcentajeTest,
            FeaturesUsadas, Hiperparametros, RutaArchivoModelo,
            Observacion, EsModeloActivo
        )
        VALUES (
            @Modelo, @VersionModelo, @Accuracy, @PrecisionScore, @Recall, @F1Score,
            @TotalRegistrosTrain, @TotalRegistrosTest, @PorcentajeTest,
            @FeaturesUsadas, @Hiperparametros, @RutaArchivoModelo,
            @Observacion, @ActivarModelo
        );

        SET @NuevoIdMetrica = SCOPE_IDENTITY();

        SELECT
            @NuevoIdMetrica     AS IdMetrica,
            @Modelo             AS Modelo,
            @Accuracy           AS Accuracy,
            @F1Score            AS F1Score,
            @ActivarModelo      AS ModeloActivado;

    END TRY
    BEGIN CATCH
        SELECT
            -1                  AS IdMetrica,
            ERROR_NUMBER()      AS NumeroError,
            ERROR_MESSAGE()     AS MensajeError,
            ERROR_LINE()        AS LineaError;
    END CATCH
END;
GO

-- ============================================================
-- SP-05: sp_RegistrarPrediccion
-- Registra una predicción individual de calidad del aire.
-- Usado por el script 06_generar_predicciones.py.
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_RegistrarPrediccion
    @FechaPrediccion    DATE,
    @IdEstacion         INT,
    @CategoriaPredicha  NVARCHAR(50),
    @ValorPM25Predicho  DECIMAL(10,4)   = NULL,
    @Probabilidad       DECIMAL(6,4)    = NULL,
    @ModeloUtilizado    NVARCHAR(100),
    @VersionModelo      NVARCHAR(50)    = NULL,
    @IdMetrica          INT             = NULL,
    @TipoPrediccion     NVARCHAR(50)    = N'batch'
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        -- Validar que la categoría sea válida
        IF @CategoriaPredicha NOT IN (
            N'Buena', N'Moderada', N'Mala', N'Muy mala', N'Peligrosa'
        )
        BEGIN
            RAISERROR(
                N'Categoría predicha no válida: "%s".',
                16, 1, @CategoriaPredicha
            );
            RETURN;
        END

        -- Validar que la estación existe
        IF NOT EXISTS (
            SELECT 1 FROM dbo.Estaciones WHERE IdEstacion = @IdEstacion
        )
        BEGIN
            RAISERROR(
                N'La estación %d no existe.',
                16, 1, @IdEstacion
            );
            RETURN;
        END

        INSERT INTO dbo.Predicciones (
            FechaPrediccion, IdEstacion, CategoriaPredicha,
            ValorPM25Predicho, Probabilidad, ModeloUtilizado,
            VersionModelo, IdMetrica, TipoPrediccion
        )
        VALUES (
            @FechaPrediccion, @IdEstacion, @CategoriaPredicha,
            @ValorPM25Predicho, @Probabilidad, @ModeloUtilizado,
            @VersionModelo, @IdMetrica, @TipoPrediccion
        );

        SELECT
            SCOPE_IDENTITY()        AS IdPrediccionGenerada,
            @FechaPrediccion        AS FechaPrediccion,
            @CategoriaPredicha      AS CategoriaPredicha,
            @ModeloUtilizado        AS ModeloUtilizado;

    END TRY
    BEGIN CATCH
        SELECT
            -1                      AS IdPrediccionGenerada,
            ERROR_NUMBER()          AS NumeroError,
            ERROR_MESSAGE()         AS MensajeError,
            ERROR_LINE()            AS LineaError;
    END CATCH
END;
GO

-- ============================================================
-- SP-06: sp_IniciarEjecucionProceso
-- Registra el inicio de una ejecución del pipeline Python.
-- Retorna el IdEjecucion para que el script Python lo use
-- al llamar sp_FinalizarEjecucionProceso.
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_IniciarEjecucionProceso
    @NombreProceso      NVARCHAR(200),
    @FaseProceso        NVARCHAR(50)    = NULL,
    @VersionScript      NVARCHAR(50)    = NULL,
    @ParametrosEntrada  NVARCHAR(MAX)   = NULL
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        INSERT INTO dbo.EjecucionesProceso (
            NombreProceso, FaseProceso, Estado,
            VersionScript, ParametrosEntrada
        )
        VALUES (
            @NombreProceso, @FaseProceso, N'En progreso',
            @VersionScript, @ParametrosEntrada
        );

        -- Retornar el ID para que el script Python lo almacene
        SELECT
            SCOPE_IDENTITY()    AS IdEjecucion,
            @NombreProceso      AS NombreProceso,
            SYSDATETIME()       AS FechaInicio;

    END TRY
    BEGIN CATCH
        SELECT
            -1                  AS IdEjecucion,
            ERROR_NUMBER()      AS NumeroError,
            ERROR_MESSAGE()     AS MensajeError;
    END CATCH
END;
GO

-- ============================================================
-- SP-07: sp_FinalizarEjecucionProceso
-- Actualiza el estado final de una ejecución del pipeline.
-- Se llama al final de cada script Python con el IdEjecucion
-- obtenido de sp_IniciarEjecucionProceso.
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_FinalizarEjecucionProceso
    @IdEjecucion            INT,
    @Estado                 NVARCHAR(50),       -- Completado | Error | Cancelado
    @RegistrosProcesados    INT             = NULL,
    @RegistrosInsertados    INT             = NULL,
    @RegistrosError         INT             = NULL,
    @Mensaje                NVARCHAR(MAX)   = NULL,
    @DetalleError           NVARCHAR(MAX)   = NULL
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        DECLARE @FechaFinCalculada DATETIME2 = SYSDATETIME();
        DECLARE @FechaInicioOriginal DATETIME2;

        -- Obtener la fecha de inicio para calcular duración
        SELECT @FechaInicioOriginal = FechaInicio
        FROM dbo.EjecucionesProceso
        WHERE IdEjecucion = @IdEjecucion;

        IF @FechaInicioOriginal IS NULL
        BEGIN
            RAISERROR(N'No existe una ejecución con IdEjecucion = %d.', 16, 1, @IdEjecucion);
            RETURN;
        END

        UPDATE dbo.EjecucionesProceso
        SET
            Estado                  = @Estado,
            FechaFin                = @FechaFinCalculada,
            -- Calcular duración en segundos con decimales
            DuracionSegundos        = DATEDIFF(MILLISECOND, @FechaInicioOriginal, @FechaFinCalculada) / 1000.0,
            RegistrosProcesados     = @RegistrosProcesados,
            RegistrosInsertados     = @RegistrosInsertados,
            RegistrosError          = @RegistrosError,
            Mensaje                 = @Mensaje,
            DetalleError            = @DetalleError
        WHERE IdEjecucion = @IdEjecucion;

        SELECT
            @IdEjecucion            AS IdEjecucion,
            @Estado                 AS Estado,
            @FechaFinCalculada      AS FechaFin,
            DATEDIFF(
                MILLISECOND,
                @FechaInicioOriginal,
                @FechaFinCalculada
            ) / 1000.0              AS DuracionSegundos;

    END TRY
    BEGIN CATCH
        SELECT
            @IdEjecucion            AS IdEjecucion,
            N'ERROR_SP'             AS Estado,
            ERROR_NUMBER()          AS NumeroError,
            ERROR_MESSAGE()         AS MensajeError,
            ERROR_LINE()            AS LineaError;
    END CATCH
END;
GO

-- ============================================================
-- SP-08: sp_ObtenerResumenCalidadAire
-- Retorna un resumen analítico consolidado del sistema:
-- promedios por estación, distribución de categorías y
-- período cubierto por los datos.
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_ObtenerResumenCalidadAire
    @FechaDesde     DATE = NULL,    -- Filtro opcional de fecha inicio
    @FechaHasta     DATE = NULL,    -- Filtro opcional de fecha fin
    @Ciudad         NVARCHAR(100) = NULL   -- Filtro opcional por ciudad
AS
BEGIN
    SET NOCOUNT ON;

    -- Si no se especifican fechas, usar el rango completo de datos
    IF @FechaDesde IS NULL
        SELECT @FechaDesde = MIN(Fecha) FROM dbo.MedicionesCalidadAire;
    IF @FechaHasta IS NULL
        SELECT @FechaHasta = MAX(Fecha) FROM dbo.MedicionesCalidadAire;

    -- Resumen por estación
    SELECT
        e.NombreEstacion,
        e.Ciudad,
        e.Zona,
        COUNT(m.IdMedicion)             AS TotalMediciones,
        MIN(m.Fecha)                    AS FechaPrimera,
        MAX(m.Fecha)                    AS FechaUltima,
        ROUND(AVG(m.PM25), 4)           AS PromedioPM25,
        ROUND(MAX(m.PM25), 4)           AS MaxPM25,
        ROUND(MIN(m.PM25), 4)           AS MinPM25,
        ROUND(AVG(m.PM10), 4)           AS PromedioPM10,
        ROUND(AVG(m.Temperatura), 4)
            AS PromedioTemperatura      -- Requiere JOIN con VariablesMeteorologicas si se quiere
    FROM dbo.MedicionesCalidadAire m
    INNER JOIN dbo.Estaciones e
        ON m.IdEstacion = e.IdEstacion
    WHERE m.Fecha BETWEEN @FechaDesde AND @FechaHasta
      AND (@Ciudad IS NULL OR e.Ciudad = @Ciudad)
    GROUP BY e.NombreEstacion, e.Ciudad, e.Zona
    ORDER BY PromedioPM25 DESC;

    -- Distribución de categorías de calidad del aire
    SELECT
        CategoriaCalidad,
        COUNT(*)                        AS TotalRegistros,
        ROUND(
            COUNT(*) * 100.0 /
            NULLIF(SUM(COUNT(*)) OVER (), 0),
        2)                              AS PorcentajeDel100
    FROM dbo.MedicionesCalidadAire
    WHERE Fecha BETWEEN @FechaDesde AND @FechaHasta
      AND CategoriaCalidad IS NOT NULL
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

END;
GO

-- ============================================================
-- SP-09: sp_ObtenerUltimasPredicciones
-- Retorna las N predicciones más recientes con información
-- de la estación y las métricas del modelo utilizado.
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_ObtenerUltimasPredicciones
    @TopN           INT             = 20,
    @IdEstacion     INT             = NULL,
    @Modelo         NVARCHAR(100)   = NULL
AS
BEGIN
    SET NOCOUNT ON;

    SELECT TOP (@TopN)
        p.IdPrediccion,
        p.FechaPrediccion,
        e.NombreEstacion,
        e.Ciudad,
        p.CategoriaPredicha,
        p.ValorPM25Predicho,
        p.Probabilidad,
        p.ModeloUtilizado,
        p.VersionModelo,
        p.TipoPrediccion,
        p.Validada,
        p.CategoriaReal,
        p.FechaGeneracion,
        -- Accuracy del modelo asociado (si existe)
        mm.Accuracy             AS AccuracyModelo,
        mm.F1Score              AS F1ScoreModelo
    FROM dbo.Predicciones p
    INNER JOIN dbo.Estaciones e
        ON p.IdEstacion = e.IdEstacion
    LEFT JOIN dbo.MetricasModelo mm
        ON p.IdMetrica = mm.IdMetrica
    WHERE (@IdEstacion IS NULL OR p.IdEstacion = @IdEstacion)
      AND (@Modelo IS NULL OR p.ModeloUtilizado = @Modelo)
    ORDER BY p.FechaGeneracion DESC;

END;
GO

-- ============================================================
-- SP-10: sp_ActivarModelo
-- Marca un modelo específico como activo/en producción,
-- desactivando todos los demás modelos del mismo tipo.
-- ============================================================

CREATE OR ALTER PROCEDURE dbo.sp_ActivarModelo
    @IdMetrica  INT
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        DECLARE @NombreModelo NVARCHAR(100);

        -- Obtener el nombre del modelo para desactivar los demás del mismo tipo
        SELECT @NombreModelo = Modelo
        FROM dbo.MetricasModelo
        WHERE IdMetrica = @IdMetrica;

        IF @NombreModelo IS NULL
        BEGIN
            RAISERROR(N'No existe una métrica con IdMetrica = %d.', 16, 1, @IdMetrica);
            RETURN;
        END

        -- Desactivar todos los modelos del mismo tipo
        UPDATE dbo.MetricasModelo
        SET EsModeloActivo = 0
        WHERE Modelo = @NombreModelo;

        -- Activar el modelo especificado
        UPDATE dbo.MetricasModelo
        SET EsModeloActivo = 1
        WHERE IdMetrica = @IdMetrica;

        SELECT
            @IdMetrica      AS IdMetrica,
            @NombreModelo   AS Modelo,
            1               AS EsModeloActivo,
            N'Modelo activado correctamente.' AS Mensaje;

    END TRY
    BEGIN CATCH
        SELECT
            @IdMetrica      AS IdMetrica,
            ERROR_NUMBER()  AS NumeroError,
            ERROR_MESSAGE() AS MensajeError,
            ERROR_LINE()    AS LineaError;
    END CATCH
END;
GO

-- ============================================================
-- VERIFICACIÓN: Listar todos los procedimientos creados
-- ============================================================

SELECT
    name            AS NombreProcedimiento,
    create_date     AS FechaCreacion,
    modify_date     AS FechaModificacion,
    type_desc       AS TipoObjeto
FROM sys.objects
WHERE type = N'P'          -- Solo procedimientos almacenados
  AND is_ms_shipped = 0    -- Solo objetos de usuario
ORDER BY name;
GO

PRINT '========================================================';
PRINT 'Script 04 completado: 10 procedimientos creados.';
PRINT 'Procedimientos disponibles:';
PRINT '  sp_InsertarEstacion';
PRINT '  sp_InsertarMedicionCalidadAire';
PRINT '  sp_InsertarVariableMeteorologica';
PRINT '  sp_RegistrarMetricaModelo';
PRINT '  sp_RegistrarPrediccion';
PRINT '  sp_IniciarEjecucionProceso';
PRINT '  sp_FinalizarEjecucionProceso';
PRINT '  sp_ObtenerResumenCalidadAire';
PRINT '  sp_ObtenerUltimasPredicciones';
PRINT '  sp_ActivarModelo';
PRINT 'Siguiente paso: Ejecutar 05_consultas_validacion.sql';
PRINT '========================================================';
GO
