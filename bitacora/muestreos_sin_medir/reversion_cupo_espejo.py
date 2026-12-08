"""ESPEJO de la 004: el 5% de ARRIBA (las que mas han subido hoy sin noticia,
por encima del SPY). Si la 004 mide reversion, comprar estas tiene que dar aporte
<= 0. Si da >= la mitad del aporte original, la 004 esta muerta.

Carga reversion_cupo.py DESDE SU MISMA CARPETA: copiar los dos juntos.
Idea: bitacora/ideas/004_cupo_diario_de_reversion.md
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "reversion_cupo_base_techo", Path(__file__).with_name("reversion_cupo.py"))
_m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_m)
_m.MODO = "techo"


def instantes(ticker, diario, cargar_minutos):
    return _m.instantes(ticker, diario, cargar_minutos)
