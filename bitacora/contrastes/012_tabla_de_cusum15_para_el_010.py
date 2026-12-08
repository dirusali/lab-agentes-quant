"""Contraste 012 — Construye la tabla de `cusum_15` que pide la idea 008 (§3, §4) y le pasa el 010.

Lo escribe el implementador (vuelta del 2026-12-05 ~23:10). NO es una prueba del registro:
`cusum_15` ya está medido en la criba (fila 1 de registro_pruebas.csv); volver a correrlo
por `correr.py` sería repetir esa fila. Esto solo reconstruye las mismas filas que ve el motor
(`filas_de_ticker`, mismas 400 acciones, mismo periodo 2016-06-01 a 2024-05-31, mismas
barreras) y les añade `y` e `y_res` exactamente como los contrastes 007/009:

    y     = ret a 5 días / (σ diaria de 20 sesiones hasta D−1 · √5)
    y_res = (ret − β·ret_SPY a 5 días) / mismo denominador, β = beta_60d del motor (hasta D−1)
            recortada a [0, 3], 1 si falta.

`cusum_15` no tiene bandera `ok` (no hay "elegibles"): el control del 010 son todas las filas sin
evento de la sesión, que es lo que el 010 hace cuando no hay `ok`.

    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/012_tabla_de_cusum15_para_el_010.py
"""
from __future__ import annotations

import importlib.util
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path("/opt/lab")
sys.path.insert(0, str(RAIZ))
from criba.motor import (  # noqa: E402
    HORIZONTE, LOOKBACK, RAIZ_DATOS, cargar_diario, cargar_hipotesis, filas_de_ticker,
)

MUESTREO = str(RAIZ / "criba/muestreos/cusum_15.py")
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
TP, SL = 0.8, 1.2
TABLA = Path("/tmp/cortes_cusum15.parquet")
_G: dict = {}


def _init():
    _G["hip"] = cargar_hipotesis(MUESTREO)
    _G["spy"] = cargar_diario("SPY")["Close"].astype(float)


def _uno(t):
    f = filas_de_ticker(t, _G["hip"].instantes, _G["spy"], TP, SL, DESDE, HASTA)
    if f.empty:
        return f
    d = cargar_diario(t)
    c = d["Close"].astype(float)
    sig = np.log(c).diff().rolling(LOOKBACK).std().shift(1)
    spy = _G["spy"].reindex(d.index)
    spy_fwd = spy.shift(-HORIZONTE) / spy - 1.0          # solo para el residuo de la etiqueta
    f = f[["ticker", "sesion", "evento", "ret", "etiqueta", "beta_60d"]].copy()
    esc = sig.reindex(f.sesion).to_numpy() * np.sqrt(HORIZONTE)
    b = f["beta_60d"].clip(0, 3).fillna(1.0).to_numpy()
    f["y"] = f["ret"].to_numpy() / esc
    f["y_res"] = (f["ret"].to_numpy() - b * spy_fwd.reindex(f.sesion).to_numpy()) / esc
    return f


def tabla():
    if TABLA.exists():
        return pd.read_parquet(TABLA)
    tk = sorted(x for x in os.listdir(RAIZ_DATOS) if (Path(RAIZ_DATOS) / x).is_dir())
    tk = tk[:: max(1, len(tk) // 400)][:400]
    with ProcessPoolExecutor(max_workers=7, initializer=_init) as pool:
        D = pd.concat([x for x in pool.map(_uno, tk) if len(x)], ignore_index=True)
    D.to_parquet(TABLA)
    return D


def main():
    D = tabla()
    print("filas %d | eventos %d | sesiones con evento %d | ultima sesion %s"
          % (len(D), int(D.evento.sum()), D.loc[D.evento == 1, "sesion"].nunique(),
             D.sesion.max().date()))
    spec = importlib.util.spec_from_file_location(
        "c010", str(RAIZ / "bitacora/contrastes/010_rho_entre_apuestas_del_mismo_dia.py"))
    c010 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c010)
    print("\n| tabla | medida | quién | ρ entre apuestas del día | e.e. (20 bloques) | sesiones | k medio | amplitud efectiva |")
    print("|---|---|---|---|---|---|---|---|")
    for l in c010.una(str(TABLA)):
        print(l)

    # §4 de la idea: amplitud efectiva en las sesiones con k >= 3, y peso del 5% de sesiones extremas
    x = D.dropna(subset=["y_res"]).copy()
    x["_x"] = x["y_res"] - x.groupby("sesion")["y_res"].transform("mean")
    ev = x[x.evento == 1]
    m = ev.groupby("sesion")["_x"].agg(["mean", "count"])
    m3 = m[m["count"] >= 3]
    v = m3["mean"] ** 2
    top = v.sort_values(ascending=False).iloc[: max(1, int(round(0.05 * len(v))))]
    print("\nsesiones con k>=3: %d de %d con evento | eventos en ellas: %d de %d"
          % (len(m3), len(m), int(m3["count"].sum()), int(m["count"].sum())))
    print("parte de la suma de cuadrados de la media diaria (k>=3) que aportan el 5%% de sesiones: %.1f%%"
          % (100 * top.sum() / v.sum()))


if __name__ == "__main__":
    main()
