# Skill: Git Versioning & Changelog — SIAQ

## Propósito
Guía operativa para mantener trazabilidad del proyecto SIAQ mediante Git, mensajes de commit descriptivos y registro de cambios en `CHANGE_LOG.md`.

## Cuándo usar esta skill
- Antes de hacer cualquier commit importante.
- Al finalizar cada fase del proyecto.
- Al actualizar `CHANGE_LOG.md`.
- Al preparar el repositorio para compartir o publicar.

---

## Pasos

### 1. Verificar estado del repositorio

```bash
git status
```

Revisar qué archivos están:
- En rojo (no tracked o modificados sin stage).
- En verde (staged, listos para commit).

### 2. Actualizar CHANGE_LOG.md antes del commit

Siempre registrar en `CHANGE_LOG.md` antes de hacer el commit.

**Formato obligatorio:**

```markdown
## [YYYY-MM-DD HH:MM] Fase X - Nombre de la Fase

### Acción realizada
Descripción clara de lo que se hizo en esta sesión.

### Archivos afectados
- ruta/archivo1.ext — descripción breve
- ruta/archivo2.ext — descripción breve

### Motivo
Explicación del por qué se realizó esta acción.

### Estado
Completado / En progreso / Pendiente

### Siguiente paso
Qué se recomienda hacer en la próxima sesión.
```

### 3. Agregar archivos al stage

**Opción A: Archivos específicos (recomendado)**

```bash
git add CHANGE_LOG.md
git add scripts/03_limpieza_datos.py
git add database/02_crear_tablas.sql
```

**Opción B: Todos los cambios (usar con precaución)**

```bash
git add .
```

> Verificar que `.gitignore` esté bien configurado antes de usar `git add .`

### 4. Verificar qué se va a commitear

```bash
git diff --cached --name-only
```

Confirmar que NO estén incluidos:
- `.env` (credenciales reales)
- `*.pkl` o `*.joblib` (modelos grandes)
- `*.mdf`, `*.ldf`, `*.bak` (archivos de base de datos)
- `data/raw/*` (datos originales)
- `__pycache__/`

### 5. Hacer el commit con mensaje descriptivo

**Convención de mensajes de commit:**

```
tipo: descripción breve en minúsculas

[cuerpo opcional si el cambio requiere más explicación]
```

**Tipos de commit:**

| Tipo | Cuándo usar |
|---|---|
| `chore` | Configuración, setup, estructura de proyecto |
| `feat` | Nueva funcionalidad o script |
| `fix` | Corrección de error |
| `docs` | Documentación (README, informe, etc.) |
| `db` | Scripts de base de datos SQL |
| `refactor` | Mejora de código sin cambiar funcionalidad |
| `test` | Pruebas o datasets de ejemplo |
| `style` | Formato, indentación, sin cambios lógicos |

**Ejemplos de mensajes:**

```bash
git commit -m "chore: inicializa estructura base y trazabilidad del proyecto SIAQ"
git commit -m "db: agrega scripts SQL Server para tablas y procedimientos almacenados"
git commit -m "feat: agrega script de limpieza de datos con variable objetivo"
git commit -m "feat: agrega entrenamiento y comparación de modelos predictivos"
git commit -m "docs: actualiza README con instrucciones de instalación"
git commit -m "test: agrega dataset simulado de 500 registros para pruebas"
```

### 6. Verificar el commit

```bash
git log --oneline -5
```

### 7. Push al remoto (solo si existe remoto configurado)

```bash
# Verificar si hay remoto
git remote -v

# Si existe remoto, hacer push
git push origin main
```

### 8. Si no existe remoto — instrucciones para conectar a GitHub

```bash
# Crear el repositorio en GitHub primero (sin inicializar README)
# Luego ejecutar:

git remote add origin https://github.com/TU_USUARIO/siaq-calidad-aire-sqlserver.git
git branch -M main
git push -u origin main
```

---

## Buenas prácticas

- Un commit por fase completada como mínimo.
- Mensajes de commit en infinitivo o presente: "agrega", "corrige", "actualiza".
- No acumular demasiados cambios en un solo commit.
- Siempre actualizar `CHANGE_LOG.md` antes del commit.
- Revisar `git status` antes y después del commit.
- No forzar push a `main` con `--force` salvo situación excepcional documentada.
- Usar `.gitignore` bien configurado desde el inicio.

---

## Archivos que NUNCA deben estar en el repositorio

```
.env                    # Credenciales reales
data/raw/*              # Datos originales (pueden ser grandes)
data/processed/*        # Datos generados (regenerables)
models/*.pkl            # Modelos entrenados (pueden ser grandes)
__pycache__/            # Cache de Python
.ipynb_checkpoints/     # Checkpoints de Jupyter
*.mdf, *.ldf, *.bak     # Archivos de SQL Server
.venv/, venv/           # Entornos virtuales
```

---

## Errores comunes

| Error | Causa probable | Solución |
|---|---|---|
| Credenciales en commit | `.env` no está en `.gitignore` | Agregar `.env` a `.gitignore` y usar `git rm --cached .env` |
| Commit vacío | No se hizo `git add` | Ejecutar `git add archivos` antes del commit |
| `fatal: not a git repository` | Git no inicializado | Ejecutar `git init` |
| `error: src refspec main does not match` | Branch se llama `master` | Usar `git branch -M main` |
| Archivo sensible ya en historial | Se hizo commit de `.env` | Usar `git filter-branch` o BFG Repo Cleaner |

---

## Checklist de finalización

- [ ] `CHANGE_LOG.md` tiene entrada de la fase actual.
- [ ] No están en stage archivos sensibles (`.env`, `*.pkl`, `data/raw/*`).
- [ ] El mensaje de commit sigue la convención `tipo: descripción`.
- [ ] `git status` muestra working tree clean después del commit.
- [ ] El commit aparece en `git log --oneline`.
- [ ] Si hay remoto: el push fue exitoso.
- [ ] Si no hay remoto: se registraron los comandos para conectarlo.
