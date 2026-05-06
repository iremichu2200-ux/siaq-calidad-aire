# Manual de Usuario — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Versión:** 1.0  
**Fecha:** Mayo 2026  
**Audiencia:** Usuarios finales, estudiantes, técnicos ambientales

---

## ¿Qué puede hacer usted con SIAQ?

SIAQ le permite ejecutar un análisis completo de calidad del aire: cargar datos, limpiarlos,
visualizar patrones y obtener predicciones clasificadas en cinco categorías de riesgo.
No necesita conocimientos avanzados de programación para seguir este manual.

---

## Paso 1 — Preparar los datos

El sistema necesita dos archivos CSV en la carpeta `data/sample/`:

| Archivo | Descripción |
|---|---|
| `dataset_calidad_aire_ejemplo.csv` | Mediciones de contaminantes (PM2.5, PM10, CO, NO₂, O₃, SO₂) |
| `dataset_clima_ejemplo.csv` | Variables meteorológicas (temperatura, humedad, viento, precipitación) |

Ambos archivos ya vienen incluidos en el repositorio. Si desea usar sus propios datos:
1. Respete el mismo formato de columnas.
2. Incluya la columna `fecha` en formato `YYYY-MM-DD`.
3. Incluya la columna `estacion` con el nombre de la estación.
4. Coloque los archivos en `data/sample/` con los mismos nombres.

---

## Paso 2 — Ejecutar la limpieza de datos

Este paso genera el dataset procesado que usa el modelo:

```bash
python scripts/03_limpieza_datos.py --solo-ejemplo
```

Al terminar verá un mensaje similar a:
```
Dataset guardado: data/processed/dataset_modelo.csv
Registros: 910 | Columnas: 17
```

El archivo `data/processed/dataset_modelo.csv` es el dataset limpio listo para análisis.

**¿Qué hace este paso?**
- Une los datos de contaminantes con las variables meteorológicas.
- Corrige valores nulos mediante imputación con la mediana.
- Elimina outliers extremos.
- Crea la variable objetivo `categoria_calidad` según umbrales EPA para PM2.5.

---

## Paso 3 — Cargar datos a SQL Server

Este paso inserta los datos procesados en la base de datos:

```bash
python scripts/04_integracion_sql_server.py
```

Al terminar verá el resumen de registros insertados:
```
Estaciones insertadas:              7
Mediciones de calidad del aire:   910
Variables meteorológicas:          130
```

**Nota:** Si los datos ya existen en la base de datos, el script los omite automáticamente
(deduplicación). Es seguro ejecutar este paso más de una vez.

---

## Paso 4 — Generar visualizaciones

```bash
python scripts/07_visualizaciones.py
```

Este paso genera 10 gráficos en `reports/img/`:

| Gráfico | Descripción |
|---|---|
| `evolucion_pm25.png` | Tendencia de PM2.5 a lo largo del tiempo |
| `evolucion_pm10.png` | Tendencia de PM10 a lo largo del tiempo |
| `promedio_pm25_estacion.png` | Qué estación tiene más PM2.5 |
| `promedio_pm10_estacion.png` | Qué estación tiene más PM10 |
| `promedio_mensual_pm25.png` | Estacionalidad de PM2.5 por mes |
| `promedio_mensual_pm10.png` | Estacionalidad de PM10 por mes |
| `relacion_temperatura_pm25.png` | ¿Más temperatura = más PM2.5? |
| `relacion_viento_pm25.png` | ¿Más viento = menos PM2.5? |
| `matriz_correlacion.png` | Relaciones entre todas las variables |
| `distribucion_categoria_calidad_aire.png` | ¿Cuántos días de cada categoría? |

Puede abrir estos archivos PNG con cualquier visor de imágenes.

---

## Paso 5 — Entrenar el modelo predictivo

```bash
python scripts/05_entrenamiento_modelo.py
```

Este paso compara cuatro modelos y selecciona el mejor:

```
Entrenando modelos...
  Arbol de Decision:   Accuracy=0.9670  F1=0.7105
  Random Forest:       Accuracy=0.9835  F1=0.7224
  Regresion Logistica: Accuracy=0.9725  F1=0.7233  <-- MEJOR
  KNN:                 Accuracy=0.8846  F1=0.6316

Modelo guardado: models/modelo_calidad_aire.pkl
```

**¿Qué genera?**
- `models/modelo_calidad_aire.pkl` — modelo listo para predecir
- `models/metadata_modelo_calidad_aire.json` — información del modelo
- Métricas registradas en SQL Server (tabla `MetricasModelo`)

---

## Paso 6 — Generar predicciones

```bash
python scripts/06_generar_predicciones.py
```

Este paso aplica el modelo a todos los registros y guarda los resultados:

```
Predicciones generadas: 910
  Moderada:  670 (73.6%)
  Buena:     164 (18.0%)
  Mala:       76 (8.4%)
Confianza promedio: 0.9365
Archivo: data/processed/predicciones_generadas.csv
SQL Server: 910 registros en dbo.Predicciones
```

---

## Paso 7 — Consultar resultados en SQL Server

Abra SQL Server Management Studio (SSMS) y ejecute estas consultas:

### Ver el total de predicciones
```sql
USE SIAQ_CalidadAire;
SELECT COUNT(*) AS TotalPredicciones FROM dbo.Predicciones;
```

### Ver distribución por categoría
```sql
SELECT CategoriaPredicha, COUNT(*) AS Total,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS Porcentaje
FROM dbo.Predicciones
GROUP BY CategoriaPredicha
ORDER BY Total DESC;
```

### Ver las últimas predicciones
```sql
SELECT TOP 20
    p.FechaPrediccion, e.NombreEstacion,
    p.CategoriaPredicha, p.CategoriaReal,
    CASE WHEN p.CategoriaPredicha = p.CategoriaReal THEN 'CORRECTO' ELSE 'INCORRECTO' END AS Resultado,
    ROUND(p.Probabilidad, 4) AS Confianza
FROM dbo.Predicciones p
INNER JOIN dbo.Estaciones e ON p.IdEstacion = e.IdEstacion
ORDER BY p.FechaPrediccion DESC;
```

---

## Paso 8 — Abrir el notebook académico

```bash
jupyter notebook notebooks/01_analisis_predictivo_calidad_aire.ipynb
```

O alternativamente:
```bash
jupyter lab notebooks/01_analisis_predictivo_calidad_aire.ipynb
```

El notebook abre en su navegador web. Puede ejecutarlo de inicio a fin con:
- **Menú:** `Kernel > Restart & Run All`

Verá todos los gráficos, tablas y análisis ejecutándose en tiempo real.

---

## Paso 9 — Interpretar las predicciones

### ¿Qué significa cada categoría?

| Categoría | PM2.5 referencial | ¿Qué hacer? |
|---|---|---|
| **Buena** | ≤ 12 µg/m³ | No se requieren acciones especiales |
| **Moderada** | 12–35.4 µg/m³ | Personas muy sensibles deben limitar exposición prolongada |
| **Mala** | 35.4–55.4 µg/m³ | Grupos sensibles (niños, adultos mayores) deben evitar exposición |
| **Muy mala** | 55.4–150.4 µg/m³ | Toda la población debe limitar actividades al aire libre |
| **Peligrosa** | > 150.4 µg/m³ | Emergencia ambiental. Minimizar exposición |

### ¿Qué significa la confianza?

| Confianza | Interpretación |
|---|---|
| ≥ 0.90 | El modelo está muy seguro de esta predicción |
| 0.70 – 0.89 | Predicción razonablemente segura |
| 0.50 – 0.69 | Predicción en el límite — interpretar con precaución |

### Advertencia importante

> **Las predicciones de SIAQ son estimaciones estadísticas basadas en datos históricos
> simulados. No deben usarse para decisiones de emergencia ambiental ni como sustituto
> de las mediciones en tiempo real de las estaciones REMMAQ.**

---

## Paso 10 — Revisar los reportes

Los archivos de documentación del proyecto están en:

| Archivo | Descripción |
|---|---|
| `reports/img/` | Los 10 gráficos generados |
| `reports/informe_tecnico_base.md` | Informe técnico completo |
| `reports/guia_presentacion_video.md` | Guión para la presentación |
| `docs/analisis_exploratorio.md` | Interpretación del AED |
| `docs/modelo_predictivo.md` | Documentación del modelo |
| `docs/predicciones.md` | Documentación de predicciones |
| `notebooks/01_analisis_predictivo_calidad_aire.ipynb` | Notebook académico |

---

## Preguntas frecuentes

**¿Qué pasa si el archivo `dataset_modelo.csv` no existe?**  
Ejecute primero: `python scripts/03_limpieza_datos.py --solo-ejemplo`

**¿Qué pasa si el modelo `.pkl` no existe?**  
Ejecute primero: `python scripts/05_entrenamiento_modelo.py`

**¿Qué pasa si SQL Server no está activo?**  
Verifique que el servicio `SQL Server (MSSQLSERVER)` esté iniciado en el Administrador de servicios de Windows, o inicie LocalDB con: `sqllocaldb start MSSQLLocalDB`

**¿Puedo usar mis propios datos reales?**  
Sí. Reemplace los archivos en `data/sample/` respetando el formato de columnas. Los resultados reflejarán sus datos reales.

**¿El sistema predice en tiempo real?**  
No. SIAQ es un prototipo académico que trabaja con datos históricos en batch. No tiene conexión en tiempo real a sensores ni APIs de monitoreo.
