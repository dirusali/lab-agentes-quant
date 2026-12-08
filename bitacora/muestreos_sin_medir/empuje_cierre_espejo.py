"""CONTROL de la hipotesis 001: el mismo filtro, con el empuje COMPRADOR.

Si la idea 001 es cierta (empuje forzado que se devuelve), comprar tras un
empuje comprador tiene que salir PEOR que un dia cualquiera: aporte <= 0 en la
puerta 2. Si este espejo sale tan positivo como el original, lo que mide el
original no es la devolucion del empuje, sino "ultima hora agitada -> largo",
y la idea 001 muere.

Solo se mide si el original pasa la puerta 2. Ver bitacora/ideas/001_empuje_al_cierre.md
"""
from __future__ import annotations

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "empuje_cierre_base", Path(__file__).resolve().parent / "empuje_cierre.py")
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)
_base.SIGNO = +1


def instantes(ticker, diario, cargar_minutos) -> list:
    return _base.instantes(ticker, diario, cargar_minutos)
