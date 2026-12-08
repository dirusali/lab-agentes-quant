"""PLACEBO de la 004: mismo universo, mismas reglas de elegibilidad y el mismo
cupo del 5% en promedio, pero las acciones se eligen por sorteo con semilla fija.
Su aporte en la puerta 2 tiene que salir dentro de +-0,01. Si no, la vara tiene un
sesgo propio con muestreos de cupo y hay que parar.

Carga reversion_cupo.py DESDE SU MISMA CARPETA: copiar los dos juntos.
Idea: bitacora/ideas/004_cupo_diario_de_reversion.md
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "reversion_cupo_base_azar", Path(__file__).with_name("reversion_cupo.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
_m.MODO = "azar"


def instantes(ticker, diario, cargar_minutos):
    return _m.instantes(ticker, diario, cargar_minutos)
