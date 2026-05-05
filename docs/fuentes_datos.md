# Fuentes de Datos — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Última actualización:** 2026-05-05  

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
