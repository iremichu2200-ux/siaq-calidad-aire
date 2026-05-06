# Guía de Instalación — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Versión:** 1.1  
**Última actualización:** 2026-05-06

---

## Requisitos previos

Verificar que el sistema tenga instalados los siguientes componentes antes de continuar:

| Componente | Versión mínima | Dónde obtenerlo |
|---|---|---|
| **Python** | 3.9+ (recomendado 3.11) | python.org |
| **SQL Server** | 2017+ o LocalDB (Express incluye LocalDB) | microsoft.com/sql-server |
| **ODBC Driver for SQL Server** | 17 o 18 | microsoft.com/download |
| **SQL Server Management Studio (SSMS)** | Última versión | aka.ms/ssmsfullsetup |
| **Git** | 2.x | git-scm.com |
| **Visual Studio Code** | Última versión | code.visualstudio.com |
| **Jupyter Notebook** | Incluido en requirements.txt | Se instala con pip |

> **Nota LocalDB:** Si usa SQL Server LocalDB (incluido en VS, VS Code tools o SQL Express),
> el servidor es `(localdb)\MSSQLLocalDB` y no requiere usuario/contraseña (Windows Auth).

---

## Paso 1 — Clonar o descargar el proyecto

**Opción A: Clonar desde GitHub**

```bash
git clone https://github.com/TU_USUARIO/siaq-calidad-aire-sqlserver.git
cd siaq-calidad-aire-sqlserver
```

**Opción B: Descargar ZIP desde GitHub**

1. Ir al repositorio en GitHub.
2. Click en `Code` → `Download ZIP`.
3. Descomprimir en la carpeta de proyectos.
4. Abrir terminal y navegar a la carpeta descomprimida.

---

## Paso 2 — Crear entorno virtual de Python

Se recomienda usar un entorno virtual para aislar las dependencias del proyecto:

```bash
# Crear el entorno virtual
python -m venv venv

# Activar en Windows (CMD o PowerShell)
venv\Scripts\activate

# Activar en macOS / Linux
source venv/bin/activate
```

Verificar que el entorno está activo: el prompt del terminal debe mostrar `(venv)`.

---

## Paso 3 — Instalar dependencias

```bash
pip install -r requirements.txt
```

**Verificar instalación:**

```bash
python -c "import pandas, numpy, sklearn, sqlalchemy, pyodbc, matplotlib, seaborn, joblib; print('Todas las dependencias OK')"
```

---

## Paso 4 — Instalar ODBC Driver para SQL Server

Si aún no está instalado:

**Windows:**
1. Descargar "Microsoft ODBC Driver 17 for SQL Server" desde:
   `https://aka.ms/downloadmsodbcsql`
2. Ejecutar el instalador `.msi` como administrador.
3. Reiniciar el terminal.
4. Verificar:

```python
import pyodbc
print([d for d in pyodbc.drivers() if 'SQL Server' in d])
# Resultado esperado: ['ODBC Driver 17 for SQL Server']
```

---

## Paso 5 — Crear el archivo `.env`

Copiar el archivo de ejemplo y completar con los valores de su entorno:

```bash
# Windows
copy .env.example .env

# macOS / Linux
cp .env.example .env
```

Abrir `.env` con cualquier editor de texto y completar:

### Para SQL Server LocalDB (recomendado para desarrollo local):

```env
SQL_SERVER=(localdb)\MSSQLLocalDB
SQL_DATABASE=SIAQ_CalidadAire
SQL_USER=
SQL_PASSWORD=
SQL_DRIVER=ODBC Driver 17 for SQL Server
SQL_TRUST_SERVER_CERTIFICATE=yes
SQL_ENCRYPT=no
```

### Para SQL Server Express o instancia completa con usuario/contraseña:

```env
SQL_SERVER=localhost\SQLEXPRESS
SQL_DATABASE=SIAQ_CalidadAire
SQL_USER=siaq_user
SQL_PASSWORD=TuContraseñaSegura123!
SQL_DRIVER=ODBC Driver 17 for SQL Server
SQL_TRUST_SERVER_CERTIFICATE=yes
SQL_ENCRYPT=no
```

> **Seguridad:** Nunca incluya contraseñas reales en el repositorio.
> El archivo `.env` ya está en `.gitignore`.

---

## Paso 6 — Configurar SQL Server

### Verificar que el servicio está activo

**Para LocalDB:**
```bash
sqllocaldb info MSSQLLocalDB
sqllocaldb start MSSQLLocalDB
```

**Para SQL Server Express / completo:**
1. Abrir "Administrador de servicios de Windows" (`services.msc`).
2. Verificar que "SQL Server (MSSQLSERVER)" o "SQL Server (SQLEXPRESS)" esté en estado `En ejecución`.
3. Si está detenido, hacer click derecho → Iniciar.

### Habilitar autenticación mixta (solo si usa usuario/contraseña)

1. Abrir SSMS → conectar con Windows Authentication.
2. Click derecho en el servidor → Propiedades → Seguridad.
3. Seleccionar "SQL Server and Windows Authentication mode".
4. Reiniciar el servicio SQL Server.

---

## Paso 7 — Ejecutar scripts SQL en SQL Server

Abrir SSMS (o Azure Data Studio), conectarse al servidor y ejecutar los siguientes
archivos en **este orden exacto**:

```
1. database/01_crear_base_datos.sql   → Crea la base SIAQ_CalidadAire
2. database/02_crear_tablas.sql       → Crea las 6 tablas con PK y FK
3. database/03_indices.sql            → Crea los índices de rendimiento
4. database/04_procedimientos.sql     → Crea los 10 stored procedures
```

**Cómo ejecutar en SSMS:**
1. File → Open → File → seleccionar el script `.sql`.
2. Verificar que la conexión es al servidor correcto.
3. Click en `Execute` (F5).
4. Verificar que el script muestra "Command(s) completed successfully".

---

## Paso 8 — Ejecutar los scripts Python del pipeline

Ejecutar en este orden desde la raíz del proyecto con el entorno virtual activado:

```bash
# 1. Verificar la configuración y conexión
python scripts/01_configuracion.py

# 2. Generar el dataset limpio desde los datos de muestra
python scripts/03_limpieza_datos.py --solo-ejemplo

# 3. Cargar los datos en SQL Server
python scripts/04_integracion_sql_server.py

# 4. Generar visualizaciones del análisis exploratorio
python scripts/07_visualizaciones.py

# 5. Entrenar los modelos y seleccionar el mejor
python scripts/05_entrenamiento_modelo.py

# 6. Generar predicciones y almacenarlas en SQL Server
python scripts/06_generar_predicciones.py
```

**Resultado esperado de cada script:**

| Script | Resultado |
|---|---|
| `01_configuracion.py` | "Configuración cargada correctamente" |
| `03_limpieza_datos.py` | "Dataset guardado: data/processed/dataset_modelo.csv — 910 filas" |
| `04_integracion_sql_server.py` | "Estaciones: 7, Mediciones: 910, Variables met.: 130" |
| `07_visualizaciones.py` | "10 gráficos guardados en reports/img/" |
| `05_entrenamiento_modelo.py` | "Modelo guardado: models/modelo_calidad_aire.pkl" |
| `06_generar_predicciones.py` | "910 predicciones insertadas en dbo.Predicciones" |

---

## Paso 9 — Abrir el notebook académico

```bash
# Opción A: Jupyter Notebook clásico
jupyter notebook notebooks/01_analisis_predictivo_calidad_aire.ipynb

# Opción B: JupyterLab
jupyter lab notebooks/01_analisis_predictivo_calidad_aire.ipynb

# Opción C: VS Code (con extensión Jupyter instalada)
code notebooks/01_analisis_predictivo_calidad_aire.ipynb
```

Para ejecutar todas las celdas: **Kernel → Restart & Run All**

---

## Paso 10 — Validar resultados en SQL Server

Abrir SSMS y ejecutar estas consultas de validación:

```sql
USE SIAQ_CalidadAire;

-- Verificar conteos de cada tabla
SELECT 'Estaciones' AS Tabla, COUNT(*) AS Total FROM dbo.Estaciones
UNION ALL
SELECT 'MedicionesCalidadAire', COUNT(*) FROM dbo.MedicionesCalidadAire
UNION ALL
SELECT 'VariablesMeteorologicas', COUNT(*) FROM dbo.VariablesMeteorologicas
UNION ALL
SELECT 'MetricasModelo', COUNT(*) FROM dbo.MetricasModelo
UNION ALL
SELECT 'Predicciones', COUNT(*) FROM dbo.Predicciones;
```

**Resultado esperado:**

| Tabla | Total |
|---|---|
| Estaciones | 7 |
| MedicionesCalidadAire | 910 |
| VariablesMeteorologicas | 130 |
| MetricasModelo | 4 |
| Predicciones | 910 |

```sql
-- Verificar distribución de predicciones
SELECT CategoriaPredicha, COUNT(*) AS Total
FROM dbo.Predicciones
GROUP BY CategoriaPredicha
ORDER BY Total DESC;
```

**Resultado esperado:** Moderada=670, Buena=164, Mala=76

---

## Solución de problemas comunes

| Problema | Mensaje de error | Causa probable | Solución |
|---|---|---|---|
| **Driver ODBC no encontrado** | `[IM002] Data source name not found` | Driver no instalado | Instalar ODBC Driver 17 for SQL Server |
| **Error de conexión** | `[28000] Login failed` | Usuario/contraseña incorrectos | Verificar `.env`, usar Windows Auth |
| **Servidor no encontrado** | `[08001] Cannot open server` | SQL Server no activo | Iniciar servicio o `sqllocaldb start` |
| **Archivo `.env` no encontrado** | `FileNotFoundError: .env` | No se creó el archivo | `copy .env.example .env` |
| **Dataset no encontrado** | `FileNotFoundError: dataset_modelo.csv` | Script 03 no ejecutado | `python scripts/03_limpieza_datos.py --solo-ejemplo` |
| **Modelo no encontrado** | `FileNotFoundError: modelo_calidad_aire.pkl` | Script 05 no ejecutado | `python scripts/05_entrenamiento_modelo.py` |
| **Error de permisos en SQL** | `EXECUTE permission denied` | Usuario sin permisos | Otorgar permisos o usar Windows Auth |
| **Error de módulo faltante** | `ModuleNotFoundError` | pip no ejecutado / venv no activo | `pip install -r requirements.txt` |
| **Rutas incorrectas en Windows** | `No such file or directory` | Barras invertidas | Usar `Path()` de pathlib o barras `/` |
| **Base de datos no existe** | `Cannot open database 'SIAQ_CalidadAire'` | Scripts SQL no ejecutados | Ejecutar scripts 01-04 en SSMS |

### Error específico de LocalDB en Windows

Si aparece `(localdb)\MSSQLLocalDB` no encontrado:

```bash
# Verificar instancias disponibles
sqllocaldb info

# Iniciar la instancia
sqllocaldb start MSSQLLocalDB

# Verificar estado
sqllocaldb info MSSQLLocalDB
```

### Error de driver en Python

```python
import pyodbc
# Ver todos los drivers instalados
for driver in pyodbc.drivers():
    print(driver)
```

Si no aparece "ODBC Driver 17 for SQL Server", descargarlo desde:
`https://aka.ms/downloadmsodbcsql`
