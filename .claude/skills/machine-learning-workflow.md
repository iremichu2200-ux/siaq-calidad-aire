# Skill: Machine Learning Workflow — SIAQ

## Propósito
Guía operativa para construir el pipeline de machine learning del proyecto SIAQ: desde la preparación del dataset hasta el guardado del modelo y el registro de métricas en SQL Server.

## Cuándo usar esta skill
- Al crear o modificar `scripts/05_entrenamiento_modelo.py`.
- Al crear o modificar `scripts/06_generar_predicciones.py`.
- Al desarrollar la sección de ML del notebook.
- Al evaluar o comparar modelos.

---

## Pasos

### 1. Crear variable objetivo (si no fue creada en pipeline de datos)

```python
def clasificar_calidad(pm25):
    """Clasifica calidad del aire según umbrales EPA para PM2.5 (µg/m³)."""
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
```

### 2. Seleccionar features (sin data leakage)

```python
# Features predictoras — NO incluir la variable objetivo ni proxies de ella
FEATURES = [
    "pm10", "co", "no2", "o3", "so2",
    "temperatura", "humedad", "velocidad_viento",
    "precipitacion", "radiacion_solar"
]
TARGET = "categoria_calidad"

# Verificar que todas las features existan
features_disponibles = [f for f in FEATURES if f in df.columns]
print(f"Features disponibles: {features_disponibles}")

X = df[features_disponibles].copy()
y = df[TARGET].copy()

# Verificar balance de clases
print("Distribución de clases:")
print(y.value_counts())
```

### 3. Tratar valores nulos en features

```python
from sklearn.impute import SimpleImputer

imputer = SimpleImputer(strategy="median")
X_imputado = imputer.fit_transform(X)
X = pd.DataFrame(X_imputado, columns=features_disponibles)
```

### 4. Dividir dataset en entrenamiento y prueba

```python
from sklearn.model_selection import train_test_split

# IMPORTANTE: siempre fijar random_state para reproducibilidad
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42,
    stratify=y  # Mantener proporción de clases
)

print(f"Entrenamiento: {len(X_train)} registros")
print(f"Prueba: {len(X_test)} registros")
```

### 5. Entrenar y comparar modelos

```python
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report

# Definir modelos
modelos = {
    "Arbol de Decision": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(n_estimators=100, random_state=42),
    "Regresion Logistica": Pipeline([
        ("scaler", StandardScaler()),
        ("clf", LogisticRegression(max_iter=1000, random_state=42))
    ]),
    "KNN": Pipeline([
        ("scaler", StandardScaler()),
        ("clf", KNeighborsClassifier(n_neighbors=5))
    ])
}

resultados = {}
for nombre, modelo in modelos.items():
    modelo.fit(X_train, y_train)
    y_pred = modelo.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    resultados[nombre] = {"modelo": modelo, "accuracy": acc, "y_pred": y_pred}
    print(f"{nombre}: Accuracy = {acc:.4f}")
```

### 6. Calcular métricas completas del mejor modelo

```python
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix

# Seleccionar mejor modelo
mejor_nombre = max(resultados, key=lambda k: resultados[k]["accuracy"])
mejor_modelo = resultados[mejor_nombre]["modelo"]
y_pred_mejor = resultados[mejor_nombre]["y_pred"]

# Calcular métricas
accuracy = accuracy_score(y_test, y_pred_mejor)
precision = precision_score(y_test, y_pred_mejor, average="macro", zero_division=0)
recall = recall_score(y_test, y_pred_mejor, average="macro", zero_division=0)
f1 = f1_score(y_test, y_pred_mejor, average="macro", zero_division=0)

print(f"Modelo seleccionado: {mejor_nombre}")
print(f"Accuracy:  {accuracy:.4f}")
print(f"Precision: {precision:.4f}")
print(f"Recall:    {recall:.4f}")
print(f"F1-Score:  {f1:.4f}")
```

### 7. Generar y guardar matriz de confusión

```python
import matplotlib.pyplot as plt
import seaborn as sns

etiquetas = sorted(y.unique())
cm = confusion_matrix(y_test, y_pred_mejor, labels=etiquetas)

plt.figure(figsize=(8, 6))
sns.heatmap(cm, annot=True, fmt="d", cmap="Blues",
            xticklabels=etiquetas, yticklabels=etiquetas)
plt.title(f"Matriz de Confusión — {mejor_nombre}")
plt.ylabel("Valor Real")
plt.xlabel("Valor Predicho")
plt.tight_layout()
plt.savefig("reports/img/matriz_confusion.png", dpi=150, bbox_inches="tight")
plt.show()
```

### 8. Guardar modelo con joblib

```python
import joblib
import os

os.makedirs("models", exist_ok=True)
ruta_modelo = "models/modelo_calidad_aire.pkl"
joblib.dump(mejor_modelo, ruta_modelo)
print(f"Modelo guardado en: {ruta_modelo}")
```

### 9. Registrar métricas en SQL Server

```python
import pandas as pd
from datetime import datetime

metricas_df = pd.DataFrame([{
    "Modelo": mejor_nombre,
    "Accuracy": round(accuracy, 4),
    "PrecisionScore": round(precision, 4),
    "Recall": round(recall, 4),
    "F1Score": round(f1, 4),
    "Observacion": f"Entrenado con {len(X_train)} registros. Test size: 20%. Features: {', '.join(features_disponibles)}",
    "FechaEntrenamiento": datetime.now()
}])

metricas_df.to_sql("MetricasModelo", engine, if_exists="append", index=False)
print("Métricas registradas en SQL Server.")
```

### 10. Cargar modelo para predicciones

```python
modelo_cargado = joblib.load("models/modelo_calidad_aire.pkl")

# Ejemplo de predicción
nuevo_registro = pd.DataFrame([{
    "pm10": 45.0, "co": 1.2, "no2": 20.0, "o3": 30.0, "so2": 5.0,
    "temperatura": 18.0, "humedad": 65.0, "velocidad_viento": 3.5,
    "precipitacion": 0.0, "radiacion_solar": 250.0
}])

prediccion = modelo_cargado.predict(nuevo_registro)
print(f"Calidad del aire predicha: {prediccion[0]}")
```

---

## Buenas prácticas

- Siempre usar `random_state=42` para reproducibilidad.
- Usar `stratify=y` en `train_test_split` para mantener proporción de clases.
- Nunca incluir la variable objetivo como feature.
- Nunca usar `pm25` directamente como feature si es la base de la variable objetivo.
- Escalar datos para modelos que lo requieren (KNN, Logistic Regression).
- Comparar al menos 3 modelos antes de seleccionar el definitivo.
- Registrar todas las métricas en SQL Server, no solo imprimirlas.
- Documentar qué features se usaron en la observación de la métrica.

---

## Errores comunes

| Error | Causa probable | Solución |
|---|---|---|
| `Data leakage` | Incluir `pm25` como feature siendo base del target | Excluir `pm25` de las features |
| `ValueError: Unknown label type` | Target no es categórico | Convertir con `.astype(str)` |
| `ConvergenceWarning` en Logistic Regression | `max_iter` insuficiente | Aumentar `max_iter=1000` o más |
| `Accuracy = 1.0` perfecto | Data leakage | Revisar features incluidas |
| `FileNotFoundError` al guardar modelo | Carpeta `models/` no existe | Usar `os.makedirs("models", exist_ok=True)` |

---

## Checklist de finalización

- [ ] La variable objetivo tiene exactamente 5 categorías.
- [ ] No existe data leakage: `pm25` no es feature directa.
- [ ] Se compararon al menos 3 modelos.
- [ ] El modelo seleccionado tiene accuracy > 60% con datos reales.
- [ ] Las métricas están en SQL Server en tabla `MetricasModelo`.
- [ ] El modelo `.pkl` se guarda en `models/`.
- [ ] La matriz de confusión se guarda en `reports/img/`.
- [ ] El modelo puede cargarse y hacer predicciones nuevas.
- [ ] `random_state=42` está definido en todos los modelos.
