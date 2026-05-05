# Skill: Python Data Pipeline — SIAQ

## Propósito
Guía operativa para construir scripts Python que lean, limpien, transformen y exporten datos ambientales hacia SQL Server. Aplica buenas prácticas de ingeniería de datos para el proyecto SIAQ.

## Cuándo usar esta skill
- Al crear o modificar scripts en `scripts/`.
- Al preparar datos para el modelo predictivo.
- Al integrar datos con SQL Server desde Python.
- Al generar el dataset de ejemplo.

---

## Pasos

### 1. Configuración del entorno

```python
import os
from dotenv import load_dotenv

load_dotenv()

# Rutas principales
DATA_RAW_PATH = os.getenv("DATA_RAW_PATH", "data/raw")
DATA_PROCESSED_PATH = os.getenv("DATA_PROCESSED_PATH", "data/processed")
DATA_SAMPLE_PATH = os.getenv("DATA_SAMPLE_PATH", "data/sample")
```

### 2. Lectura de archivos CSV o Excel

```python
import pandas as pd

# Leer CSV
df = pd.read_csv(os.path.join(DATA_RAW_PATH, "calidad_aire_original.csv"),
                 encoding="utf-8",
                 parse_dates=["fecha"])

# Leer Excel
df = pd.read_excel(os.path.join(DATA_RAW_PATH, "calidad_aire_original.xlsx"),
                   sheet_name="Hoja1")
```

### 3. Limpieza de columnas

```python
import re

def limpiar_nombre_columna(nombre):
    """Convierte nombre de columna a minúsculas sin espacios ni caracteres especiales."""
    nombre = nombre.lower().strip()
    nombre = nombre.replace(" ", "_")
    # Eliminar tildes y ñ
    reemplazos = {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ñ": "n"}
    for original, reemplazo in reemplazos.items():
        nombre = nombre.replace(original, reemplazo)
    nombre = re.sub(r"[^a-z0-9_]", "", nombre)
    return nombre

df.columns = [limpiar_nombre_columna(col) for col in df.columns]
```

### 4. Conversión de fechas

```python
# Convertir columna de fecha a datetime
df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce", format="%Y-%m-%d")

# Eliminar filas con fechas inválidas
registros_antes = len(df)
df = df.dropna(subset=["fecha"])
registros_despues = len(df)
print(f"Filas eliminadas por fecha inválida: {registros_antes - registros_despues}")
```

### 5. Tratamiento de valores nulos

```python
# Columnas numéricas: imputar con mediana
columnas_numericas = ["pm25", "pm10", "co", "no2", "o3", "so2",
                      "temperatura", "humedad", "velocidad_viento",
                      "precipitacion", "radiacion_solar"]

for col in columnas_numericas:
    if col in df.columns:
        mediana = df[col].median()
        nulos = df[col].isnull().sum()
        df[col].fillna(mediana, inplace=True)
        if nulos > 0:
            print(f"  {col}: {nulos} nulos imputados con mediana {mediana:.4f}")
```

### 6. Eliminar duplicados

```python
# Eliminar duplicados por fecha y estación
duplicados = df.duplicated(subset=["fecha", "estacion"]).sum()
df = df.drop_duplicates(subset=["fecha", "estacion"], keep="first")
print(f"Duplicados eliminados: {duplicados}")
```

### 7. Crear variable objetivo (categoría de calidad del aire)

```python
def clasificar_calidad(pm25):
    """Clasifica la calidad del aire según PM2.5 (µg/m³)."""
    if pd.isna(pm25):
        return None
    elif pm25 <= 12.0:
        return "Buena"
    elif pm25 <= 35.4:
        return "Moderada"
    elif pm25 <= 55.4:
        return "Mala"
    elif pm25 <= 150.4:
        return "Muy mala"
    else:
        return "Peligrosa"

df["categoria_calidad"] = df["pm25"].apply(clasificar_calidad)
df = df.dropna(subset=["categoria_calidad"])
print("Distribución de categorías:")
print(df["categoria_calidad"].value_counts())
```

### 8. Exportar dataset procesado

```python
output_path = os.path.join(DATA_PROCESSED_PATH, "dataset_modelo.csv")
df.to_csv(output_path, index=False, encoding="utf-8")
print(f"Dataset guardado: {output_path} ({len(df)} registros)")
```

### 9. Conectar con SQL Server

```python
from sqlalchemy import create_engine
from urllib.parse import quote_plus

def crear_conexion_sqlserver():
    """Crea engine de SQLAlchemy para SQL Server."""
    driver = os.getenv("SQL_DRIVER", "ODBC Driver 17 for SQL Server")
    server = os.getenv("SQL_SERVER", "localhost")
    database = os.getenv("SQL_DATABASE", "SIAQ_CalidadAire")
    user = os.getenv("SQL_USER", "")
    password = os.getenv("SQL_PASSWORD", "")
    trust_cert = os.getenv("SQL_TRUST_SERVER_CERTIFICATE", "yes")

    conn_str = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={user};"
        f"PWD={password};"
        f"TrustServerCertificate={trust_cert};"
    )
    params = quote_plus(conn_str)
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}")
    return engine
```

### 10. Insertar datos en SQL Server

```python
def insertar_dataframe(engine, df, tabla, if_exists="append"):
    """Inserta un DataFrame en una tabla SQL Server."""
    try:
        df.to_sql(tabla, engine, if_exists=if_exists, index=False, chunksize=500)
        print(f"Insertados {len(df)} registros en {tabla}")
    except Exception as e:
        print(f"Error al insertar en {tabla}: {e}")
        raise
```

---

## Buenas prácticas

- Nunca modificar archivos en `data/raw/`. Solo leer desde allí.
- Usar `os.path.join()` o `pathlib.Path` para rutas. No usar rutas absolutas.
- Cargar credenciales con `python-dotenv`. Nunca hardcodearlas.
- Imprimir resúmenes de cada transformación: cuántos nulos, cuántos duplicados.
- Validar que el dataset final tenga los tipos de datos correctos antes de insertarlo.
- Manejar excepciones en conexiones a base de datos.
- Usar `chunksize` al insertar grandes volúmenes de datos.

---

## Errores comunes

| Error | Causa probable | Solución |
|---|---|---|
| `UnicodeDecodeError` al leer CSV | Encoding incorrecto | Probar `encoding="latin-1"` o `encoding="utf-8-sig"` |
| `pyodbc.Error: IM002` | Driver ODBC no instalado | Instalar "ODBC Driver 17 for SQL Server" |
| `KeyError: columna` | Nombre de columna no existe | Verificar limpieza de nombres con `df.columns` |
| `IntegrityError FK` | Registro padre no existe | Insertar datos de `Estaciones` antes de `MedicionesCalidadAire` |
| `OperationalError timeout` | Conexión perdida | Revisar credenciales y que SQL Server esté activo |

---

## Checklist de finalización

- [ ] El script ejecuta sin errores de principio a fin.
- [ ] Los archivos en `data/raw/` no fueron modificados.
- [ ] El dataset procesado está en `data/processed/dataset_modelo.csv`.
- [ ] El dataset tiene todos los tipos de datos correctos.
- [ ] La variable objetivo `categoria_calidad` tiene 5 categorías.
- [ ] No existen nulos en columnas críticas.
- [ ] Las credenciales se cargan desde `.env`.
- [ ] La inserción en SQL Server fue validada con consultas.
