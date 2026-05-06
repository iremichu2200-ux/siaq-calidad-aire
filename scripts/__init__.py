"""
Package init for scripts/.

Los scripts están numerados (01_, 02_, 03_…) para legibilidad en el explorador
de archivos, pero Python no permite importar módulos cuyos nombres empiezan por
dígitos con la sintaxis estándar `from scripts.nombre import …`.

Este __init__.py resuelve el problema registrando alias sin prefijo numérico en
sys.modules, de forma que los scripts puedan usar:
    from scripts.configuracion     import CONFIG, logger, …
    from scripts.recoleccion_datos import leer_datos_aire, …
    from scripts.limpieza_datos    import ejecutar_pipeline, …
"""

import importlib.util
import sys
from pathlib import Path

_scripts_dir = Path(__file__).parent

_MODULOS = [
    ("scripts.configuracion",     "01_configuracion.py"),
    ("scripts.recoleccion_datos", "02_recoleccion_datos.py"),
    ("scripts.limpieza_datos",    "03_limpieza_datos.py"),
]


def _registrar(alias: str, nombre_archivo: str) -> None:
    """Carga un módulo desde su archivo y lo registra en sys.modules bajo el alias dado."""
    if alias in sys.modules:
        return
    ruta = _scripts_dir / nombre_archivo
    if not ruta.exists():
        return
    spec = importlib.util.spec_from_file_location(alias, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)


# Registrar los módulos en orden de dependencia:
#   configuracion primero (sin dependencias internas),
#   recoleccion_datos segundo (depende de configuracion).
# limpieza_datos NO se registra aquí porque importa recoleccion_datos, lo cual
# crearía un ciclo de carga durante la inicialización del paquete.
_registrar("scripts.configuracion",     "01_configuracion.py")
_registrar("scripts.recoleccion_datos", "02_recoleccion_datos.py")
