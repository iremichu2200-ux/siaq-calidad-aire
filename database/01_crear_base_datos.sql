-- ============================================================
-- SIAQ: Sistema Inteligente de Análisis Predictivo de la
--       Calidad del Aire en Quito
-- ============================================================
-- Script  : 01_crear_base_datos.sql
-- Propósito: Crear la base de datos SIAQ_CalidadAire en SQL Server
-- Motor   : SQL Server 2017 o superior
-- Autor   : SIAQ Project — sql-server-architect
-- Fecha   : 2026-05-05
-- ============================================================
-- INSTRUCCIÓN DE EJECUCIÓN:
--   Ejecutar este script conectado a la instancia SQL Server
--   con permisos de CREATE DATABASE (rol sysadmin o dbcreator).
--   Ejecutar en SSMS o con sqlcmd antes que cualquier otro script.
-- ============================================================

-- ============================================================
-- SECCIÓN 1: Crear la base de datos con verificación previa
-- ============================================================

-- Verificar si la base de datos ya existe antes de crearla
-- Esto evita errores si el script se ejecuta más de una vez
IF NOT EXISTS (
    SELECT name
    FROM sys.databases
    WHERE name = N'SIAQ_CalidadAire'
)
BEGIN
    CREATE DATABASE SIAQ_CalidadAire
    COLLATE Modern_Spanish_CI_AS;    -- Collation con soporte completo para español

    PRINT 'Base de datos SIAQ_CalidadAire creada correctamente.';
END
ELSE
BEGIN
    PRINT 'La base de datos SIAQ_CalidadAire ya existe. No se realizaron cambios.';
END
GO

-- ============================================================
-- SECCIÓN 2: Seleccionar la base de datos como contexto activo
-- ============================================================

USE SIAQ_CalidadAire;
GO

-- ============================================================
-- SECCIÓN 3: Verificar la versión de SQL Server instalada
-- ============================================================

SELECT
    @@SERVERNAME                        AS ServidorSQL,
    @@VERSION                           AS VersionSQL,
    DB_NAME()                           AS BaseDatosActiva,
    DATABASEPROPERTYEX(
        DB_NAME(), 'Collation')         AS Collation,
    SYSDATETIME()                       AS FechaHoraServidor;
GO

-- ============================================================
-- SECCIÓN 4: Verificar que la base de datos está lista
-- ============================================================

-- Esta consulta debe retornar una fila con la BD en estado ONLINE
SELECT
    name            AS NombreBaseDatos,
    state_desc      AS Estado,
    collation_name  AS Collation,
    create_date     AS FechaCreacion,
    recovery_model_desc AS ModeloRecuperacion
FROM sys.databases
WHERE name = N'SIAQ_CalidadAire';
GO

PRINT '========================================================';
PRINT 'Script 01 completado: Base de datos SIAQ_CalidadAire lista.';
PRINT 'Siguiente paso: Ejecutar 02_crear_tablas.sql';
PRINT '========================================================';
GO
