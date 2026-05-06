# Plan Maestro del Proyecto SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Tipo:** Prototipo funcional académico  
**Horas totales:** 340 horas  
**Última actualización:** 2026-05-06  

---

## Estado general del proyecto

| Fase | Nombre | Estado | Completado |
|---|---|---|---|
| Fase 0 | Preparación del entorno y trazabilidad | ✅ Completado | 2026-05-05 |
| Fase 1 | Diseño técnico y base de datos SQL Server | ✅ Completado | 2026-05-05 |
| Fase 2 | Pipeline de datos | ✅ Completado | 2026-05-05 |
| Fase 3 | Integración con SQL Server | ✅ Completado | 2026-05-05 |
| Fase 4 | Análisis exploratorio y visualizaciones | ✅ Completado | 2026-05-05 |
| Fase 5 | Modelo predictivo | ✅ Completado | 2026-05-05 |
| Fase 6 | Predicciones y almacenamiento de resultados | ✅ Completado | 2026-05-06 |
| Fase 7 | Notebook académico | ✅ Completado | 2026-05-06 |
| Fase 8 | Documentación final | ✅ Completado | 2026-05-06 |
| Fase 9 | Revisión QA y cierre | ✅ Completado | 2026-05-06 |

---

## FASE 0: Preparación del entorno y trazabilidad

**Objetivo:** Preparar estructura base, agentes, skills, changelog, git y configuración inicial.

**Horas estimadas:** 15 horas

### Entregables

| Entregable | Archivo | Estado |
|---|---|---|
| Estructura de carpetas | Todos los directorios | ✅ |
| Agentes creados | `.claude/agents/*.md` | ✅ |
| Skills creadas | `.claude/skills/*.md` | ✅ |
| CHANGE_LOG | `CHANGE_LOG.md` | ✅ |
| README inicial | `README.md` | ✅ |
| .gitignore | `.gitignore` | ✅ |
| .env.example | `.env.example` | ✅ |
| requirements.txt | `requirements.txt` | ✅ |
| Repositorio Git | `.git/` | ✅ |
| Primer commit | — | ✅ |

---

## FASE 1: Diseño técnico y base de datos SQL Server

**Objetivo:** Diseñar e implementar la estructura completa de la base de datos `SIAQ_CalidadAire`.

**Horas estimadas:** 40 horas  
**Agente responsable:** `sql-server-architect`  
**Skill de referencia:** `sql-server-development`

### Entregables

| Entregable | Archivo | Estado |
|---|---|---|
| Script creación BD | `database/01_crear_base_datos.sql` | ✅ |
| Script tablas | `database/02_crear_tablas.sql` | ✅ |
| Script índices | `database/03_indices.sql` | ✅ |
| Script procedimientos | `database/04_procedimientos.sql` | ✅ |
| Script consultas validación | `database/05_consultas_validacion.sql` | ✅ |
| Documentación BD | `database/README_DATABASE.md` | ✅ |

### Tablas requeridas

- `Estaciones`
- `MedicionesCalidadAire`
- `VariablesMeteorologicas`
- `MetricasModelo`
- `Predicciones`

---

## FASE 2: Pipeline de datos

**Objetivo:** Preparar scripts de carga, limpieza y procesamiento de datos.

**Horas estimadas:** 45 horas  
**Agente responsable:** `data-engineer`  
**Skill de referencia:** `python-data-pipeline`

### Entregables

| Entregable | Archivo | Estado |
|---|---|---|
| Script configuración | `scripts/01_configuracion.py` | ✅ |
| Script recolección | `scripts/02_recoleccion_datos.py` | ✅ |
| Script limpieza | `scripts/03_limpieza_datos.py` | ✅ |
| Package init (fix imports) | `scripts/__init__.py` | ✅ |
| Dataset ejemplo aire | `data/sample/dataset_calidad_aire_ejemplo.csv` | ✅ |
| Dataset ejemplo clima | `data/sample/dataset_clima_ejemplo.csv` | ✅ |
| Dataset procesado | `data/processed/dataset_modelo.csv` | ⬜ (generado al ejecutar `03_limpieza_datos.py`) |

---

## FASE 3: Integración con SQL Server

**Objetivo:** Conectar Python con SQL Server y cargar datos limpios.

**Horas estimadas:** 35 horas  
**Agente responsable:** `data-engineer` + `sql-server-architect`  
**Skill de referencia:** `python-data-pipeline`

### Entregables

| Entregable | Archivo | Estado |
|---|---|---|
| Script integración | `scripts/04_integracion_sql_server.py` | ✅ |
| Validación post-carga | `database/05_consultas_validacion.sql` — Sección G | ✅ |
| Sección README | README.md — Integración con SQL Server | ✅ |
| Inserción de estaciones | SQL Server: tabla `Estaciones` (requiere BD activa) | ⬜ (listo para ejecutar) |
| Inserción de mediciones | SQL Server: tabla `MedicionesCalidadAire` (requiere BD activa) | ⬜ (listo para ejecutar) |
| Inserción datos meteorológicos | SQL Server: tabla `VariablesMeteorologicas` (requiere BD activa) | ⬜ (listo para ejecutar) |

---

## FASE 4: Análisis exploratorio y visualizaciones

**Objetivo:** Crear gráficos y análisis estadístico de los datos.

**Horas estimadas:** 45 horas  
**Agente responsable:** `data-engineer` + `notebook-author`  
**Skill de referencia:** `academic-notebook-writing`

### Entregables

| Entregable | Archivo | Estado |
|---|---|---|
| Script visualizaciones | `scripts/07_visualizaciones.py` | ✅ |
| Gráfico PM2.5 temporal | `reports/img/evolucion_pm25.png` | ✅ |
| Gráfico PM10 temporal | `reports/img/evolucion_pm10.png` | ✅ |
| Gráfico promedio PM2.5 por estación | `reports/img/promedio_pm25_estacion.png` | ✅ |
| Gráfico promedio PM10 por estación | `reports/img/promedio_pm10_estacion.png` | ✅ |
| Promedio mensual PM2.5 | `reports/img/promedio_mensual_pm25.png` | ✅ |
| Promedio mensual PM10 | `reports/img/promedio_mensual_pm10.png` | ✅ |
| Relación temperatura vs PM2.5 | `reports/img/relacion_temperatura_pm25.png` | ✅ |
| Relación viento vs PM2.5 | `reports/img/relacion_viento_pm25.png` | ✅ |
| Matriz de correlación | `reports/img/matriz_correlacion.png` | ✅ |
| Distribución de categorías | `reports/img/distribucion_categoria_calidad_aire.png` | ✅ |
| Documentación AED | `docs/analisis_exploratorio.md` | ✅ |

---

## FASE 5: Modelo predictivo

**Objetivo:** Entrenar, comparar y evaluar modelos de clasificación.

**Horas estimadas:** 55 horas  
**Agente responsable:** `ml-engineer`  
**Skill de referencia:** `machine-learning-workflow`

### Entregables

| Entregable | Archivo | Estado |
|---|---|---|
| Script entrenamiento | `scripts/05_entrenamiento_modelo.py` | ✅ |
| Modelo guardado | `models/modelo_calidad_aire.pkl` | ✅ |
| Metadata del modelo | `models/metadata_modelo_calidad_aire.json` | ✅ |
| Documentación ML | `docs/modelo_predictivo.md` | ✅ |
| Matriz de confusión | `reports/img/matriz_confusion_modelo.png` | ✅ |
| Comparación accuracy | `reports/img/comparacion_modelos_accuracy.png` | ✅ |
| Comparación F1 | `reports/img/comparacion_modelos_f1.png` | ✅ |
| Importancia de variables | `reports/img/importancia_variables.png` | N/A (mejor modelo: Regresión Logística) |
| Métricas en SQL Server | Tabla `MetricasModelo` (4 filas) | ✅ |

---

## FASE 6: Predicciones y almacenamiento

**Objetivo:** Generar predicciones y guardarlas en SQL Server.

**Horas estimadas:** 30 horas  
**Agente responsable:** `ml-engineer`  
**Skill de referencia:** `machine-learning-workflow`

### Entregables

| Entregable | Archivo | Estado |
|---|---|---|
| Script predicciones | `scripts/06_generar_predicciones.py` | ✅ |
| Documentación predicciones | `docs/predicciones.md` | ✅ |
| CSV de predicciones | `data/processed/predicciones_generadas.csv` (910 filas) | ✅ |
| Predicciones en SQL Server | Tabla `Predicciones` (910 registros) | ✅ |
| Consultas validación SQL | `database/05_consultas_validacion.sql` — Sección H | ✅ |

---

## FASE 7: Notebook académico

**Objetivo:** Crear notebook completo como entregable académico.

**Horas estimadas:** 35 horas  
**Agente responsable:** `notebook-author`  
**Skill de referencia:** `academic-notebook-writing` + `ethical-ai-environmental-data`

### Entregables

| Entregable | Archivo | Estado |
|---|---|---|
| Notebook completo | `notebooks/01_analisis_predictivo_calidad_aire.ipynb` | ✅ |
| Documentación notebook | `docs/notebook_academico.md` | ✅ |

---

## FASE 8: Documentación final

**Objetivo:** Crear documentación completa para GitHub y entrega académica.

**Horas estimadas:** 25 horas  
**Agente responsable:** `documentation-writer`

### Entregables

| Entregable | Archivo | Estado |
|---|---|---|
| README completo (26 secciones) | `README.md` | ✅ |
| Informe técnico (17 secciones + 5 anexos) | `reports/informe_tecnico_base.md` | ✅ |
| Guion presentación (12 diapositivas) | `reports/guia_presentacion_video.md` | ✅ |
| Guía instalación (10 pasos) | `docs/guia_instalacion.md` | ✅ |
| Arquitectura extendida | `docs/arquitectura.md` | ✅ |
| Manual de usuario | `docs/manual_usuario.md` | ✅ |
| Manual técnico | `docs/manual_tecnico.md` | ✅ |
| Fuentes de datos extendido | `docs/fuentes_datos.md` | ✅ |
| Criterios de aceptación actualizados | `docs/criterios_aceptacion.md` | ✅ |
| Documentación notebook | `docs/notebook_academico.md` | ✅ |

---

## FASE 9: Revisión QA y cierre

**Objetivo:** Validar calidad, seguridad, estructura y coherencia. Commit final.

**Horas estimadas:** 15 horas  
**Agente responsable:** `qa-reviewer`  
**Skill de referencia:** `git-versioning-changelog`

### Entregables

| Entregable | Resultado esperado | Estado |
|---|---|---|
| Revisión de credenciales | Sin credenciales expuestas | ✅ |
| Revisión de SQL Server | Solo SQL Server usado (19 referencias, 0 SQLite, 0 PostgreSQL) | ✅ |
| Revisión de documentación | README y CHANGE_LOG completos | ✅ |
| Validación funcional de scripts | Scripts 02, 03, 05, 06, 07 ejecutan correctamente | ✅ |
| Validación SQL Server | Tablas validadas (Est=7, Med=910, Clima=130, Pred=910) | ✅ |
| Reporte de cierre QA | `docs/reporte_cierre_qa.md` creado | ✅ |
| Commit final | Proyecto completo versionado | ✅ |
| Push a GitHub | Comandos documentados (sin remoto configurado) | ✅ |

---

## Resumen de horas por fase

| Fase | Nombre | Horas |
|---|---:|---:|
| Fase 0 | Preparación y trazabilidad | 15 |
| Fase 1 | Base de datos SQL Server | 40 |
| Fase 2 | Pipeline de datos | 45 |
| Fase 3 | Integración SQL Server | 35 |
| Fase 4 | Análisis exploratorio | 45 |
| Fase 5 | Modelo predictivo | 55 |
| Fase 6 | Predicciones | 30 |
| Fase 7 | Notebook académico | 35 |
| Fase 8 | Documentación final | 25 |
| Fase 9 | QA y cierre | 15 |
| **Total** | | **340** |
