"""HIPOTESIS 003: el ancla de la colocacion.

Idea completa en bitacora/ideas/003_ancla_de_la_colocacion.md.

Solo usa el fichero diario (no los minutos). Para cada accion, dia E:

  1. Hueco a la baja: ln(apertura E / cierre E-1) <= -1,5 sigmas diarias
     (sigma de las 20 sesiones ANTERIORES a E), y no peor que -25%.
  2. Volumen de E >= 3 veces su mediana de las 20 sesiones ANTERIORES a E.
  3. Ancla: ln(maximo E / minimo E) <= 1,2 sigmas.
  4. Ancla: |ln(cierre E / apertura E)| <= 0,5 sigmas.
  5. Un E a menos de 10 sesiones del anterior aceptado es una replica.

Dispara la sesion E+1 (entrada al cierre de E+1). Todo lo que decide es del
dia E o anterior.

GEMELO (lo corre el falsador, no el creativo): MODO = "sin_ancla" sustituye
los puntos 3 y 4 por "ln(maximo E / minimo E) > 2,0 sigmas". Es el unico
cambio permitido; todo lo demas queda igual.

Los parametros se fijaron antes de medir y no se tocan.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MODO = "ancla"               # o "sin_ancla" para el gemelo
Z_HUECO = 1.5                # hueco a la baja minimo, en sigmas diarias
HUECO_MAX = np.log(0.75)     # un hueco peor que -25% no cuenta
VOL_MIN = 3.0                # volumen minimo sobre su mediana
RANGO_MAX = 1.2              # ancla: recorrido del dia, en sigmas
CIERRE_MAX = 0.5             # ancla: cierre contra apertura, en sigmas
RANGO_GEMELO = 2.0           # gemelo: recorrido del dia minimo, en sigmas
LOOKBACK = 20
MIN_HIST = 15
REPLICA = 10


def _col(d: pd.DataFrame, nombre: str):
    for c in (nombre, nombre.lower(), nombre.upper()):
        if c in d.columns:
            return d[c].astype(float)
    return None


def instantes(ticker: str, diario: pd.DataFrame, cargar_minutos) -> list:
    """Sesiones E+1 tras un hueco a la baja con volumen en el que el precio se
    queda anclado el resto del dia."""
    o, h = _col(diario, "Open"), _col(diario, "High")
    l, c, v = _col(diario, "Low"), _col(diario, "Close"), _col(diario, "Volume")
    if any(x is None for x in (o, h, l, c, v)) or len(c) < LOOKBACK + 2:
        return []

    # Causal: sigma y mediana con las 20 sesiones ANTERIORES, sin incluir E.
    r = np.log(c).diff()
    sd = r.rolling(LOOKBACK, min_periods=MIN_HIST).std().shift(1)
    med = v.rolling(LOOKBACK, min_periods=MIN_HIST).median().shift(1)

    with np.errstate(divide="ignore", invalid="ignore"):
        hueco = np.log(o / c.shift(1))       # apertura de E contra cierre de E-1
        rango = np.log(h / l)                # recorrido del dia E
        cuerpo = np.log(c / o).abs()         # cierre de E contra apertura de E

    base = ((sd > 0) & (med > 0)
            & (hueco <= -Z_HUECO * sd) & (hueco >= HUECO_MAX)
            & (v >= VOL_MIN * med))
    if MODO == "ancla":
        cand = base & (rango <= RANGO_MAX * sd) & (cuerpo <= CIERRE_MAX * sd)
    else:
        cand = base & (rango > RANGO_GEMELO * sd)
    cand = cand.fillna(False).to_numpy()

    idx = diario.index
    ultimo = None
    salida = []
    for p in np.flatnonzero(cand):
        if ultimo is not None and p - ultimo < REPLICA:
            continue                         # replica del mismo suceso
        ultimo = int(p)
        if p + 1 < len(idx):
            salida.append(idx[p + 1])
    return salida
