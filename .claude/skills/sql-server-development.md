# Skill: SQL Server Development — SIAQ

## Propósito
Guía operativa para crear y mantener scripts T-SQL en SQL Server para el proyecto SIAQ. Aplica buenas prácticas, tipos de datos recomendados, convenciones de nomenclatura y patrones de diseño para bases de datos ambientales.

## Cuándo usar esta skill
- Al crear o modificar scripts en la carpeta `database/`.
- Al diseñar nuevas tablas o alterar existentes.
- Al crear procedimientos almacenados.
- Al crear índices o consultas de validación.
- Al revisar código T-SQL existente.

---

## Pasos

### 1. Crear la base de datos

```sql
IF NOT EXISTS (SELECT name FROM sys.databases WHERE name = 'SIAQ_CalidadAire')
BEGIN
    CREATE DATABASE SIAQ_CalidadAire;
END
GO

USE SIAQ_CalidadAire;
GO
```

### 2. Crear tablas con buenas prácticas

```sql
CREATE TABLE NombreTabla (
    IdNombre INT IDENTITY(1,1) NOT NULL,
    CampoTexto NVARCHAR(150) NOT NULL,
    CampoNumerico DECIMAL(10,4) NULL,
    CampoFecha DATETIME2 NOT NULL DEFAULT SYSDATETIME(),
    CONSTRAINT PK_NombreTabla PRIMARY KEY (IdNombre)
);
GO
```

**Tipos de datos recomendados para SIAQ:**

| Dato | Tipo recomendado |
|---|---|
| Fechas | `DATETIME2` (mayor precisión que `DATETIME`) |
| Texto corto/medio | `NVARCHAR(n)` |
| Texto largo | `NVARCHAR(MAX)` |
| Contaminantes (PM2.5, CO) | `DECIMAL(10,4)` |
| Coordenadas | `DECIMAL(10,6)` |
| IDs de referencia | `INT` o `BIGINT` |
| IDs propios | `INT IDENTITY(1,1)` o `BIGINT IDENTITY(1,1)` |
| Booleanos | `BIT` |

### 3. Definir llaves foráneas con nombre explícito

```sql
ALTER TABLE MedicionesCalidadAire
ADD CONSTRAINT FK_Mediciones_Estaciones
    FOREIGN KEY (IdEstacion)
    REFERENCES Estaciones(IdEstacion);
GO
```

O directamente en la definición de tabla:

```sql
CONSTRAINT FK_Mediciones_Estaciones
    FOREIGN KEY (IdEstacion) REFERENCES Estaciones(IdEstacion)
```

### 4. Crear índices en columnas de consulta frecuente

```sql
-- Índice simple
CREATE INDEX IX_Mediciones_Fecha
ON MedicionesCalidadAire(Fecha);
GO

-- Índice compuesto
CREATE INDEX IX_Mediciones_Estacion_Fecha
ON MedicionesCalidadAire(IdEstacion, Fecha);
GO
```

**Columnas candidatas a índice en SIAQ:**
- `Fecha` en `MedicionesCalidadAire`
- `IdEstacion, Fecha` en `MedicionesCalidadAire`
- `Fecha, Ciudad` en `VariablesMeteorologicas`
- `FechaPrediccion` en `Predicciones`

### 5. Crear procedimientos almacenados con TRY/CATCH

```sql
CREATE OR ALTER PROCEDURE sp_InsertarMedicion
    @Fecha DATE,
    @IdEstacion INT,
    @PM25 DECIMAL(10,4),
    @CategoriaCalidad NVARCHAR(50)
AS
BEGIN
    SET NOCOUNT ON;

    BEGIN TRY
        INSERT INTO MedicionesCalidadAire (Fecha, IdEstacion, PM25, CategoriaCalidad)
        VALUES (@Fecha, @IdEstacion, @PM25, @CategoriaCalidad);

        SELECT SCOPE_IDENTITY() AS IdGenerado;
    END TRY
    BEGIN CATCH
        SELECT
            ERROR_NUMBER() AS NumeroError,
            ERROR_MESSAGE() AS MensajeError,
            ERROR_LINE() AS LineaError;
    END CATCH
END;
GO
```

### 6. Consultas de validación

```sql
-- Verificar conteo de registros por tabla
SELECT 'Estaciones' AS Tabla, COUNT(*) AS Total FROM Estaciones
UNION ALL
SELECT 'MedicionesCalidadAire', COUNT(*) FROM MedicionesCalidadAire
UNION ALL
SELECT 'VariablesMeteorologicas', COUNT(*) FROM VariablesMeteorologicas
UNION ALL
SELECT 'MetricasModelo', COUNT(*) FROM MetricasModelo
UNION ALL
SELECT 'Predicciones', COUNT(*) FROM Predicciones;

-- Verificar nulos en columnas críticas
SELECT
    SUM(CASE WHEN PM25 IS NULL THEN 1 ELSE 0 END) AS NulosPM25,
    SUM(CASE WHEN Fecha IS NULL THEN 1 ELSE 0 END) AS NulosFecha
FROM MedicionesCalidadAire;
```

---

## Buenas prácticas

- Usar `CREATE OR ALTER PROCEDURE` en lugar de `DROP + CREATE`.
- Incluir siempre `SET NOCOUNT ON;` en procedimientos.
- Usar `SYSDATETIME()` para timestamps (más preciso que `GETDATE()`).
- Nombrar todas las restricciones explícitamente.
- Separar scripts por responsabilidad: un archivo por tipo de objeto.
- Agregar comentarios `-- Descripción` en secciones no obvias.
- Usar transacciones `BEGIN TRANSACTION / COMMIT / ROLLBACK` en operaciones críticas.

---

## Errores comunes

| Error | Causa probable | Solución |
|---|---|---|
| `Cannot insert duplicate key` | Violación de PK o UK | Verificar si el registro ya existe antes de insertar |
| `The INSERT statement conflicted with the FOREIGN KEY constraint` | FK no cumplida | Insertar primero el registro padre |
| `String or binary data would be truncated` | Campo `NVARCHAR` muy corto | Aumentar longitud del campo |
| `Conversion failed when converting date` | Formato de fecha incorrecto | Usar `CAST(@valor AS DATE)` o `CONVERT(DATE, @valor, 23)` |
| `Invalid column name` | Nombre de columna incorrecto | Revisar `sys.columns` para verificar nombre exacto |

---

## Checklist de finalización

- [ ] El script ejecuta sin errores en SQL Server Management Studio.
- [ ] Todas las tablas tienen PK con `IDENTITY`.
- [ ] Todas las FK tienen nombre explícito.
- [ ] Los tipos de datos son los recomendados (`DATETIME2`, `NVARCHAR`, `DECIMAL`).
- [ ] Los índices están creados en columnas de búsqueda frecuente.
- [ ] Los procedimientos tienen `TRY/CATCH`.
- [ ] Las consultas de validación retornan resultados comprensibles.
- [ ] No existen contraseñas ni datos sensibles en los scripts.
- [ ] El `README_DATABASE.md` documenta cada tabla y columna.
