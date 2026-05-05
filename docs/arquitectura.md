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
