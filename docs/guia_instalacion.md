# Guía de Instalación — SIAQ

**Proyecto:** SIAQ — Sistema Inteligente de Análisis Predictivo de la Calidad del Aire en Quito  
**Última actualización:** 2026-05-05  

---

## Requisitos previos

Antes de instalar el proyecto, verificar que el sistema tenga:

| Componente | Versión mínima | Notas |
|---|---|---|
| Python | 3.9+ | Recomendado: 3.11 |
| SQL Server | 2017+ | Express es suficiente para el proyecto |
| ODBC Driver | 17 o 18 | Para SQL Server |
| Git | 2.x | Para clonar y versionar |
| Jupyter Notebook | Incluido en requirements | Se instala con pip |

---

## Paso 1: Clonar o descargar el proyecto

**Opción A: Clonar desde GitHub (si ya está publicado)**

```bash
git clone https://github.com/TU_USUARIO/siaq-calidad-aire-sqlserver.git
cd siaq-calidad-aire-sqlserver
```

**Opción B: Descargar ZIP desde GitHub**

1. Ir al repositorio en GitHub.
2. Click en "Code" → "Download ZIP".
3. Descomprimir en la carpeta de proyectos.
4. Abrir terminal y navegar a la carpeta.

---

## Paso 2: Crear entorno virtual de Python

```bash
# Crear entorno virtual
python -m venv venv

# Activar en Windows
venv\Scripts\activate

# Activar en macOS/Linux
source venv/bin/activate
```

---

## Paso 3: Instalar dependencias

```bash
pip install -r requirements.txt
```

**Verificar instalación:**

```bash
python -c "import pandas, sklearn, sqlalchemy, pyodbc; print('OK')"
```

---

## Paso 4: Instalar ODBC Driver para SQL Server

**Windows:**

1. Descargar "ODBC Driver 17 for SQL Server" desde Microsoft.
2. Ejecutar el instalador `.msi`.
3. Verificar instalación:

```python
import pyodbc
print([x for x in pyodbc.drivers() if 'SQL Server' in x])
```

---

## Paso 5: Configurar SQL Server

### Verificar que SQL Server esté activo

1. Abrir "SQL Server Configuration Manager".
2. Verificar que el servicio "SQL Server (MSSQLSERVER)" esté en estado "Running".
3. Verificar que "SQL Server Browser" esté activo.

### Habilitar autenticación mixta (si se usa usuario y contraseña)

1. Abrir SQL Server Management Studio (SSMS).
2. Click derecho en el servidor → Properties → Security.
3. Seleccionar "SQL Server and Windows Authentication mode".
4. Reiniciar el servicio SQL Server.

### Crear usuario SQL Server (opcional, si no se usa Windows Authentication)

```sql
-- En SSMS, ejecutar como administrador:
CREATE LOGIN siaq_user WITH PASSWORD = 'TuContraseñaSegura123!';
CREATE USER siaq_user FOR LOGIN siaq_user;
ALTER SERVER ROLE sysadmin ADD MEMBER siaq_user;
```

---

## Paso 6: Configurar el archivo `.env`

Copiar el archivo de ejemplo y completar con los valores reales:

```bash
copy .env.example .env
```

Editar `.env` con los datos de conexión:

```env
PROJECT_NAME=SIAQ
APP_ENV=development

SQL_SERVER=localhost
SQL_DATABASE=SIAQ_CalidadAire
SQL_USER=siaq_user
SQL_PASSWORD=TuContraseñaSegura123!
SQL_DRIVER=ODBC Driver 17 for SQL Server
SQL_TRUST_SERVER_CERTIFICATE=yes
SQL_ENCRYPT=no

DATA_RAW_PATH=data/raw
DATA_PROCESSED_PATH=data/processed
DATA_SAMPLE_PATH=data/sample
MODELS_PATH=models
REPORTS_IMG_PATH=reports/img
```

> **Importante:** Nunca subir el archivo `.env` al repositorio. Ya está en `.gitignore`.

---

## Paso 7: Crear la base de datos en SQL Server

Abrir SQL Server Management Studio y ejecutar los scripts en orden:

```bash
# En SSMS, ejecutar estos archivos en orden:
1. database/01_crear_base_datos.sql
2. database/02_crear_tablas.sql
3. database/03_indices.sql
4. database/04_procedimientos.sql
5. database/05_consultas_validacion.sql
```

---

## Paso 8: Agregar datos

**Opción A: Datos reales**

1. Descargar datos de REMMAQ Quito.
2. Descargar datos meteorológicos de NASA POWER.
3. Guardar en `data/raw/calidad_aire_original.csv` y `data/raw/clima_original.csv`.

**Opción B: Dataset de ejemplo (recomendado para pruebas)**

El dataset de ejemplo ya está disponible en `data/sample/muestra_datos.csv`.  
Los scripts están configurados para usar este dataset si no existen datos en `data/raw/`.

---

## Paso 9: Ejecutar el proyecto por fases

```bash
# Fase 2: Configuración y limpieza de datos
python scripts/01_configuracion.py
python scripts/02_recoleccion_datos.py
python scripts/03_limpieza_datos.py

# Fase 3: Integración con SQL Server
python scripts/04_integracion_sql_server.py

# Fase 4-5: Análisis, visualizaciones y modelo
python scripts/07_visualizaciones.py
python scripts/05_entrenamiento_modelo.py

# Fase 6: Predicciones
python scripts/06_generar_predicciones.py
```

---

## Paso 10: Ejecutar el notebook

```bash
# Iniciar Jupyter Notebook
jupyter notebook

# Abrir en el navegador:
# notebooks/01_analisis_predictivo_calidad_aire.ipynb

# Ejecutar todas las celdas: Kernel → Restart & Run All
```

---

## Solución de problemas comunes

| Problema | Causa probable | Solución |
|---|---|---|
| `pyodbc.Error: IM002` | Driver ODBC no instalado | Instalar ODBC Driver 17 for SQL Server |
| `Login failed for user` | Credenciales incorrectas en `.env` | Verificar usuario y contraseña en SSMS |
| `Cannot connect to server` | SQL Server no activo | Iniciar servicio SQL Server |
| `ModuleNotFoundError` | Entorno virtual no activado | Ejecutar `venv\Scripts\activate` |
| `FileNotFoundError` en CSV | Dataset no colocado en `data/raw/` | Usar dataset de ejemplo en `data/sample/` |
| Kernel muere en Jupyter | Dataset muy grande | Usar `data/sample/muestra_datos.csv` |
