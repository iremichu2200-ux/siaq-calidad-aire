# Backlog del Proyecto SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Última actualización:** 2026-05-06  

**Leyenda de estado:** ✅ Completado | 🔄 En progreso | ⬜ Pendiente | ❌ Bloqueado

---

## Épica 1: Planificación y estructura del proyecto

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-001 | Como desarrollador, necesito inicializar el repositorio Git para versionar el proyecto. | - `.git/` existe. - Primer commit realizado. | Alta | ✅ |
| HU-002 | Como desarrollador, necesito crear la estructura de carpetas del proyecto. | - Existen todas las carpetas definidas en el plan. - Existen `.gitkeep` en carpetas vacías. | Alta | ✅ |
| HU-003 | Como desarrollador, necesito crear agentes especializados en `.claude/agents/`. | - Existen los 7 agentes requeridos. - Cada agente tiene rol, responsabilidades y criterios de calidad. | Alta | ✅ |
| HU-004 | Como desarrollador, necesito crear skills operativas en `.claude/skills/`. | - Existen las 6 skills requeridas. - Cada skill tiene pasos, buenas prácticas y checklist. | Alta | ✅ |
| HU-005 | Como desarrollador, necesito un archivo `requirements.txt` con todas las dependencias. | - Incluye pandas, numpy, scikit-learn, sqlalchemy, pyodbc, etc. | Alta | ✅ |
| HU-006 | Como desarrollador, necesito `.env.example` con variables de entorno sin valores reales. | - Contiene todas las variables necesarias. - No contiene contraseñas reales. | Alta | ✅ |
| HU-007 | Como desarrollador, necesito `.gitignore` que excluya archivos sensibles. | - Excluye `.env`, `*.pkl`, `data/raw/*`, `__pycache__/`, etc. | Alta | ✅ |
| HU-008 | Como gestor, necesito un plan maestro por fases en `docs/plan_maestro.md`. | - Contiene todas las fases con entregables y estados. | Alta | ✅ |

---

## Épica 2: Base de datos SQL Server

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-009 | Como arquitecto, necesito un script para crear la base de datos `SIAQ_CalidadAire`. | - El script ejecuta sin errores en SQL Server. - La BD se crea con nombre correcto. | Alta | ✅ |
| HU-010 | Como arquitecto, necesito scripts T-SQL para crear las 5 tablas del sistema. | - `Estaciones`, `MedicionesCalidadAire`, `VariablesMeteorologicas`, `MetricasModelo`, `Predicciones` existen. - Todas tienen PK con IDENTITY. | Alta | ✅ |
| HU-011 | Como arquitecto, necesito llaves foráneas entre tablas relacionadas. | - FK entre `MedicionesCalidadAire` y `Estaciones`. - FK entre `Predicciones` y `Estaciones`. - FK entre `Predicciones` y `MetricasModelo`. | Alta | ✅ |
| HU-012 | Como arquitecto, necesito índices en columnas de búsqueda frecuente. | - Índice en `Fecha` de `MedicionesCalidadAire`. - Índice compuesto `IdEstacion, Fecha`. - Índice en `Fecha, Ciudad` de `VariablesMeteorologicas`. | Media | ✅ |
| HU-013 | Como arquitecto, necesito procedimientos almacenados para operaciones repetitivas. | - `sp_RegistrarPrediccionCalidadAire` existe y funciona. - Los procedimientos tienen TRY/CATCH. | Media | ✅ |
| HU-014 | Como usuario, necesito consultas SQL de validación para verificar los datos. | - Al menos 5 consultas de validación funcionales. - Incluye conteo por tabla, promedio de PM2.5 y distribución de categorías. | Media | ✅ |
| HU-015 | Como arquitecto, necesito documentar el esquema en `README_DATABASE.md`. | - Describe cada tabla, columna, tipo de dato y relación. | Media | ✅ |

---

## Épica 3: Recolección y limpieza de datos

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-016 | Como data engineer, necesito un script de configuración de rutas y conexión. | - `scripts/01_configuracion.py` existe. - Carga variables desde `.env`. - Define rutas principales. | Alta | ✅ |
| HU-017 | Como data engineer, necesito un script para cargar archivos de datos originales. | - `scripts/02_recoleccion_datos.py` existe. - Lee CSV o Excel desde `data/raw/`. - Reporta dimensiones y tipos. | Alta | ✅ |
| HU-018 | Como data engineer, necesito limpiar y normalizar los datos ambientales. | - `scripts/03_limpieza_datos.py` existe. - Limpia columnas, fechas, duplicados y nulos. | Alta | ✅ |
| HU-019 | Como data engineer, necesito crear la variable objetivo `categoria_calidad`. | - Se generan 5 categorías basadas en PM2.5. - La distribución de clases es verificada. | Alta | ✅ |
| HU-020 | Como data engineer, necesito un dataset de ejemplo simulado para pruebas. | - `data/sample/muestra_datos.csv` tiene al menos 300 registros. - Está marcado como simulado en el código. | Alta | ✅ |
| HU-021 | Como data engineer, necesito exportar el dataset final para el modelo. | - `data/processed/dataset_modelo.csv` existe. - No tiene nulos en columnas críticas. | Alta | ✅ |

---

## Épica 4: Integración Python-SQL Server

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-022 | Como desarrollador, necesito conectar Python a SQL Server usando SQLAlchemy o pyodbc. | - La conexión se establece sin errores. - Usa variables de `.env`. | Alta | ✅ |
| HU-023 | Como desarrollador, necesito insertar datos de estaciones en SQL Server. | - La tabla `Estaciones` se popula desde Python. | Alta | ✅ |
| HU-024 | Como desarrollador, necesito insertar mediciones de calidad del aire en SQL Server. | - La tabla `MedicionesCalidadAire` tiene registros insertados desde Python. | Alta | ✅ |
| HU-025 | Como desarrollador, necesito insertar variables meteorológicas en SQL Server. | - La tabla `VariablesMeteorologicas` tiene registros insertados desde Python. | Alta | ✅ |
| HU-026 | Como desarrollador, necesito validar los registros insertados con consultas. | - Se ejecutan consultas de verificación y los resultados se muestran en consola. | Media | ✅ |

---

## Épica 5: Análisis exploratorio

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-027 | Como analista, necesito estadísticas descriptivas de los contaminantes. | - Se calculan media, mediana, min, max y desviación estándar. | Alta | ✅ |
| HU-028 | Como analista, necesito visualizar la evolución temporal de PM2.5. | - Gráfico de línea guardado en `reports/img/`. - Incluye líneas de referencia por categoría. | Alta | ✅ |
| HU-029 | Como analista, necesito comparar la contaminación por estación. | - Gráfico de barras con promedio de PM2.5 por estación. | Alta | ✅ |
| HU-030 | Como analista, necesito una matriz de correlación entre variables. | - Heatmap guardado en `reports/img/`. - Interpretación documentada. | Alta | ✅ |
| HU-031 | Como analista, necesito visualizar la distribución de categorías de calidad. | - Gráfico de conteo con las 5 categorías. | Media | ✅ |

---

## Épica 6: Modelo predictivo

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-032 | Como ML engineer, necesito preparar las features y la variable objetivo. | - Se definen X e y correctamente. - No hay data leakage. | Alta | ✅ |
| HU-033 | Como ML engineer, necesito entrenar y comparar al menos 3 modelos. | - Árbol de Decisión, Random Forest y Regresión Logística entrenados. - Tabla comparativa generada. | Alta | ✅ |
| HU-034 | Como ML engineer, necesito calcular métricas de evaluación. | - Accuracy, Precision, Recall y F1-score calculados para cada modelo. | Alta | ✅ |
| HU-035 | Como ML engineer, necesito guardar el mejor modelo como archivo .pkl. | - `models/modelo_calidad_aire.pkl` existe y puede cargarse. | Alta | ✅ |
| HU-036 | Como ML engineer, necesito registrar las métricas en SQL Server. | - Tabla `MetricasModelo` tiene registros con métricas de cada modelo. | Alta | ✅ |
| HU-037 | Como ML engineer, necesito generar la matriz de confusión e importancia de variables. | - Dos gráficos guardados en `reports/img/`. | Alta | ✅ |

---

## Épica 7: Predicciones

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-038 | Como sistema, necesito cargar el modelo entrenado y generar predicciones. | - `scripts/06_generar_predicciones.py` ejecuta sin errores. - Se genera al menos una predicción de ejemplo. | Alta | ✅ |
| HU-039 | Como sistema, necesito guardar las predicciones generadas en SQL Server. | - La tabla `Predicciones` tiene registros insertados desde Python. | Alta | ✅ |
| HU-040 | Como usuario, necesito consultar las últimas predicciones desde SQL Server. | - La consulta de las últimas 20 predicciones funciona correctamente. | Media | ✅ |

---

## Épica 8: Notebook académico

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-041 | Como estudiante, necesito un notebook Jupyter con el proceso completo documentado. | - El notebook tiene al menos 15 secciones. - Cada gráfico tiene interpretación. | Alta | ✅ |
| HU-042 | Como evaluador, necesito que el notebook incluya reflexión ética. | - Al menos 5 dimensiones éticas analizadas. - Lenguaje académico. | Alta | ✅ |
| HU-043 | Como evaluador, necesito que el notebook incluya conclusiones. | - Las conclusiones responden a los objetivos del proyecto. | Alta | ✅ |
| HU-044 | Como desarrollador, necesito que el notebook ejecute sin errores con el dataset de ejemplo. | - Ejecutar todas las celdas no produce errores. | Alta | ✅ |

---

## Épica 9: Documentación

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-045 | Como colaborador, necesito un README completo que explique el proyecto. | - README tiene estructura completa. - Instrucciones de instalación y ejecución claras. | Alta | ✅ |
| HU-046 | Como estudiante, necesito un informe técnico base en Markdown. | - Tiene todas las secciones del informe académico. - Extensión suficiente para convertir a Word/PDF. | Alta | ✅ |
| HU-047 | Como estudiante, necesito un guion para la presentación/video de 5-7 minutos. | - Cubre todas las secciones del proyecto. - Tiene tiempos sugeridos por sección. | Alta | ✅ |
| HU-048 | Como desarrollador, necesito una guía de instalación paso a paso. | - Cualquier persona puede instalar el proyecto siguiendo la guía. | Media | ✅ |

---

## Épica 10: Control de calidad

| ID | Historia de usuario | Criterios de aceptación | Prioridad | Estado |
|---|---|---|---|---|
| HU-049 | Como revisor, necesito verificar que no existan credenciales en el repositorio. | - `git grep -r password` no retorna resultados en código. | Alta | ✅ |
| HU-050 | Como revisor, necesito verificar que solo se usa SQL Server. | - No existe `import sqlite3` en ningún script. | Alta | ✅ |
| HU-051 | Como revisor, necesito que el CHANGE_LOG esté actualizado al cierre. | - Tiene entradas de todas las fases completadas. | Alta | ✅ |
| HU-052 | Como revisor, necesito un commit final limpio en el repositorio. | - `git log` muestra commits ordenados por fase. - `git status` muestra working tree clean. | Media | ✅ |
