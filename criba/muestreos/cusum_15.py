"""REFERENCIA: el CUSUM que usa el sistema actual, a 1,5 sigmas diarias.

No es una hipótesis nueva. Es la vara contra la que se compara todo lo demás:
si una idea nueva no supera esto, no aporta.

Un fichero de muestreo solo tiene que definir `instantes()`, que devuelve las
fechas en las que la hipótesis dice "aquí hay que mirar". Todo lo demás -las
variables, las etiquetas, el control, las tres puertas- lo pone el motor, igual
para todas las hipótesis.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

SIGMAS = 1.5
BARRAS_DIA = 400
FACTOR_MINUTO = 0.75      # las velas de un minuto solo traen el 75% del volumen
LOOKBACK = 20
MIN_CIERRES = 9
HISTORIA_MAX = 400


def _barras_dolar(m: pd.DataFrame, umbral: float) -> pd.DataFrame:
    """Agrupa minutos hasta completar `umbral` dolares. La barra cierra al
    PASARSE del umbral, no al tocarlo."""
    if m.empty or umbral <= 0:
        return pd.DataFrame()
    tp = (m["High"].astype(float) + m["Low"].astype(float) + m["Close"].astype(float)) / 3
    dv = (tp * m["Volume"].astype(float)).to_numpy()
    ids, cum, b = np.empty(len(dv), dtype=np.int64), 0.0, 0
    for i, x in enumerate(dv):
        cum += float(x)
        ids[i] = b
        if cum >= umbral:
            b += 1
            cum = 0.0
    out = m.assign(_b=ids).groupby("_b").agg(Close=("Close", "last"))
    return out


def instantes(ticker: str, diario: pd.DataFrame, cargar_minutos) -> list:
    """Devuelve las sesiones en las que el CUSUM dispara."""
    c = diario["Close"].astype(float)
    dv = c * diario["Volume"].astype(float)
    med = dv.rolling(LOOKBACK).median().shift(1)      # causal
    k = SIGMAS * np.sqrt(BARRAS_DIA)

    salida = []
    for dia in diario.index:
        mm = float(med.get(dia, np.nan))
        if not (np.isfinite(mm) and mm > 0):
            continue
        m = cargar_minutos(ticker, dia)
        if m is None or m.empty:
            continue
        umbral = max(mm * FACTOR_MINUTO / BARRAS_DIA, 100_000.0)
        b = _barras_dolar(m, umbral)
        if len(b) < 12:
            continue
        # CUSUM sobre retornos estandarizados, con sigma calculada solo con el
        # pasado: una señal de la mañana no puede depender de la tarde.
        logs, sp, sn = [], 0.0, 0.0
        for px in b["Close"].astype(float).to_numpy():
            if not (np.isfinite(px) and px > 0):
                continue
            lc = float(np.log(px))
            if len(logs) >= MIN_CIERRES:
                s = float(np.std(np.diff(np.array(logs)), ddof=1))
                if s > 1e-12:
                    x = (lc - logs[-1]) / s
                    sp, sn = max(0.0, sp + x), min(0.0, sn + x)
                    if sp >= k or sn <= -k:
                        salida.append(dia)
                        break
            logs.append(lc)
            if len(logs) > HISTORIA_MAX:
                logs = logs[-300:]
    return salida
