# Criterios de Aceptación del Proyecto SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Última actualización:** 2026-05-05  

---

## Checklist general de aceptación

Estos criterios deben cumplirse para que el proyecto sea considerado completado correctamente como prototipo funcional académico.

### Estructura y configuración

- [ ] El proyecto lee el archivo `contexto_proyecto_siaq_sqlserver.md` como fuente principal de requisitos.
- [ ] Existe estructura de carpetas completa: `data/`, `database/`, `notebooks/`, `scripts/`, `models/`, `reports/`, `docs/`, `.claude/`.
- [ ] Existe `CHANGE_LOG.md` actualizado con entradas de todas las fases completadas.
- [ ] Existen agentes en `.claude/agents/` (mínimo 7 agentes).
- [ ] Existen skills en `.claude/skills/` (mínimo 6 skills).
- [ ] Existe `.env.example` sin credenciales reales.
- [ ] Existe `.gitignore` que excluye `.env`, `*.pkl`, `data/raw/*`, `__pycache__/`.
- [ ] Existe `requirements.txt` con todas las dependencias del proyecto.
- [ ] Existe repositorio Git con historial de commits por fase.

### Base de datos

- [ ] La base de datos usada es **SQL Server**. No existe uso de SQLite ni PostgreSQL.
- [ ] Existen scripts SQL en `database/`.
- [ ] La base de datos tiene exactamente 5 tablas: `Estaciones`, `MedicionesCalidadAire`, `VariablesMeteorologicas`, `MetricasModelo`, `Predicciones`.
- [ ] Todas las tablas tienen llave primaria con `IDENTITY`.
- [ ] Existen llaves foráneas nombradas explícitamente.
- [ ] Existen índices en columnas de consulta frecuente.
- [ ] Existe al menos un procedimiento almacenado con `TRY/CATCH`.
- [ ] Las consultas de validación funcionan correctamente.
- [ ] Existe `database/README_DATABASE.md` con documentación del esquema.

### Pipeline de datos

- [ ] Existen scripts Python en `scripts/`.
- [ ] El script `01_configuracion.py` carga variables desde `.env` correctamente.
- [ ] El script `03_limpieza_datos.py` limpia columnas, fechas, duplicados y nulos.
- [ ] Existe `data/sample/muestra_datos.csv` con al menos 300 registros simulados.
- [ ] Existe `data/processed/dataset_modelo.csv` con el dataset preparado para ML.
- [ ] El dataset final tiene la variable objetivo `categoria_calidad` con 5 clases.
- [ ] Los archivos en `data/raw/` no son modificados por los scripts.

### Integración Python-SQL Server

- [ ] El script `04_integracion_sql_server.py` se conecta a SQL Server correctamente.
- [ ] Los datos se insertan en las tablas correctas de SQL Server.
- [ ] Las credenciales se cargan desde `.env`, no están hardcodeadas.
- [ ] Las inserciones son validadas con consultas de verificación.

### Modelo predictivo

- [ ] El script `05_entrenamiento_modelo.py` entrena correctamente el modelo.
- [ ] Se comparan al menos 3 modelos: Árbol de Decisión, Random Forest y Regresión Logística.
- [ ] El modelo Random Forest es el modelo principal seleccionado.
- [ ] Las métricas (accuracy, precision, recall, F1-score) se calculan correctamente.
- [ ] Las métricas se registran en la tabla `MetricasModelo` de SQL Server.
- [ ] El modelo se guarda como `models/modelo_calidad_aire.pkl`.
- [ ] La matriz de confusión se genera y guarda en `reports/img/`.
- [ ] El gráfico de importancia de variables se genera y guarda en `reports/img/`.
- [ ] No existe data leakage en el proceso de entrenamiento.
- [ ] `random_state=42` está definido en todos los modelos para reproducibilidad.

### Predicciones

- [ ] El script `06_generar_predicciones.py` carga el modelo y genera predicciones.
- [ ] Las predicciones se guardan en la tabla `Predicciones` de SQL Server.
- [ ] Las predicciones pueden consultarse desde SQL Server.

### Visualizaciones

- [ ] El script `07_visualizaciones.py` genera los gráficos principales.
- [ ] Los gráficos se guardan en `reports/img/`.
- [ ] Existen al menos 5 gráficos: evolución de PM2.5, evolución de PM10, contaminación por estación, matriz de correlación, distribución de categorías.

### Notebook académico

- [ ] El notebook `notebooks/01_analisis_predictivo_calidad_aire.ipynb` existe.
- [ ] El notebook ejecuta completamente sin errores con el dataset de ejemplo.
- [ ] El notebook tiene al menos 15 secciones claramente tituladas.
- [ ] Cada gráfico tiene celda Markdown con interpretación.
- [ ] La reflexión ética tiene al menos 5 dimensiones analizadas.
- [ ] Las conclusiones responden explícitamente a los objetivos del proyecto.
- [ ] El notebook no contiene credenciales ni tokens.
- [ ] El lenguaje es español académico.

### Documentación

- [ ] `README.md` está completo y actualizado.
- [ ] `README.md` tiene instrucciones de instalación y ejecución.
- [ ] Existe `reports/informe_tecnico_base.md` con todas las secciones del informe.
- [ ] Existe `reports/guia_presentacion_video.md` con guion de 5-7 minutos.
- [ ] Existe `docs/guia_instalacion.md` con pasos de instalación.
- [ ] Existe `docs/arquitectura.md` con descripción del sistema.

### Seguridad y buenas prácticas

- [ ] No se suben archivos `.env` reales.
- [ ] No se suben contraseñas, tokens ni API keys.
- [ ] No se suben bases de datos `.mdf`, `.ldf`, `.bak`.
- [ ] Los datasets grandes no se versionan (solo `data/sample/`).
- [ ] Los modelos `.pkl` no se versionan en el repositorio.
- [ ] `git status` muestra working tree clean al cierre del proyecto.
- [ ] No se usa SQLite en ninguna parte del código.

---

## Criterios de aceptación por fase

### Fase 0 completada cuando:
- Existe estructura de carpetas completa.
- Existen 7 agentes en `.claude/agents/`.
- Existen 6 skills en `.claude/skills/`.
- Existen todos los archivos de configuración.
- Existe primer commit con mensaje `chore: inicializa estructura base y trazabilidad del proyecto SIAQ`.

### Fase 1 completada cuando:
- Existen 5 scripts SQL en `database/`.
- Todos los scripts ejecutan sin errores en SQL Server.
- Existe `database/README_DATABASE.md`.

### Fase 2 completada cuando:
- Existen scripts de configuración, recolección y limpieza en `scripts/`.
- Existe dataset de ejemplo en `data/sample/`.
- Existe dataset procesado en `data/processed/`.

### Fase 3 completada cuando:
- El script de integración conecta Python a SQL Server.
- Los datos se insertan correctamente en todas las tablas.

### Fase 4 completada cuando:
- El script de visualizaciones genera al menos 5 gráficos.
- Los gráficos están en `reports/img/`.

### Fase 5 completada cuando:
- El modelo Random Forest está entrenado y guardado.
- Las métricas están en SQL Server.
- La matriz de confusión y la importancia de variables están en `reports/img/`.

### Fase 6 completada cuando:
- El script de predicciones funciona correctamente.
- La tabla `Predicciones` de SQL Server tiene registros.

### Fase 7 completada cuando:
- El notebook ejecuta sin errores de inicio a fin.
- Tiene reflexión ética y conclusiones.

### Fase 8 completada cuando:
- README, informe y guion de presentación están completos.

### Fase 9 completada cuando:
- Revisión QA aprueba todos los ítems críticos y altos.
- Commit final realizado.
- Instrucciones de push documentadas.
