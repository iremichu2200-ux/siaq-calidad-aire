# Skill: Ethical AI for Environmental Data — SIAQ

## Propósito
Guía operativa para integrar consideraciones éticas en el desarrollo, documentación y presentación del sistema SIAQ. La ética de IA en datos ambientales es un componente central del proyecto académico y debe aparecer en el notebook, el informe y la presentación.

## Cuándo usar esta skill
- Al redactar la sección de reflexión ética en el notebook.
- Al redactar el capítulo de ética en el informe técnico.
- Al preparar el guion de presentación/video.
- Al revisar el sistema para identificar riesgos éticos.

---

## Dimensiones éticas del proyecto SIAQ

### 1. Uso de datos públicos y privacidad

**Contexto SIAQ:**
Los datos de calidad del aire de REMMAQ y los datos meteorológicos de NASA POWER son datos de dominio público. No contienen información personal identificable.

**Consideraciones:**
- Los datos de estaciones están georreferenciados, pero no identifican personas.
- La agregación por zona puede implicar inferencias sobre calidad de vida de comunidades específicas.
- Se debe citar la fuente original de los datos correctamente.
- No se deben combinar con datos personales sin consentimiento explícito.

**Texto sugerido para el informe:**
> El sistema SIAQ trabaja exclusivamente con datos ambientales de dominio público, lo cual minimiza los riesgos relacionados con privacidad individual. Sin embargo, los análisis por zona o estación pueden derivar en caracterizaciones de áreas residenciales que, si se usaran para decisiones institucionales sin supervisión adecuada, podrían afectar indirectamente a comunidades específicas.

---

### 2. Transparencia del modelo

**Contexto SIAQ:**
Random Forest es un modelo de conjunto que puede ser difícil de interpretar completamente, aunque ofrece la herramienta de importancia de variables.

**Consideraciones:**
- Publicar el análisis de importancia de variables.
- Documentar los hiperparámetros usados.
- Documentar la fuente y período de los datos de entrenamiento.
- Explicar las categorías de calidad del aire y cómo se calculan.
- Hacer el código fuente disponible en GitHub.

**Principios de transparencia a documentar:**
- ¿Con qué datos se entrenó el modelo?
- ¿Qué variables influyen más en las predicciones?
- ¿Cuál es la precisión del modelo y en qué condiciones puede fallar?
- ¿Qué categorías predice y cómo se definieron?

---

### 3. Sesgos y limitaciones

**Tipos de sesgo relevantes para SIAQ:**

| Tipo de sesgo | Descripción | Impacto en SIAQ |
|---|---|---|
| Sesgo de cobertura | No todas las zonas de Quito tienen estaciones | Las predicciones son menos confiables para zonas sin datos |
| Sesgo temporal | Los datos históricos pueden tener brechas | El modelo puede subestimar eventos excepcionales |
| Sesgo de clase | Si hay pocas observaciones de "Peligrosa" | El modelo puede predecir mal en casos extremos |
| Sesgo de equipos | Periodos de falla de sensores | Datos con errores sistemáticos pueden contaminar el entrenamiento |

**Texto sugerido:**
> El modelo fue entrenado con datos de estaciones de monitoreo ubicadas en puntos específicos de Quito. Las zonas sin cobertura de la red REMMAQ tienen mayor incertidumbre en las predicciones. Adicionalmente, eventos climáticos inusuales (erupciones volcánicas, incendios forestales) pueden generar condiciones fuera de la distribución de entrenamiento, reduciendo la confiabilidad de las predicciones.

---

### 4. Riesgos de interpretación automática

**Riesgos identificados:**

- Tomar decisiones de emergencia basadas solo en el modelo sin validación humana.
- Comunicar predicciones como certezas en lugar de estimaciones probabilísticas.
- Usar el modelo para zonas o períodos muy diferentes a los datos de entrenamiento.
- Automatizar alertas sin umbral de confianza mínimo.

**Recomendaciones:**
- Mostrar siempre el nivel de confianza de la predicción cuando sea posible.
- Incluir advertencias explícitas en la interfaz del sistema.
- Establecer un protocolo de validación humana antes de comunicar alertas.

---

### 5. Supervisión humana

**Principio:**
Las predicciones del sistema son apoyo a la decisión, no sustituto del criterio técnico.

**Roles que deben supervisar:**
- Técnicos ambientales con conocimiento del contexto de Quito.
- Autoridades del Municipio del Distrito Metropolitano de Quito.
- Organismos de salud pública para decisiones de alerta ciudadana.

**Texto sugerido:**
> Ninguna predicción del sistema SIAQ debe traducirse directamente en alertas ciudadanas, restricciones vehiculares o decisiones de salud pública sin la revisión de un profesional con competencia técnica en calidad ambiental. El sistema es una herramienta de apoyo, no un decisor autónomo.

---

### 6. Beneficio social y ambiental

**Beneficios potenciales:**
- Alertas tempranas de contaminación para grupos vulnerables (niños, adultos mayores, personas con enfermedades respiratorias).
- Identificación de patrones de contaminación por zona o temporada.
- Apoyo a políticas de restricción vehicular basadas en datos.
- Educación ciudadana sobre calidad del aire.

**Condiciones para que el beneficio sea real:**
- Los datos deben actualizarse regularmente.
- El modelo debe reentrenarse con nuevos datos periódicamente.
- Los resultados deben comunicarse en lenguaje comprensible para la ciudadanía.

---

## Checklist ético del proyecto SIAQ

- [ ] Se citan correctamente las fuentes de datos.
- [ ] No se usan datos personales.
- [ ] Se documenta la importancia de variables del modelo.
- [ ] Se explican los umbrales de categorización de calidad del aire.
- [ ] Se documentan las limitaciones del modelo.
- [ ] Se recomienda supervisión humana para decisiones críticas.
- [ ] El código fuente está disponible para revisión.
- [ ] La reflexión ética aparece en el notebook y en el informe.
- [ ] Se mencionan los sesgos potenciales del sistema.
- [ ] Se menciona el contexto socioambiental de Quito.

---

## Estructura mínima de la reflexión ética (para notebook e informe)

1. Uso de datos públicos y privacidad.
2. Transparencia del modelo predictivo.
3. Sesgos y limitaciones del sistema.
4. Riesgos de interpretación automatizada.
5. Supervisión humana recomendada.
6. Beneficio social y ambiental esperado.
