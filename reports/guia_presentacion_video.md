# Guía de Presentación / Video Explicativo — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Tipo de presentación:** Video explicativo o exposición oral  
**Duración objetivo:** 5 a 7 minutos  
**Audiencia:** Docentes, evaluadores académicos, compañeros de carrera

---

## Objetivo de la presentación

Demostrar el funcionamiento completo del sistema SIAQ: desde la carga y limpieza de datos
ambientales hasta la generación de predicciones con un modelo de aprendizaje automático,
integrando una reflexión ética sobre el uso de inteligencia artificial en contextos de salud
pública. La presentación debe evidenciar dominio técnico y conciencia crítica del sistema.

---

## Distribución de tiempos

| Diapositiva | Tema | Tiempo sugerido |
|---|---|---|
| 1 | Presentación del proyecto | 0:00 – 0:35 |
| 2 | Problema socioambiental | 0:35 – 1:10 |
| 3 | Objetivo del sistema | 1:10 – 1:40 |
| 4 | Arquitectura del sistema | 1:40 – 2:15 |
| 5 | Datos utilizados | 2:15 – 2:50 |
| 6 | Base de datos SQL Server | 2:50 – 3:20 |
| 7 | Análisis exploratorio | 3:20 – 4:00 |
| 8 | Modelo predictivo | 4:00 – 4:45 |
| 9 | Predicciones generadas | 4:45 – 5:20 |
| 10 | Reflexión ética | 5:20 – 5:55 |
| 11 | Conclusiones | 5:55 – 6:25 |
| 12 | Recomendaciones y cierre | 6:25 – 7:00 |

---

## Diapositivas y texto guía

---

### Diapositiva 1 — Presentación del proyecto

**Título:** SIAQ: Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito

**Contenido sugerido:**
- Logo o imagen ambiental de Quito
- Nombre del proyecto
- Autor(es), docente, carrera y fecha
- Universidad

**Texto guía para exponer:**

> "Buenos días / buenas tardes. Mi nombre es Irene Michelle Lozano Bayas y hoy voy a presentar
> el proyecto SIAQ: Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito.
> Este trabajo corresponde a la Maestría en Ciencia de Datos y Máquinas de Aprendizaje con
> mención en Inteligencia Artificial de la Universidad Internacional del Ecuador — UIDE.
>
> SIAQ es un prototipo funcional académico que integra Python, SQL Server y técnicas de
> aprendizaje automático para predecir la categoría de calidad del aire en diferentes
> estaciones de monitoreo de la ciudad de Quito."

---

### Diapositiva 2 — Problema socioambiental

**Título:** ¿Por qué importa la calidad del aire en Quito?

**Contenido sugerido:**
- Estadística clave: 7 millones de muertes prematuras anuales por contaminación (OMS)
- Quito a 2.850 m.s.n.m. — condiciones topográficas particulares
- REMMAQ: Red Metropolitana de Monitoreo Atmosférico
- Foto o mapa de estaciones de monitoreo
- Contaminantes: PM2.5, PM10, CO, NO₂, O₃, SO₂

**Texto guía para exponer:**

> "La contaminación del aire es uno de los problemas ambientales más graves del mundo.
> Según la Organización Mundial de la Salud, causa aproximadamente siete millones de
> muertes prematuras al año.
>
> Quito, por su ubicación andina a 2.850 metros sobre el nivel del mar, su tráfico vehicular
> y su actividad industrial, enfrenta desafíos específicos de calidad del aire. La REMMAQ
> monitorea continuamente niveles de PM2.5, PM10 y otros contaminantes en diferentes zonas
> de la ciudad.
>
> El problema es: ¿podemos anticipar cuándo la calidad del aire va a deteriorarse usando
> datos históricos e inteligencia artificial?"

---

### Diapositiva 3 — Objetivo del sistema

**Título:** ¿Qué hace SIAQ?

**Contenido sugerido:**
- Objetivo general (una oración clara)
- Lista de 4-5 objetivos específicos clave
- Imagen del flujo: datos → limpieza → modelo → predicción

**Texto guía para exponer:**

> "El objetivo principal de SIAQ es desarrollar un prototipo que permita recolectar,
> procesar y analizar datos históricos ambientales de Quito, entrenar un modelo de
> inteligencia artificial y generar predicciones de la categoría de calidad del aire.
>
> El sistema clasifica la calidad en cinco categorías: Buena, Moderada, Mala, Muy mala
> y Peligrosa, siguiendo los umbrales del índice EPA para PM2.5.
>
> Además, SIAQ integra una reflexión ética sobre el uso de IA en problemas que afectan
> la salud pública."

---

### Diapositiva 4 — Arquitectura del sistema

**Título:** ¿Cómo está construido SIAQ?

**Contenido sugerido:**
- Diagrama de arquitectura por módulos (bloques con flechas)
- Stack tecnológico: Python · SQL Server · Scikit-learn · Pandas · Jupyter
- 7 scripts del pipeline (tabla breve)

**Texto guía para exponer:**

> "SIAQ está organizado en un pipeline de 7 scripts Python que ejecutan las etapas del
> sistema de forma modular y ordenada.
>
> Los datos fluyen desde los archivos CSV de muestra hacia el módulo de limpieza,
> luego se integran en una base de datos SQL Server, se analizan visualmente,
> se usa el dataset procesado para entrenar el modelo, y finalmente el modelo
> genera predicciones que también se almacenan en SQL Server.
>
> El stack tecnológico utiliza Python con Pandas para procesamiento, Scikit-learn
> para el aprendizaje automático, SQLAlchemy y pyodbc para la integración con SQL Server,
> y Jupyter Notebook como entorno de análisis académico."

---

### Diapositiva 5 — Datos utilizados

**Título:** ¿Con qué datos trabaja el sistema?

**Contenido sugerido:**
- Tabla de variables (contaminantes + meteorológicas)
- Fuente: REMMAQ Quito (datos simulados para el prototipo)
- Dataset: 910 registros × 17 columnas × 7 estaciones × 2021-2023
- Variable objetivo: categoria_calidad (5 clases)
- Distribución de clases (gráfico de barras)

**Texto guía para exponer:**

> "El sistema trabaja con dos tipos de variables: contaminantes atmosféricos —como PM2.5,
> PM10, monóxido de carbono y dióxido de nitrógeno— y variables meteorológicas como
> temperatura, humedad, velocidad del viento y precipitación.
>
> El dataset de ejemplo contiene 910 registros diarios correspondientes a 7 estaciones
> de monitoreo durante el período 2021 a 2023. Es importante aclarar que los datos
> son simulados con distribuciones estadísticamente plausibles para Quito, ya que el
> prototipo no tiene conexión directa a la API de la REMMAQ.
>
> La variable que el modelo predice es la categoría de calidad del aire, que puede ser
> Buena, Moderada, Mala, Muy mala o Peligrosa."

---

### Diapositiva 6 — Base de datos SQL Server

**Título:** Almacenamiento en SQL Server

**Contenido sugerido:**
- Diagrama de las 6 tablas con relaciones
- Tabla de conteos: Estaciones=7, MedicionesCalidadAire=910, VariablesMeteorologicas=130, MetricasModelo=4, Predicciones=910
- Captura de SSMS o código SQL de validación
- Mención de EjecucionesProceso (auditoría)

**Texto guía para exponer:**

> "Toda la información del sistema se centraliza en una base de datos SQL Server
> llamada SIAQ_CalidadAire. Esta base tiene seis tablas relacionadas entre sí mediante
> llaves primarias y foráneas.
>
> La integración Python-SQL Server se realiza con SQLAlchemy y pyodbc. Los datos se
> insertan desde Python con deduplicación automática, y cada ejecución queda registrada
> en la tabla EjecucionesProceso para garantizar trazabilidad completa.
>
> Al finalizar el pipeline, la base contiene 7 estaciones, 910 mediciones,
> 130 registros meteorológicos y 910 predicciones almacenadas."

---

### Diapositiva 7 — Análisis exploratorio de datos

**Título:** ¿Qué revelan los datos?

**Contenido sugerido:**
- 2-3 gráficos clave del AED:
  - Evolución temporal de PM2.5
  - Promedio por estación
  - Distribución de categorías (desbalance)
- Hallazgos principales en texto breve

**Texto guía para exponer:**

> "El análisis exploratorio generó diez visualizaciones que revelan los patrones
> fundamentales del dataset.
>
> Primero, la evolución temporal muestra que los niveles de PM2.5 y PM10 varían
> a lo largo del período 2021-2023 con algunos picos de contaminación.
>
> Segundo, hay diferencias significativas entre estaciones, lo que refleja la
> heterogeneidad espacial de la contaminación en Quito.
>
> Tercero, y muy importante, el 72.6% de los registros corresponde a la categoría
> 'Moderada', lo que significa que el dataset está muy desbalanceado. Este hallazgo
> define cómo debemos evaluar nuestro modelo."

---

### Diapositiva 8 — Modelo predictivo

**Título:** ¿Cómo predice el sistema?

**Contenido sugerido:**
- Tabla comparativa de 4 modelos (Accuracy + F1-macro)
- Criterio de selección: F1-score macro (no accuracy)
- Modelo seleccionado: Regresión Logística (F1=0.7233, Acc=0.9725)
- Matriz de confusión
- 12 variables predictoras (excluye pm25 por data leakage)

**Texto guía para exponer:**

> "Para encontrar el mejor modelo, entrenamos y comparamos cuatro algoritmos de
> clasificación: Árbol de Decisión, Random Forest, Regresión Logística y KNN.
>
> Usamos el F1-score macro como criterio de selección, y no el accuracy, porque
> con un dataset tan desbalanceado, el accuracy puede ser engañoso: un modelo que
> siempre prediga 'Moderada' tendría 72% de accuracy sin haber aprendido nada.
>
> El modelo ganador fue la Regresión Logística con un F1-macro de 0.7233 y una
> accuracy de 97.25%. Este modelo usa 12 variables predictoras, excluyendo PM2.5
> para evitar data leakage, ya que la variable objetivo fue construida precisamente
> a partir de PM2.5."

---

### Diapositiva 9 — Predicciones generadas

**Título:** Resultados de las predicciones

**Contenido sugerido:**
- Tabla de distribución de predicciones:
  - Moderada: 670 (73.6%)
  - Buena: 164 (18.0%)
  - Mala: 76 (8.4%)
- Confianza promedio: 0.9365
- Gráfico de distribución + histograma de confianza
- Mención de almacenamiento en SQL Server

**Texto guía para exponer:**

> "El sistema generó 910 predicciones aplicando el modelo al dataset completo en modo
> backtest. La distribución refleja el patrón del dataset: el 73.6% de predicciones
> son 'Moderada', el 18% son 'Buena' y el 8.4% son 'Mala'.
>
> La confianza promedio de las predicciones es 0.9365, lo que indica que el modelo
> asigna probabilidades altas a la clase elegida en la mayoría de los casos.
>
> Todas las predicciones fueron almacenadas en SQL Server con trazabilidad completa:
> qué modelo las generó, en qué versión, cuándo, y cuál era la categoría real
> para poder comparar."

---

### Diapositiva 10 — Reflexión ética

**Título:** IA ambiental: responsabilidad y transparencia

**Contenido sugerido:**
- 4-5 dimensiones éticas en lista visual
- Frase destacada: "Las predicciones son estimaciones, no verdades absolutas"
- Advertencia sobre sesgos en clases minoritarias
- Supervisión humana como principio clave

**Texto guía para exponer:**

> "La reflexión ética es una parte fundamental del proyecto SIAQ, porque un sistema
> que predice la calidad del aire puede influir en decisiones de salud pública.
>
> Primero: los datos son simulados, no mediciones reales de la REMMAQ. Esto significa
> que las métricas no reflejan rendimiento en condiciones reales y el sistema no debe
> usarse para decisiones operacionales sin validación con datos reales.
>
> Segundo: el modelo tiene un sesgo hacia la categoría 'Moderada', lo que lo hace
> menos confiable precisamente en las categorías más peligrosas, como 'Muy mala' o
> 'Peligrosa'. Este sesgo debe comunicarse explícitamente.
>
> Tercero: las predicciones del sistema son estimaciones estadísticas basadas en
> patrones históricos. Ninguna predicción debe reemplazar la supervisión de técnicos
> especializados en calidad del aire.
>
> Cuarto: la transparencia sobre las limitaciones del sistema es una obligación ética,
> no un opcional."

---

### Diapositiva 11 — Conclusiones

**Título:** ¿Qué logramos con SIAQ?

**Contenido sugerido:**
- 4-5 conclusiones numeradas en texto breve
- Tabla de entregables completados (pipeline, BD, modelo, predicciones, notebook)
- Estado de fases (check list visual)

**Texto guía para exponer:**

> "SIAQ demuestra que es posible construir un prototipo funcional de análisis predictivo
> ambiental combinando Python, SQL Server y aprendizaje automático.
>
> La primera conclusión es que el pipeline completo es técnicamente funcional y reproducible,
> desde la carga del dato hasta la predicción almacenada en SQL Server.
>
> La segunda es que la selección de métricas importa: el F1-score macro es la métrica
> correcta para datasets desbalanceados, y su uso cambió nuestra decisión de modelo.
>
> La tercera es que la calidad del dato determina el techo del modelo: con solo un
> registro de 'Muy mala' y ninguno de 'Peligrosa', ningún algoritmo puede aprender
> a detectar esas categorías.
>
> Y la cuarta es que la ética no es un añadido al final del informe, sino una dimensión
> del diseño del sistema desde el principio."

---

### Diapositiva 12 — Recomendaciones y cierre

**Título:** ¿Qué sigue para SIAQ?

**Contenido sugerido:**
- 3 recomendaciones por horizonte temporal (corto / mediano / largo plazo)
- Imagen del repositorio GitHub
- Enlace al repositorio (placeholder)
- Agradecimientos y espacio para preguntas

**Texto guía para exponer:**

> "Para escalar SIAQ a un sistema operacional, la primera prioridad es reemplazar
> el dataset simulado con datos reales de la REMMAQ.
>
> A mediano plazo, se recomienda incorporar modelos de series de tiempo como LSTM
> o Prophet para capturar la autocorrelación temporal de los contaminantes, que
> el clasificador actual ignora al tratar cada registro como independiente.
>
> A largo plazo, sería valioso desarrollar un pipeline de reentrenamiento continuo
> y un dashboard interactivo para que técnicos y ciudadanos puedan consultar
> predicciones en tiempo real.
>
> El código del proyecto está disponible en GitHub en: [URL del repositorio].
>
> Muchas gracias por su atención. Quedo disponible para responder preguntas."

---

## Recomendaciones generales para la presentación

### Para video grabado:
1. Mostrar la pantalla del Jupyter Notebook ejecutando al menos una celda.
2. Mostrar SSMS con la tabla `Predicciones` y la consulta de distribución.
3. Mostrar uno o dos gráficos del AED en pantalla completa.
4. Hablar con ritmo moderado — ni demasiado rápido ni demasiado lento.
5. Usar tono profesional pero natural, como si explicaras a un compañero.

### Para presentación presencial:
1. Llevar el repositorio GitHub abierto en el navegador.
2. Preparar el Jupyter Notebook listo para ejecutar la celda de predicciones.
3. Llevar preparadas las respuestas a estas preguntas frecuentes:
   - ¿Por qué Regresión Logística y no Random Forest?
   - ¿Por qué los datos son simulados?
   - ¿Qué pasaría con datos reales de la REMMAQ?
   - ¿Cómo mejorarías el modelo?

### Materiales de apoyo recomendados:
- `notebooks/01_analisis_predictivo_calidad_aire.ipynb` — demostración en vivo
- `reports/img/` — gráficos para las diapositivas
- `database/05_consultas_validacion.sql` — consultas SQL para demostrar BD

---

## Diapositivas sugeridas: diseño visual

Para cada diapositiva se recomienda:
- **Fondo:** blanco o azul oscuro profesional
- **Tipografía:** Inter, Roboto o similar (sans-serif)
- **Colores:** verde (#4CAF50) para categoría Buena, amarillo (#FFC107) para Moderada, naranja (#FF9800) para Mala, rojo (#F44336) para Muy mala
- **Herramienta:** PowerPoint, Canva, Google Slides o Keynote
- **Densidad:** máximo 5-7 líneas de texto por diapositiva; prefiera gráficos e iconos sobre texto

---

*Guión creado como parte de la Fase 8 — Documentación Final del proyecto SIAQ.*  
*Versión: 1.0 | Mayo 2026*
