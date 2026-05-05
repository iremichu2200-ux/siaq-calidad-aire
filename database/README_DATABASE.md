# Base de Datos SIAQ_CalidadAire — SQL Server

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire  
**Motor de base de datos:** SQL Server 2017 o superior  
**Nombre de la base de datos:** `SIAQ_CalidadAire`  
**Última actualización:** 2026-05-05

> Los scripts SQL completos se crearán en la Fase 1 del proyecto.

---

## Tablas del sistema

| Tabla | Descripción | Filas estimadas |
|---|---|---|
| `Estaciones` | Estaciones de monitoreo ambiental | ~10 |
| `MedicionesCalidadAire` | Mediciones históricas de contaminantes | ~10,000+ |
| `VariablesMeteorologicas` | Variables climáticas por fecha y ciudad | ~5,000+ |
| `MetricasModelo` | Métricas de evaluación de modelos ML | ~10 |
| `Predicciones` | Predicciones generadas por el modelo | ~1,000+ |

---

## Scripts SQL disponibles

| Script | Descripción | Estado |
|---|---|---|
| `01_crear_base_datos.sql` | Crea la base de datos `SIAQ_CalidadAire` | ⬜ Pendiente (Fase 1) |
| `02_crear_tablas.sql` | Crea las 5 tablas con PK y FK | ⬜ Pendiente (Fase 1) |
| `03_indices.sql` | Crea índices de rendimiento | ⬜ Pendiente (Fase 1) |
| `04_procedimientos.sql` | Stored procedures con TRY/CATCH | ⬜ Pendiente (Fase 1) |
| `05_consultas_validacion.sql` | Consultas de verificación de datos | ⬜ Pendiente (Fase 1) |

---

## Modelo de relaciones (diagrama textual)

```
Estaciones (1) ─────────────────────────── (*) MedicionesCalidadAire
     │                                              │
     │ IdEstacion                        IdEstacion │
     │                                              │
     └─────────────────────────────────── (*) Predicciones
                                                    │
MetricasModelo (1) ──────────────────────── (*) Predicciones
                      IdMetrica
```

---

## Notas de diseño

- Todos los IDs usan `IDENTITY(1,1)` para auto-incremento.
- Las fechas usan `DATETIME2` para mayor precisión.
- Los textos usan `NVARCHAR` para soporte de caracteres especiales.
- Los valores numéricos de contaminantes usan `DECIMAL(10,4)`.
- Las coordenadas geográficas usan `DECIMAL(10,6)`.
- Todas las tablas tienen columna `FechaCarga` con `DEFAULT SYSDATETIME()`.
