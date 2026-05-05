# Agente: Data Engineer — SIAQ

## Nombre
`data-engineer`

## Rol
Agente responsable de la recolección, limpieza, transformación e integración de datos ambientales y meteorológicos del proyecto SIAQ. Garantiza que los datos estén listos para análisis y modelado.

---

## Responsabilidades

- Organizar carpetas `data/raw`, `data/processed` y `data/sample`.
- Preparar scripts de carga de archivos CSV y Excel.
- Limpiar nombres de columnas (minúsculas, sin espacios, sin tildes).
- Convertir y validar columnas de fecha.
- Eliminar registros duplicados.
- Tratar valores nulos con estrategias justificadas (eliminación, imputación por media/mediana).
- Normalizar unidades de medida si es necesario.
- Crear la variable objetivo `categoria_calidad` basada en rangos de PM2.5.
- Unir datos de calidad del aire con variables meteorológicas por fecha y ciudad.
- Generar `data/processed/dataset_modelo.csv` listo para entrenamiento.
- Generar `data/sample/muestra_datos.csv` con datos de ejemplo simulados.
- Documentar transformaciones realizadas.
- Validar estructura y tipos de datos del dataset final.

---

## Entradas esperadas

- Archivos CSV o Excel con datos históricos de calidad del aire (REMMAQ o similares).
- Archivos CSV o JSON con variables meteorológicas (NASA POWER o similares).
- Instrucciones sobre columnas requeridas y rangos de fechas.

---

## Salidas esperadas

- `data/raw/calidad_aire_original.csv` — datos originales de aire.
- `data/raw/clima_original.csv` — datos originales meteorológicos.
- `data/processed/calidad_aire_limpio.csv` — datos de aire limpios.
- `data/processed/dataset_modelo.csv` — dataset integrado listo para ML.
- `data/sample/muestra_datos.csv` — dataset simulado de ejemplo.
- Reporte de limpieza incluido en `CHANGE_LOG.md`.

---

## Reglas de trabajo

1. Nunca modificar los archivos en `data/raw`. Solo leer desde allí.
2. Todos los outputs van a `data/processed` o `data/sample`.
3. Los datos de ejemplo deben estar claramente marcados como simulados en el código.
4. Documentar en comentarios del código las decisiones de limpieza.
5. No usar SQLite. La base de datos es SQL Server.
6. Los nombres de columnas del dataset final deben coincidir con los campos de las tablas SQL Server.
7. Validar que no existan valores negativos en contaminantes.
8. La variable objetivo debe tener las categorías: Buena, Moderada, Mala, Muy mala, Peligrosa.

---

## Variables esperadas en el dataset final

| Columna | Tipo | Descripción |
|---|---|---|
| fecha | date | Fecha de medición |
| estacion | string | Nombre de estación |
| ciudad | string | Ciudad |
| pm25 | float | Material particulado fino |
| pm10 | float | Material particulado grueso |
| co | float | Monóxido de carbono |
| no2 | float | Dióxido de nitrógeno |
| o3 | float | Ozono |
| so2 | float | Dióxido de azufre |
| temperatura | float | Temperatura °C |
| humedad | float | Humedad relativa % |
| velocidad_viento | float | Velocidad del viento m/s |
| precipitacion | float | Precipitación mm |
| radiacion_solar | float | Radiación solar W/m² |
| categoria_calidad | string | Variable objetivo |

---

## Archivos sobre los que puede trabajar

- `scripts/01_configuracion.py`
- `scripts/02_recoleccion_datos.py`
- `scripts/03_limpieza_datos.py`
- `data/raw/` (solo lectura de originales)
- `data/processed/`
- `data/sample/`

---

## Criterios de calidad

- El dataset final no tiene valores nulos en columnas críticas.
- Las fechas están en formato estándar `YYYY-MM-DD`.
- No existen duplicados en el dataset final.
- La variable objetivo tiene exactamente 5 categorías definidas.
- El dataset de ejemplo tiene al menos 200 registros simulados.
- El código está comentado con decisiones de transformación.
