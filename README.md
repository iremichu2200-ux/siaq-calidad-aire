# SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito

**Estado actual del proyecto:** Fase 0 completada — Estructura base y trazabilidad iniciada  
**Tipo:** Prototipo funcional académico  
**Horas planificadas:** 340 horas  
**Última actualización:** 2026-05-05

---

## Descripción

SIAQ es un sistema de análisis predictivo y ético de la calidad del aire en Quito, Ecuador.
Utiliza datos históricos de contaminantes atmosféricos (PM2.5, PM10, CO, NO2, O3, SO2) y
variables meteorológicas (temperatura, humedad, viento, precipitación, radiación solar) para
predecir la categoría de calidad del aire mediante aprendizaje automático.

El sistema integra Python, SQL Server y Jupyter Notebook como herramientas principales,
y aplica un modelo Random Forest Classifier como modelo predictivo central.

---

## Objetivo general

Desarrollar un prototipo funcional de análisis predictivo de la calidad del aire en Quito
mediante inteligencia artificial, integrando datos históricos ambientales y variables
meteorológicas en una base de datos SQL Server para visualizar patrones, generar predicciones
y apoyar la toma de decisiones socioambientales desde una perspectiva ética.

---

## Tecnologías principales

| Componente | Tecnología |
|---|---|
| Lenguaje | Python 3.9+ |
| Análisis de datos | Pandas, NumPy |
| Visualización | Matplotlib, Seaborn, Plotly |
| Machine Learning | Scikit-learn |
| Base de datos | SQL Server (SIAQ_CalidadAire) |
| Conexión Python-SQL | SQLAlchemy + pyodbc |
| Notebook | Jupyter Notebook |
| Variables de entorno | python-dotenv |
| Control de versiones | Git + GitHub |
| Documentación | Markdown |

---

## Estructura del proyecto

```
siaq-calidad-aire-sqlserver/
│
├── .claude/
│   ├── agents/              # Agentes especializados del proyecto
│   └── skills/              # Guías operativas por área técnica
│
├── data/
│   ├── raw/                 # Datos originales sin modificar (no versionados)
│   ├── processed/           # Datos limpios y transformados (no versionados)
│   └── sample/              # Dataset de ejemplo simulado (versionado)
│
├── database/
│   ├── 01_crear_base_datos.sql
│   ├── 02_crear_tablas.sql
│   ├── 03_indices.sql
│   ├── 04_procedimientos.sql
│   ├── 05_consultas_validacion.sql
│   └── README_DATABASE.md
│
├── notebooks/
│   └── 01_analisis_predictivo_calidad_aire.ipynb
│
├── scripts/
│   ├── 01_configuracion.py
│   ├── 02_recoleccion_datos.py
│   ├── 03_limpieza_datos.py
│   ├── 04_integracion_sql_server.py
│   ├── 05_entrenamiento_modelo.py
│   ├── 06_generar_predicciones.py
│   └── 07_visualizaciones.py
│
├── models/                  # Modelos entrenados (.pkl — no versionados)
├── reports/
│   ├── img/                 # Gráficos generados (no versionados)
│   ├── informe_tecnico_base.md
│   └── guia_presentacion_video.md
│
├── docs/
│   ├── plan_maestro.md
│   ├── backlog.md
│   ├── arquitectura.md
│   ├── fuentes_datos.md
│   ├── guia_instalacion.md
│   └── criterios_aceptacion.md
│
├── contexto_proyecto_siaq_sqlserver.md
├── README.md
├── CHANGE_LOG.md
├── requirements.txt
├── .env.example
└── .gitignore
```

---

## Instalación rápida

### 1. Clonar el repositorio

```bash
git clone https://github.com/TU_USUARIO/siaq-calidad-aire-sqlserver.git
cd siaq-calidad-aire-sqlserver
```

### 2. Crear entorno virtual e instalar dependencias

```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate      # macOS/Linux

pip install -r requirements.txt
```

### 3. Configurar variables de entorno

```bash
copy .env.example .env       # Windows
cp .env.example .env          # macOS/Linux
```

Editar `.env` con los datos de conexión a SQL Server:

```env
SQL_SERVER=localhost
SQL_DATABASE=SIAQ_CalidadAire
SQL_USER=tu_usuario
SQL_PASSWORD=tu_contraseña
SQL_DRIVER=ODBC Driver 17 for SQL Server
```

### 4. Crear la base de datos SQL Server

Ejecutar en SQL Server Management Studio, en orden:

```
database/01_crear_base_datos.sql
database/02_crear_tablas.sql
database/03_indices.sql
database/04_procedimientos.sql
```

Ver `docs/guia_instalacion.md` para instrucciones detalladas.

---

## Ejecución por fases

```bash
# Fase 2: Pipeline de datos
python scripts/01_configuracion.py
python scripts/02_recoleccion_datos.py
python scripts/03_limpieza_datos.py

# Fase 3: Integración SQL Server
python scripts/04_integracion_sql_server.py

# Fase 4-5: Análisis y modelo
python scripts/07_visualizaciones.py
python scripts/05_entrenamiento_modelo.py

# Fase 6: Predicciones
python scripts/06_generar_predicciones.py

# Notebook académico
jupyter notebook
# Abrir: notebooks/01_analisis_predictivo_calidad_aire.ipynb
```

---

## Categorías de calidad del aire

| Categoría | PM2.5 (µg/m³) | Descripción |
|---|---|---|
| Buena | ≤ 12.0 | Bajo nivel de contaminación |
| Moderada | 12.1 – 35.4 | Riesgo para personas sensibles |
| Mala | 35.5 – 55.4 | Riesgo para grupos sensibles |
| Muy mala | 55.5 – 150.4 | Riesgo alto para la población |
| Peligrosa | > 150.4 | Riesgo grave para la salud |

---

## Fases de desarrollo

| Fase | Descripción | Estado |
|---|---|---|
| Fase 0 | Preparación del entorno y trazabilidad | ✅ Completado |
| Fase 1 | Diseño técnico y base de datos SQL Server | ⬜ Pendiente |
| Fase 2 | Pipeline de datos | ⬜ Pendiente |
| Fase 3 | Integración con SQL Server | ⬜ Pendiente |
| Fase 4 | Análisis exploratorio y visualizaciones | ⬜ Pendiente |
| Fase 5 | Modelo predictivo | ⬜ Pendiente |
| Fase 6 | Predicciones y almacenamiento | ⬜ Pendiente |
| Fase 7 | Notebook académico | ⬜ Pendiente |
| Fase 8 | Documentación final | ⬜ Pendiente |
| Fase 9 | Revisión QA y cierre | ⬜ Pendiente |

---

## Conectar a GitHub (si el repositorio es nuevo)

Si acabas de clonar localmente, conecta al remoto con:

```bash
git remote add origin https://github.com/TU_USUARIO/siaq-calidad-aire-sqlserver.git
git branch -M main
git push -u origin main
```

---

## Consideraciones éticas

Este sistema trabaja con datos ambientales públicos. Sus predicciones son estimaciones
estadísticas basadas en datos históricos y **no deben usarse como única fuente de decisión**
en situaciones de emergencia ambiental o políticas públicas. Se recomienda supervisión
humana de cualquier resultado generado por el sistema.

Ver la sección de reflexión ética en el notebook para un análisis detallado.

---

## Fuentes de datos

- **REMMAQ Quito** — Red Metropolitana de Monitoreo Atmosférico.
- **NASA POWER** — Variables meteorológicas históricas.
- **Dataset de ejemplo** — Datos simulados para demostración del sistema (`data/sample/`).

---

## Créditos

Proyecto desarrollado como prototipo funcional académico para demostrar la aplicación
de ciencia de datos e inteligencia artificial en problemas socioambientales reales.

Sistema: SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito
