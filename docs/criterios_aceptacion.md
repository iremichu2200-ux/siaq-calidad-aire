# Criterios de Aceptación del Proyecto SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Última actualización:** 2026-05-06  
**Estado:** Fase 8 completada — pendiente Fase 9 (QA y cierre)

---

## Checklist general de aceptación

Estos criterios deben cumplirse para que el proyecto sea considerado completado correctamente
como prototipo funcional académico.

### Estructura y configuración

- [x] El proyecto lee el archivo `contexto_proyecto_siaq_sqlserver.md` como fuente principal de requisitos.
- [x] Existe estructura de carpetas completa: `data/`, `database/`, `notebooks/`, `scripts/`, `models/`, `reports/`, `docs/`, `.claude/`.
- [x] Existe `CHANGE_LOG.md` actualizado con entradas de todas las fases completadas.
- [x] Existen agentes en `.claude/agents/` (mínimo 7 agentes).
- [x] Existen skills en `.claude/skills/` (mínimo 6 skills).
- [x] Existe `.env.example` sin credenciales reales.
- [x] Existe `.gitignore` que excluye `.env`, `*.pkl`, `data/raw/*`, `__pycache__/`.
- [x] Existe `requirements.txt` con todas las dependencias del proyecto.
- [x] Existe repositorio Git con historial de commits por fase.

### Base de datos

- [x] La base de datos usada es **SQL Server**. No existe uso de SQLite ni PostgreSQL.
- [x] Existen scripts SQL en `database/`.
- [x] La base de datos tiene exactamente 5 tablas principales: `Estaciones`, `MedicionesCalidadAire`, `VariablesMeteorologicas`, `MetricasModelo`, `Predicciones`.
- [x] Todas las tablas tienen llave primaria con `IDENTITY`.
- [x] Existen llaves foráneas nombradas explícitamente.
- [x] Existen índices en columnas de consulta frecuente.
- [x] Existe al menos un procedimiento almacenado con `TRY/CATCH`.
- [x] Las consultas de validación funcionan correctamente.
- [x] Existe `database/README_DATABASE.md` con documentación del esquema.

### Pipeline de datos

- [x] Existen scripts Python en `scripts/`.
- [x] El script `01_configuracion.py` carga variables desde `.env` correctamente.
- [x] El script `03_limpieza_datos.py` limpia columnas, fechas, duplicados y nulos.
- [x] Existe `data/sample/dataset_calidad_aire_ejemplo.csv` con registros simulados.
- [x] Existe `data/sample/dataset_clima_ejemplo.csv` con registros simulados.
- [x] Existe `data/processed/dataset_modelo.csv` con el dataset preparado para ML.
- [x] El dataset final tiene la variable objetivo `categoria_calidad` con 5 clases.
- [x] Los archivos en `data/raw/` no son modificados por los scripts.

### Integración Python-SQL Server

- [x] El script `04_integracion_sql_server.py` se conecta a SQL Server correctamente.
- [x] Los datos se insertan en las tablas correctas de SQL Server.
- [x] Las credenciales se cargan desde `.env`, no están hardcodeadas.
- [x] Las inserciones son validadas con consultas de verificación.

### Modelo predictivo

- [x] El script `05_entrenamiento_modelo.py` entrena correctamente el modelo.
- [x] Se comparan 4 modelos: Árbol de Decisión, Random Forest, Regresión Logística, KNN.
- [x] El modelo seleccionado (Regresión Logística) tiene el mejor F1-score macro (0.7233).
- [x] Las métricas (accuracy, precision, recall, F1-score) se calculan correctamente.
- [x] Las métricas se registran en la tabla `MetricasModelo` de SQL Server.
- [x] El modelo se guarda como `models/modelo_calidad_aire.pkl`.
- [x] La matriz de confusión se genera y guarda en `reports/img/`.
- [x] Los gráficos de comparación de modelos se generan en `reports/img/`.
- [x] No existe data leakage en el proceso de entrenamiento (`pm25` excluida, imputer fit solo en train).
- [x] `random_state=42` está definido en todos los modelos para reproducibilidad.

### Predicciones

- [x] El script `06_generar_predicciones.py` carga el modelo y genera predicciones.
- [x] Las predicciones se guardan en la tabla `Predicciones` de SQL Server (910 registros).
- [x] Las predicciones pueden consultarse desde SQL Server.
- [x] Existe `data/processed/predicciones_generadas.csv` con 910 predicciones.
- [x] Las predicciones incluyen confianza (`predict_proba` máxima = 0.9365 promedio).
- [x] Existe deduplicación automática por `(FechaPrediccion, IdEstacion, ModeloUtilizado)`.

### Visualizaciones

- [x] El script `07_visualizaciones.py` genera los gráficos principales.
- [x] Los gráficos se guardan en `reports/img/`.
- [x] Existen 10 gráficos: evolución temporal PM2.5/PM10, por estación, mensual, temperatura vs PM2.5, viento vs PM2.5, correlación, distribución categorías, confusion matrix, comparación modelos.

### Notebook académico

- [x] El notebook `notebooks/01_analisis_predictivo_calidad_aire.ipynb` existe.
- [x] El notebook tiene 42 celdas (24 Markdown + 18 código) en formato nbformat 4.
- [x] El notebook tiene 22 secciones claramente tituladas.
- [x] Cada sección de AED tiene código + celda Markdown con interpretación.
- [x] La reflexión ética tiene 6 dimensiones analizadas.
- [x] Las conclusiones responden explícitamente a los objetivos del proyecto.
- [x] El notebook no contiene credenciales ni tokens.
- [x] El lenguaje es español académico.

### Documentación — Fase 8

- [x] `README.md` está completo con 26 secciones y actualizado.
- [x] `README.md` tiene instrucciones de instalación y ejecución.
- [x] Existe `reports/informe_tecnico_base.md` con todas las secciones del informe (17 secciones + 5 anexos).
- [x] Existe `reports/guia_presentacion_video.md` con guion de 5-7 minutos (12 diapositivas).
- [x] Existe `docs/guia_instalacion.md` con pasos de instalación (10 pasos + troubleshooting).
- [x] Existe `docs/arquitectura.md` con descripción completa del sistema (10 secciones).
- [x] Existe `docs/manual_usuario.md` con guía paso a paso para usuarios.
- [x] Existe `docs/manual_tecnico.md` con documentación técnica detallada.
- [x] Existe `docs/fuentes_datos.md` con 10 secciones sobre fuentes y criterios.
- [x] Existe `docs/notebook_academico.md` con documentación del notebook.

### Seguridad y buenas prácticas

- [x] No se suben archivos `.env` reales.
- [x] No se suben contraseñas, tokens ni API keys.
- [x] No se suben bases de datos `.mdf`, `.ldf`, `.bak`.
- [x] Los datasets grandes no se versionan (solo `data/sample/`).
- [x] Los modelos `.pkl` no se versionan en el repositorio.
- [ ] `git status` muestra working tree clean al cierre del proyecto (pendiente Fase 9).
- [x] No se usa SQLite en ninguna parte del código.

---

## Criterios de aceptación por fase

### Fase 0 — ✅ Completada
- [x] Existe estructura de carpetas completa.
- [x] Existen 7+ agentes en `.claude/agents/`.
- [x] Existen 6+ skills en `.claude/skills/`.
- [x] Existen todos los archivos de configuración.
- [x] Existe primer commit con historial.

### Fase 1 — ✅ Completada
- [x] Existen 5 scripts SQL en `database/`.
- [x] Todos los scripts ejecutan sin errores en SQL Server.
- [x] Existe `database/README_DATABASE.md`.

### Fase 2 — ✅ Completada
- [x] Existen scripts de configuración, recolección y limpieza en `scripts/`.
- [x] Existe dataset de ejemplo en `data/sample/`.
- [x] Existe dataset procesado en `data/processed/`.

### Fase 3 — ✅ Completada
- [x] El script de integración conecta Python a SQL Server.
- [x] Los datos se insertan correctamente en todas las tablas (7+910+130 registros).

### Fase 4 — ✅ Completada
- [x] El script de visualizaciones genera 10 gráficos.
- [x] Los gráficos están en `reports/img/`.

### Fase 5 — ✅ Completada
- [x] Los 4 modelos están entrenados y comparados.
- [x] El modelo seleccionado (LR) está guardado como `.pkl`.
- [x] Las métricas están en SQL Server (4 registros en MetricasModelo).
- [x] Los gráficos de evaluación están en `reports/img/`.

### Fase 6 — ✅ Completada
- [x] El script de predicciones funciona correctamente.
- [x] La tabla `Predicciones` de SQL Server tiene 910 registros.
- [x] Existe `data/processed/predicciones_generadas.csv`.

### Fase 7 — ✅ Completada
- [x] El notebook existe y tiene 42 celdas.
- [x] Tiene reflexión ética (6 dimensiones) y conclusiones (5).
- [x] Ejecutable con `Kernel > Restart & Run All`.

### Fase 8 — ✅ Completada
- [x] README, informe técnico, guion de presentación, guía de instalación y documentación adicional completos.
- [x] Commit de documentación realizado.

### Fase 9 — ⬜ Pendiente
- [ ] Revisión QA aprueba todos los ítems críticos.
- [ ] `git status` muestra working tree clean.
- [ ] Commit final realizado.
- [ ] Instrucciones de push documentadas.

---

## Resumen de estado

| Fase | Nombre | Estado |
|---|---|---|
| Fase 0 | Preparación y trazabilidad | ✅ Completada |
| Fase 1 | Base de datos SQL Server | ✅ Completada |
| Fase 2 | Pipeline de datos | ✅ Completada |
| Fase 3 | Integración SQL Server | ✅ Completada |
| Fase 4 | Análisis exploratorio | ✅ Completada |
| Fase 5 | Modelo predictivo | ✅ Completada |
| Fase 6 | Predicciones | ✅ Completada |
| Fase 7 | Notebook académico | ✅ Completada |
| Fase 8 | Documentación final | ✅ Completada |
| Fase 9 | QA y cierre | ⬜ Pendiente |
