"""Contraste secundario de la idea 005 (medida principal segun la idea). NO es una prueba
del registro: usa la misma tabla que la criba, no toca el motor y no se apunta en
registro_pruebas.csv.

Que calcula, para las mismas 400 acciones, periodo y filas que `criba/correr.py`:

  y      = ret / (sig * sqrt(5))          ret a 5 dias del motor, en sigmas de las barreras
  noche  = sum_{k=1..5} ln(O[i+k]/C[i+k-1]) / (sig*sqrt(5))
  dia    = sum_{k=1..5} ln(C[i+k]/O[i+k])   / (sig*sqrt(5))

y para cada una el efecto evento-contra-control DENTRO de la sesion
(`motor.dentro_de_sesion`), en total, en los tramos malos y fuera de ellos.
Ademas la tasa de empates (high y low cruzan las dos barreras el mismo dia) y la
tasa de barreras saltadas por hueco, eventos frente a control.

    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/005_ret_dentro_de_sesion.py
"""
from __future__ import annotations

import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path("/opt/lab")
sys.path.insert(0, str(RAIZ))
from criba.motor import (  # noqa: E402
    HORIZONTE, LOOKBACK, RAIZ_DATOS, TRAMOS_MALOS, cargar_diario, cargar_hipotesis,
    dentro_de_sesion, filas_de_ticker,
)

MUESTREO = str(RAIZ / "criba/muestreos/resultados_calendario.py")
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
TP, SL = 0.8, 1.2
_G: dict = {}


def _init():
    _G["hip"] = cargar_hipotesis(MUESTREO)
    _G["spy"] = cargar_diario("SPY")["Close"].astype(float)


def _uno(t):
    f = filas_de_ticker(t, _G["hip"].instantes, _G["spy"], TP, SL, DESDE, HASTA)
    if f.empty:
        return f
    d = cargar_diario(t)
    o, c = d["Open"].astype(float), d["Close"].astype(float)
    hi, lo = d["High"].astype(float), d["Low"].astype(float)
    sig = np.log(c).diff().rolling(LOOKBACK).std().shift(1)
    pos = {x: i for i, x in enumerate(d.index)}
    noche, dia, emp, hueco = [], [], [], []
    for s in f.sesion:
        i = pos[s]
        esc = float(sig.iloc[i]) * np.sqrt(HORIZONTE)
        oo = o.iloc[i + 1:i + 1 + HORIZONTE].to_numpy()
        cc = c.iloc[i:i + 1 + HORIZONTE].to_numpy()
        noche.append(np.log(oo / cc[:-1]).sum() / esc)
        dia.append(np.log(cc[1:] / oo).sum() / esc)
        px = cc[0]
        arriba, abajo = px * (1 + TP * esc), px * (1 - SL * esc)
        fh = hi.iloc[i + 1:i + 1 + HORIZONTE].to_numpy()
        fl = lo.iloc[i + 1:i + 1 + HORIZONTE].to_numpy()
        e = h = 0
        for k in range(HORIZONTE):
            ta, tb = fh[k] >= arriba, fl[k] <= abajo
            if ta or tb:
                e = int(ta and tb)
                h = int((tb and oo[k] <= abajo) or (ta and not tb and oo[k] >= arriba))
                break
        emp.append(e)
        hueco.append(h)
    f = f[["ticker", "sesion", "evento", "ret", "etiqueta"]].copy()
    f["y"] = f["ret"].to_numpy() / (sig.reindex(f.sesion).to_numpy() * np.sqrt(HORIZONTE))
    f["noche"], f["dia"], f["empate"], f["hueco"] = noche, dia, emp, hueco
    return f


def main():
    tk = sorted(x for x in os.listdir(RAIZ_DATOS) if (Path(RAIZ_DATOS) / x).is_dir())
    tk = tk[:: max(1, len(tk) // 400)][:400]
    with ProcessPoolExecutor(max_workers=7, initializer=_init) as pool:
        D = pd.concat([x for x in pool.map(_uno, tk) if len(x)], ignore_index=True)
    D = D[np.isfinite(D.y)]
    malo = pd.Series(False, index=D.index)
    for a, b in TRAMOS_MALOS:
        malo |= (D.sesion >= pd.Timestamp(a)) & (D.sesion <= pd.Timestamp(b))
    g = D.sesion.values.astype("int64")
    print("filas %d | eventos %d | sesiones con evento %d"
          % (len(D), int(D.evento.sum()), D[D.evento == 1].sesion.nunique()))
    print("\n| medida | tramo | efecto (sigmas) | t agrupado | sesiones que comparan | media eventos | media control |")
    print("|---|---|---|---|---|---|---|")
    for col in ["y", "noche", "dia"]:
        for nom, m in [("todo", np.ones(len(D), bool)), ("tramos malos", malo.values),
                       ("fuera de tramos malos", ~malo.values)]:
            s = D[m]
            b, t, n = dentro_de_sesion(s[col].values, s.evento.values, g[m])
            print("| %s | %s | %+.4f | %+.2f | %d | %+.4f | %+.4f |"
                  % (col, nom, b, t, n, s[s.evento == 1][col].mean(), s[s.evento == 0][col].mean()))
    print("\n| | eventos | control |")
    print("|---|---|---|")
    ev, ct = D[D.evento == 1], D[D.evento == 0]
    print("| stops que son empate (sobre stops) | %.2f%% | %.2f%% |"
          % (100 * ev[ev.etiqueta == -1].empate.mean(), 100 * ct[ct.etiqueta == -1].empate.mean()))
    print("| filas con la primera barrera saltada por hueco | %.2f%% | %.2f%% |"
          % (100 * ev.hueco.mean(), 100 * ct.hueco.mean()))
    print("| varianza de la parte nocturna | %.3f | %.3f |" % (ev.noche.var(), ct.noche.var()))
    print("| varianza de la parte diurna | %.3f | %.3f |" % (ev.dia.var(), ct.dia.var()))
    yr = D.sesion.dt.year
    print("\n| anio | eventos | efecto y dentro de sesion | t |")
    print("|---|---|---|---|")
    for a in sorted(yr.unique()):
        m = (yr == a).values
        s = D[m]
        b, t, n = dentro_de_sesion(s.y.values, s.evento.values, g[m])
        print("| %d | %d | %+.4f | %+.2f |" % (a, int(s.evento.sum()), b, t))


if __name__ == "__main__":
    main()
