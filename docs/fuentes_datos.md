# Fuentes de Datos — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Última actualización:** 2026-05-06  

---

## 1. REMMAQ — Red Metropolitana de Monitoreo Atmosférico de Quito

**Tipo:** Fuente principal de datos de calidad del aire  
**Organización:** Secretaría de Ambiente del Municipio del DMQ  

**Variables disponibles:**
- PM2.5 (material particulado fino, µg/m³)
- PM10 (material particulado grueso, µg/m³)
- CO (monóxido de carbono, ppm)
- NO2 (dióxido de nitrógeno, µg/m³)
- O3 (ozono, µg/m³)
- SO2 (dióxido de azufre, µg/m³)
- Nombre de estación de monitoreo
- Fecha y hora de medición

**Estaciones de monitoreo conocidas:**
- Belisario
- Carapungo
- Cotocollao
- El Camal
- Guamaní
- Tumbaco
- Los Chillos

**Cómo obtener los datos:**
1. Visitar el portal de datos abiertos del DMQ o la página de REMMAQ.
2. Buscar "calidad del aire" o "contaminantes".
3. Descargar en formato CSV o Excel.
4. Guardar el archivo descargado en `data/raw/calidad_aire_original.csv`.

**Si no se obtienen datos reales:**  
Usar el dataset simulado en `data/sample/muestra_datos.csv` y documentar en el informe que se trabaja con datos de ejemplo.

---

## 2. NASA POWER — Prediction of Worldwide Energy Resources

**Tipo:** Fuente de datos meteorológicos  
**Organización:** NASA Langley Research Center  

**Variables disponibles:**
- Temperatura (°C)
- Humedad relativa (%)
- Velocidad del viento (m/s)
- Precipitación (mm/día)
- Radiación solar (W/m²)

**Coordenadas de Quito:**
- Latitud: -0.2295
- Longitud: -78.5243

**Cómo obtener los datos:**
El servicio expone una API REST pública que no requiere autenticación para consultas básicas.

Ejemplo de parámetros:
```
Latitud: -0.2295
Longitud: -78.5243
Fecha inicio: 20190101
Fecha fin: 20231231
Variables: T2M, RH2M, WS10M, PRECTOTCORR, ALLSKY_SFC_SW_DWN
Comunidad: RE (para energía renovable / uso general)
Formato: CSV o JSON
```

Guardar el resultado en `data/raw/clima_original.csv`.

---

## 3. OpenAQ

**Tipo:** Fuente internacional alternativa  
**Descripción:** Plataforma global de datos de calidad del aire en tiempo real e histórico.

**Ventajas:**
- API REST con acceso gratuito.
- Datos de múltiples países y ciudades.
- Formato JSON estandarizado.

**Desventaja para SIAQ:**
- Cobertura de Quito puede ser limitada comparado con REMMAQ.
- Los datos son referenciales, no provienen directamente de la red municipal.

**Uso recomendado:** Complementar datos o como alternativa si no se accede a REMMAQ.

---

## 4. Kaggle

**Tipo:** Repositorio de datasets para ciencia de datos  
**Uso:** Solo como apoyo para pruebas o si no se accede a las fuentes primarias.

**Notas:**
- Los datasets de Kaggle sobre calidad del aire generalmente son de otras ciudades.
- Si se usa un dataset de Kaggle, debe indicarse claramente en el informe que no corresponde a Quito.
- Adecuado solo para demostrar el proceso técnico con datos de calidad del aire similares.

---

## 5. Dataset de ejemplo simulado (SIAQ interno)

**Archivo:** `data/sample/muestra_datos.csv`  
**Descripción:** Dataset generado con Python con valores estadísticamente similares a los datos reales de Quito.

**Características:**
- Al menos 300-500 registros.
- Variables: pm25, pm10, co, no2, o3, so2, temperatura, humedad, velocidad_viento, precipitacion, radiacion_solar, estacion, ciudad.
- Variable objetivo: categoria_calidad.
- Período simulado: 2019-2023.
- 5 estaciones simuladas representativas de Quito.

**Advertencia en el código:**
```python
# NOTA: Estos datos son SIMULADOS para demostración del sistema.
# Reemplazar con datos reales de REMMAQ y NASA POWER para uso académico formal.
```

---

## Estructura esperada de los archivos de datos

### `calidad_aire_original.csv`

| Columna | Tipo | Ejemplo |
|---|---|---|
| fecha | DATE | 2022-03-15 |
| estacion | STRING | Cotocollao |
| ciudad | STRING | Quito |
| pm25 | FLOAT | 18.5 |
| pm10 | FLOAT | 32.1 |
| co | FLOAT | 0.8 |
| no2 | FLOAT | 25.3 |
| o3 | FLOAT | 40.1 |
| so2 | FLOAT | 4.2 |

### `clima_original.csv`

| Columna | Tipo | Ejemplo |
|---|---|---|
| fecha | DATE | 2022-03-15 |
| ciudad | STRING | Quito |
| temperatura | FLOAT | 17.2 |
| humedad | FLOAT | 72.5 |
| velocidad_viento | FLOAT | 3.8 |
| precipitacion | FLOAT | 0.0 |
| radiacion_solar | FLOAT | 245.3 |

---

## 6. Importancia de trabajar con datos públicos

El proyecto SIAQ se basa en el uso de **datos ambientales de dominio público**, lo cual
tiene implicaciones éticas y prácticas importantes:

- **Transparencia:** Los datos de REMMAQ son generados con fondos públicos del Municipio
  de Quito y están disponibles para el ciudadano. Usarlos respeta el principio de apertura
  de datos gubernamentales.
- **Sin datos personales:** Los datos de calidad del aire no contienen información
  personal identificable. Son mediciones de sensores ambientales, no datos de individuos.
- **Reproducibilidad:** Cualquier investigador puede obtener los mismos datos de las
  fuentes originales y verificar o extender los resultados del sistema SIAQ.
- **Responsabilidad:** Aunque son datos públicos, su uso para decisiones de salud pública
  debe hacerse con rigor metodológico y con comunicación explícita de las limitaciones del modelo.

---

## 7. Criterios para reemplazar el dataset de ejemplo por datos reales

Para reemplazar el dataset simulado de SIAQ con datos reales de la REMMAQ:

| Criterio | Mínimo requerido |
|---|---|
| Número de registros | ≥ 500 registros diarios por estación |
| Cobertura temporal | ≥ 12 meses continuos |
| Número de estaciones | ≥ 3 estaciones activas |
| Contaminantes disponibles | PM2.5 obligatorio; PM10, CO, NO₂ recomendados |
| Variables meteorológicas | Temperatura y humedad obligatorias |
| Calidad del dato | < 20% de valores nulos por columna |
| Cobertura de categorías | Al menos 3 categorías EPA representadas con >10 registros |

Si el dataset real no cumple estos criterios mínimos, se recomienda usar el dataset
de ejemplo para demostración técnica y explicitar esta limitación en el informe.

---

## 8. Variables esperadas en el dataset final

El archivo `data/processed/dataset_modelo.csv` generado por el pipeline SIAQ debe tener:

| Variable | Tipo | Origen | Obligatoria |
|---|---|---|---|
| `fecha` | DATE | REMMAQ / CSV | Sí |
| `estacion` | STRING | REMMAQ / CSV | Sí |
| `ciudad` | STRING | Constante "Quito" | Sí |
| `pm25` | FLOAT (µg/m³) | REMMAQ | Sí (target base) |
| `pm10` | FLOAT (µg/m³) | REMMAQ | Sí |
| `co` | FLOAT (ppm) | REMMAQ | Recomendada |
| `no2` | FLOAT (µg/m³) | REMMAQ | Recomendada |
| `o3` | FLOAT (µg/m³) | REMMAQ | Recomendada |
| `so2` | FLOAT (µg/m³) | REMMAQ | Opcional |
| `temperatura` | FLOAT (°C) | NASA POWER | Sí |
| `humedad` | FLOAT (%) | NASA POWER | Sí |
| `velocidad_viento` | FLOAT (m/s) | NASA POWER | Recomendada |
| `precipitacion` | FLOAT (mm) | NASA POWER | Recomendada |
| `radiacion_solar` | FLOAT (W/m²) | NASA POWER | Opcional |
| `mes` | INT (1-12) | Derivada de `fecha` | Generada automáticamente |
| `anio` | INT | Derivada de `fecha` | Generada automáticamente |
| `categoria_calidad` | STRING | Derivada de `pm25` + umbrales EPA | Generada automáticamente |

---

## 9. Formato recomendado del CSV para carga

```csv
fecha,estacion,ciudad,pm25,pm10,co,no2,o3,so2,temperatura,humedad,velocidad_viento,precipitacion,radiacion_solar
2022-01-01,Cotocollao,Quito,15.3,28.7,0.72,18.4,42.1,3.8,16.2,68.5,3.2,0.0,220.4
2022-01-01,Carapungo,Quito,22.1,41.2,1.05,25.6,38.9,5.2,15.8,71.3,2.8,0.0,218.9
```

**Reglas de formato:**
- Separador: coma (`,`)
- Encoding: UTF-8
- Fechas: `YYYY-MM-DD` (ISO 8601)
- Decimales: punto (`.`) como separador decimal
- Valores nulos: celda vacía o `NaN` (el pipeline los imputa automáticamente)
- Sin espacios extra en nombres de columnas

---

## 10. Recomendaciones para futuras cargas de datos

1. **Automatización:** Crear un script de descarga automatizada desde la API de REMMAQ
   o NASA POWER para actualizar `data/raw/` periódicamente.

2. **Control de calidad previo:** Antes de ejecutar el pipeline, verificar que los
   nuevos datos tienen la misma estructura de columnas y rangos de valores plausibles.

3. **Versionamiento de datos:** Registrar en el `CHANGE_LOG.md` la fecha y fuente de
   cada carga de datos real para mantener trazabilidad histórica.

4. **Retención de datos raw:** Guardar siempre una copia del archivo original descargado
   en `data/raw/` antes de procesar. El pipeline no modifica estos archivos.

5. **Actualización del modelo:** Después de cargar nuevos datos significativos (>3 meses),
   reentrenar el modelo ejecutando `scripts/05_entrenamiento_modelo.py` y comparar las
   métricas con la versión anterior antes de reemplazarlo.
