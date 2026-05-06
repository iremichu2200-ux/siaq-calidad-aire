# Arquitectura del Sistema SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Versión:** 1.0 — Prototipo Académico  
**Última actualización:** 2026-05-05  

---

## Diagrama general del sistema

```
┌──────────────────────────────────────────────────────────────────────┐
│                         FUENTES DE DATOS                             │
│          REMMAQ Quito / NASA POWER / OpenAQ / Dataset CSV            │
└──────────────────────────┬───────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    MÓDULO DE RECOLECCIÓN                             │
│             scripts/02_recoleccion_datos.py                          │
│         Lee CSV/Excel → guarda en data/raw/ (sin modificar)          │
└──────────────────────────┬───────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    MÓDULO DE LIMPIEZA                                │
│              scripts/03_limpieza_datos.py                            │
│  - Limpia columnas, fechas, nulos, duplicados                        │
│  - Crea variable objetivo (categoria_calidad)                        │
│  - Genera data/processed/dataset_modelo.csv                          │
└──────────────────────────┬───────────────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────────────┐
│                 BASE DE DATOS SQL SERVER                             │
│                    SIAQ_CalidadAire                                  │
│  ┌─────────────┐  ┌──────────────────────┐  ┌───────────────────┐   │
│  │ Estaciones  │  │ MedicionesCalidadAire │  │ Variables         │   │
│  │             │◄─┤                      │  │ Meteorologicas    │   │
│  └─────────────┘  └──────────────────────┘  └───────────────────┘   │
│  ┌─────────────────────┐  ┌────────────────────────────────────────┐ │
│  │  MetricasModelo     │  │         Predicciones                   │ │
│  │                     │◄─┤                                        │ │
│  └─────────────────────┘  └────────────────────────────────────────┘ │
└──────────────────────────┬───────────────────────────────────────────┘
                           │
                     ┌─────┴──────┐
                     │            │
                     ▼            ▼
┌────────────────────────┐  ┌─────────────────────────────────────────┐
│   ANÁLISIS             │  │         MODELO PREDICTIVO               │
│   EXPLORATORIO         │  │  scripts/05_entrenamiento_modelo.py      │
│   scripts/07_          │  │  - Random Forest Classifier              │
│   visualizaciones.py   │  │  - Árbol de Decisión, Logistic Reg.     │
│   - Gráficos           │  │  - Evaluación: accuracy, F1, recall     │
│   - Estadísticas       │  │  - Guarda: models/modelo_calidad.pkl    │
│   - Correlaciones      │  │  - Registra métricas en SQL Server      │
└────────────────────────┘  └────────────────┬────────────────────────┘
                                             │
                                             ▼
                             ┌─────────────────────────────────────────┐
                             │         MÓDULO DE PREDICCIONES          │
                             │  scripts/06_generar_predicciones.py     │
                             │  - Carga modelo .pkl                    │
                             │  - Genera predicciones nuevas           │
                             │  - Guarda en tabla Predicciones (SQL)   │
                             └─────────────────────────────────────────┘
                                             │
                                             ▼
┌──────────────────────────────────────────────────────────────────────┐
│                    ENTREGABLES ACADÉMICOS                            │
│  notebooks/01_analisis_predictivo_calidad_aire.ipynb                │
│  reports/informe_tecnico_base.md                                     │
│  reports/guia_presentacion_video.md                                  │
│  reports/img/*.png                                                   │
└──────────────────────────────────────────────────────────────────────┘
```

---

## Componentes del sistema

### 1. Capa de datos

| Componente | Tecnología | Propósito |
|---|---|---|
| Datos originales | CSV / Excel / API | Datos crudos sin modificar |
| Datos procesados | CSV (Pandas) | Dataset limpio para análisis |
| Dataset de ejemplo | CSV simulado | Pruebas y demostración |
| Base de datos | SQL Server | Almacenamiento persistente |

### 2. Capa de procesamiento

| Script | Propósito |
|---|---|
| `01_configuracion.py` | Carga variables de entorno y define rutas |
| `02_recoleccion_datos.py` | Lectura de archivos de datos originales |
| `03_limpieza_datos.py` | Limpieza, transformación y preparación |
| `04_integracion_sql_server.py` | Inserción de datos en SQL Server |

### 3. Capa analítica

| Script | Propósito |
|---|---|
| `07_visualizaciones.py` | Gráficos y análisis exploratorio |
| `05_entrenamiento_modelo.py` | Entrenamiento y evaluación de modelos |
| `06_generar_predicciones.py` | Generación y almacenamiento de predicciones |

### 4. Capa de presentación

| Archivo | Propósito |
|---|---|
| `notebooks/01_analisis_predictivo.ipynb` | Entregable académico central |
| `reports/informe_tecnico_base.md` | Informe escrito |
| `reports/guia_presentacion_video.md` | Guion de video |
| `reports/img/` | Imágenes para informe |

---

## Stack tecnológico

| Capa | Tecnología |
|---|---|
| Lenguaje | Python 3.9+ |
| Análisis de datos | Pandas, NumPy |
| Visualización | Matplotlib, Seaborn |
| Machine Learning | Scikit-learn |
| Base de datos | SQL Server (SIAQ_CalidadAire) |
| Conexión Python-SQL | SQLAlchemy + pyodbc |
| Notebook | Jupyter Notebook |
| Variables de entorno | python-dotenv |
| Versionamiento | Git + GitHub |
| Documentación | Markdown |

---

## Flujo de ejecución por fases

```
FASE 0: git init → estructura → agentes → skills → configuración
FASE 1: scripts SQL → tablas → índices → procedimientos
FASE 2: 01_configuracion → 02_recoleccion → 03_limpieza → dataset
FASE 3: 04_integracion_sql_server → inserción → validación
FASE 4: 07_visualizaciones → gráficos → análisis
FASE 5: 05_entrenamiento → comparación → métricas → modelo.pkl
FASE 6: 06_predicciones → almacenamiento → consultas
FASE 7: notebook → completo → con ética → ejecutable
FASE 8: README → informe → guion → guía
FASE 9: QA → commit final → push
```

---

## Relación entre Python y SQL Server

```
Python (SQLAlchemy + pyodbc)
        │
        │  1. create_engine("mssql+pyodbc://...")
        │
        ▼
ODBC Driver 17 for SQL Server
        │
        ▼
SQL Server LocalDB (localdb)\MSSQLLocalDB
        │
        ▼
Base de datos: SIAQ_CalidadAire
        │
        ├── dbo.Estaciones          ← INSERT desde 04_integracion_sql_server.py
        ├── dbo.MedicionesCalidadAire ← INSERT desde 04_integracion_sql_server.py
        ├── dbo.VariablesMeteorologicas ← INSERT desde 04_integracion_sql_server.py
        ├── dbo.MetricasModelo      ← INSERT desde 05_entrenamiento_modelo.py
        ├── dbo.Predicciones        ← INSERT desde 06_generar_predicciones.py
        └── dbo.EjecucionesProceso  ← INSERT/UPDATE desde scripts 04, 05, 06
```

Todos los scripts usan el patrón:
1. `CONFIG` cargado desde `scripts/01_configuracion.py` (lee `.env`)
2. `crear_engine()` construye el engine SQLAlchemy con la cadena de conexión
3. Los DataFrames se insertan con `df.to_sql(...)` o mediante `engine.raw_connection()` para stored procedures

---

## Relación entre scripts, notebook y reportes

```
scripts/03_limpieza_datos.py
    └─► data/processed/dataset_modelo.csv
            │
            ├─► scripts/07_visualizaciones.py
            │       └─► reports/img/*.png
            │                 │
            │                 └─► notebooks/01_analisis_predictivo.ipynb (inline)
            │                 └─► reports/informe_tecnico_base.md (referenciados)
            │
            ├─► scripts/05_entrenamiento_modelo.py
            │       └─► models/modelo_calidad_aire.pkl
            │       └─► models/metadata_modelo_calidad_aire.json
            │       └─► dbo.MetricasModelo (SQL Server)
            │
            ├─► scripts/06_generar_predicciones.py
            │       └─► data/processed/predicciones_generadas.csv
            │       └─► dbo.Predicciones (SQL Server)
            │
            └─► notebooks/01_analisis_predictivo_calidad_aire.ipynb
                    └─► Regenera gráficos inline
                    └─► Carga .pkl para demostrar predicciones
                    └─► Carga predicciones_generadas.csv
```

---

## Responsabilidad de cada carpeta

| Carpeta | Responsabilidad |
|---|---|
| `data/raw/` | Datos originales sin modificar (no versionados) |
| `data/sample/` | Dataset de ejemplo simulado (versionado, para demos) |
| `data/processed/` | Datos limpios y transformados (no versionados, generados en ejecución) |
| `database/` | Scripts SQL: creación, tablas, índices, procedimientos, validación |
| `docs/` | Documentación del proyecto (planes, guías, manuales, arquitectura) |
| `models/` | Modelos entrenados `.pkl` y metadata `.json` (no versionados) |
| `notebooks/` | Notebook académico Jupyter (versionado) |
| `reports/img/` | Gráficos generados por el AED (no versionados) |
| `scripts/` | Pipeline Python: configuración, recolección, limpieza, integración, ML, predicciones, visualizaciones |
| `.claude/agents/` | Agentes especializados del proyecto (instrucciones de rol) |
| `.claude/skills/` | Guías operativas de trabajo por área técnica |

---

## Responsabilidad de cada script

| Script | Responsabilidad única | Genera |
|---|---|---|
| `01_configuracion.py` | Lee `.env`, valida parámetros, crea engine SQLAlchemy | `CONFIG` dict, `engine` |
| `02_recoleccion_datos.py` | Lee CSVs de muestra y los combina en un DataFrame | DataFrame raw |
| `03_limpieza_datos.py` | Imputa nulos, trata outliers, deriva mes/anio/categoria_calidad | `data/processed/dataset_modelo.csv` |
| `04_integracion_sql_server.py` | Inserta Estaciones, MedicionesCalidadAire, VariablesMeteorologicas | 3 tablas SQL + EjecucionesProceso |
| `05_entrenamiento_modelo.py` | Entrena DT/RF/LR/KNN, selecciona por F1-macro, guarda artefacto | `.pkl`, `.json`, MetricasModelo SQL |
| `06_generar_predicciones.py` | Carga modelo, genera predicciones con confianza, inserta en SQL | CSV + Predicciones SQL + EjecucionesProceso |
| `07_visualizaciones.py` | Genera 10 gráficos del AED | `reports/img/*.png` |

---

## Cómo se registran las ejecuciones (`EjecucionesProceso`)

Cada vez que un script principal (04, 05, 06) se ejecuta, registra su ciclo de vida:

```
1. Script inicia → llama sp_IniciarEjecucionProceso(NombreProceso, Fase, Parametros)
   └─► INSERT en dbo.EjecucionesProceso → retorna IdEjecucion

2. Script procesa datos → registros leídos, transformados, insertados

3. Script finaliza → llama sp_FinalizarEjecucionProceso(IdEjecucion, Estado, TiempoEjec, RegistrosProcesados, Notas)
   └─► UPDATE dbo.EjecucionesProceso SET Estado='Completado', TiempoEjecucionMs=..., RegistrosProcesados=...
```

Esto garantiza trazabilidad completa: cuándo se ejecutó cada script, cuánto tardó y cuántos registros procesó.

---

## Cómo se almacenan las predicciones

El script `06_generar_predicciones.py` sigue este flujo para almacenar predicciones:

```
1. Carga artefacto: {'modelo': Pipeline, 'imputer': SimpleImputer}
2. Carga dataset_modelo.csv → 910 registros
3. Deriva features: mes = fecha.month, anio = fecha.year
4. Aplica imputer.transform() → imputación sin fit (sin data leakage)
5. modelo.predict() → 910 categorias predichas
6. modelo.predict_proba().max(axis=1) → 910 confianzas
7. Construye DataFrame con: fecha, estacion, categoria_predicha, confianza, categoria_real
8. Guarda CSV: data/processed/predicciones_generadas.csv

Para SQL Server:
9. Consulta mapa {NombreEstacion: IdEstacion} desde dbo.Estaciones
10. Consulta predicciones existentes → set de (FechaPrediccion, IdEstacion, ModeloUtilizado)
11. Filtra nuevas predicciones (deduplicación)
12. df.to_sql('Predicciones', engine, schema='dbo', if_exists='append', index=False)
13. Registra resultado en EjecucionesProceso
```

Cada predicción almacenada incluye:
- `CategoriaPredicha`: categoría estimada
- `Probabilidad`: confianza (max predict_proba)
- `CategoriaReal`: categoría observada (para comparación)
- `ModeloUtilizado`, `VersionModelo`: trazabilidad del modelo
- `IdMetrica`: FK a MetricasModelo (enlace al entrenamiento)
- `FechaGeneracion`: timestamp de cuándo se generó
