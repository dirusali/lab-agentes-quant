"""Medida preregistrada de la idea 009 (calma residual semanal). Lo escribe el implementador.

NO es una prueba del registro: reconstruye la misma tabla que `criba/correr.py` (misma
`filas_de_ticker`, mismas 400 acciones, 2016-06-01 a 2024-05-31, barreras 0,8/1,2), no toca el
motor, no se apunta en registro_pruebas.csv. Copia el patron de 009_cortes_de_la_007.py.

Lo que pide la idea (§4):
  - medida que decide: contraste de y = ret/(sig*sqrt5) de las marcadas frente a las DEMAS
    ELEGIBLES de la misma sesion (elegible = tiene volatilidad residual valida ese lunes en
    `_tranquilas()`). El motor compara con todas las filas sin evento, incluidas las no
    elegibles y, en los dias que no son lunes, nada (esas sesiones no tienen eventos).
  - muerte: efecto <= +0,010 sigmas, o t < 1,79, o tramos malos negativos con t < -1, o mas de
    la mitad del efecto en un solo anio.
  - prediccion lateral: tramos malos >= tramos buenos.
  - control de beta (§5): y_res (quitando beta*SPY a 5 dias) y el contraste con beta como
    covariable dentro de la sesion.

    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/014_medida_de_la_009.py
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
    dentro_de_sesion, filas_de_ticker, ols_agrupado,
)

MUESTREO = str(RAIZ / "criba/muestreos/calma_residual.py")
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
TP, SL = 0.8, 1.2
TABLA = Path("/tmp/medida_009.parquet")
_G: dict = {}


def _init():
    _G["hip"] = cargar_hipotesis(MUESTREO)
    _G["spy"] = cargar_diario("SPY")["Close"].astype(float)


def _uno(t):
    hip = _G["hip"]
    f = filas_de_ticker(t, hip.instantes, _G["spy"], TP, SL, DESDE, HASTA)
    if f.empty:
        return f
    d = cargar_diario(t)
    c = d["Close"].astype(float)
    sig = np.log(c).diff().rolling(LOOKBACK).std().shift(1)
    spy = _G["spy"].reindex(d.index)
    spy_fwd = spy.shift(-HORIZONTE) / spy - 1.0          # solo para el residuo de la etiqueta
    V = hip._tranquilas()
    prim = hip._lunes_de_semana(V.index)
    f = f[["ticker", "sesion", "evento", "ret", "etiqueta", "liquidez", "beta_60d"]].copy()
    esc = sig.reindex(f.sesion).to_numpy() * np.sqrt(HORIZONTE)
    b = f["beta_60d"].clip(0, 3).fillna(1.0).to_numpy()
    f["y"] = f["ret"].to_numpy() / esc
    f["y_res"] = (f["ret"].to_numpy() - b * spy_fwd.reindex(f.sesion).to_numpy()) / esc
    f["lunes"] = prim.reindex(f.sesion).fillna(False).to_numpy(bool)
    vr = V[t].reindex(f.sesion) if t in V.columns else pd.Series(np.nan, index=f.sesion)
    f["vr"] = vr.to_numpy()
    f["ok"] = np.isfinite(f["vr"].to_numpy())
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


def contraste(s, col):
    return dentro_de_sesion(s[col].values, s.evento.values, s.sesion.values.astype("int64"))


def fila(col, nom, s):
    b, t, n = contraste(s, col)
    print("| %s | %s | %+.4f | %+.2f | %d | %d |" % (col, nom, b, t, n, int(s.evento.sum())))


def main():
    D = tabla()
    D = D[np.isfinite(D.y)].copy()
    malo = pd.Series(False, index=D.index)
    for a, b in TRAMOS_MALOS:
        malo |= (D.sesion >= pd.Timestamp(a)) & (D.sesion <= pd.Timestamp(b))
    D["malo"] = malo
    D["pago"] = D.etiqueta.map({1: TP, 0: 0.0, -1: -SL})
    # sesiones donde la hipotesis marco algo (lunes con >= 100 elegibles), y solo elegibles
    ses_ev = set(D.loc[D.evento == 1, "sesion"])
    E = D[D.sesion.isin(ses_ev) & (D.ok | (D.evento == 1))].copy()
    print("filas %d | eventos %d | sesiones con evento %d | eventos no elegibles (deberia ser 0) %d"
          " | eventos fuera de lunes (deberia ser 0) %d | filas elegibles en sesiones con evento %d"
          % (len(D), int(D.evento.sum()), len(ses_ev), int(((D.evento == 1) & ~D.ok).sum()),
             int(((D.evento == 1) & ~D.lunes).sum()), len(E)))
    print("eventos por sesion: media %.1f, min %d, max %d"
          % tuple(E[E.evento == 1].groupby("sesion").size().agg(["mean", "min", "max"])))

    print("\n## Puerta 2 (pago de barrera, no decide), dos controles\n")
    print("| medida | control | efecto | t | sesiones | eventos |\n|---|---|---|---|---|---|")
    fila("pago", "todas sin evento (motor)", D)
    fila("pago", "elegibles sin evento, mismo lunes", E)

    print("\n## Medida que decide, frente a elegibles del mismo lunes\n")
    print("| medida | tramo | efecto (sigmas) | t agrupado | sesiones | eventos |")
    print("|---|---|---|---|---|---|")
    for col in ["y", "y_res", "pago"]:
        for nom, m in [("todo", np.ones(len(E), bool)), ("tramos malos", E.malo.values),
                       ("fuera de tramos malos", ~E.malo.values)]:
            fila(col, nom, E[m])

    print("\n## Control de beta: y con beta_60d como covariable dentro de la sesion\n")
    F = E[np.isfinite(E.beta_60d)].copy()
    g = F.sesion.values.astype("int64")
    cols = []
    for c in ["y", "evento", "beta_60d"]:
        cols.append(F[c].values - F.groupby("sesion")[c].transform("mean").values)
    b, t = ols_agrupado(cols[0], np.c_[cols[1], cols[2]], g)
    print("| | coeficiente | t |\n|---|---|---|")
    print("| evento (con beta controlada) | %+.4f | %+.2f |" % (b[0], t[0]))
    print("| beta_60d | %+.4f | %+.2f |" % (b[1], t[1]))
    ev, ct = E[E.evento == 1], E[E.evento == 0]
    print("\n| | marcadas | elegibles sin marca |\n|---|---|---|")
    print("| beta 60d media | %.3f | %.3f |" % (ev.beta_60d.mean(), ct.beta_60d.mean()))
    print("| vol. residual diaria media (D-1) | %.4f | %.4f |" % (ev.vr.mean(), ct.vr.mean()))
    print("| ret medio a 5 dias | %+.4f%% | %+.4f%% |" % (100 * ev.ret.mean(), 100 * ct.ret.mean()))
    print("| reparto etiquetas (obj/medio/stop) | %s | %s |" % (
        "/".join("%.1f" % (100 * (ev.etiqueta == k).mean()) for k in (1, 0, -1)),
        "/".join("%.1f" % (100 * (ct.etiqueta == k).mean()) for k in (1, 0, -1))))

    print("\n## Anio a anio (y frente a elegibles), y cuanto del total pone cada anio\n")
    print("Aporte del anio = efecto del anio x eventos del anio / suma de eso en todos los anios.\n")
    print("| anio | eventos | efecto | t | aporte al total |\n|---|---|---|---|---|")
    yr = E.sesion.dt.year
    res = []
    for a in sorted(yr.unique()):
        s = E[(yr == a).values]
        b, t, n = contraste(s, "y")
        res.append((a, int(s.evento.sum()), b, t))
    tot = sum(n * b for _, n, b, _ in res)
    for a, n, b, t in res:
        print("| %d | %d | %+.4f | %+.2f | %s |"
              % (a, n, b, t, ("%.0f%%" % (100 * n * b / tot)) if tot != 0 else "-"))

    print("\n## Concentracion: por ticker\n")
    top = ev.groupby("ticker").size().sort_values(ascending=False)
    print("tickers distintos marcados: %d; los 10 que mas: %s; cuota de los 10 primeros: %.1f%%"
          % (len(top), ", ".join("%s(%d)" % (k, v) for k, v in top.head(10).items()),
             100 * top.head(10).sum() / top.sum()))

    print("\n## DIAGNOSTICO (no es prueba): curva entera de vol. residual entre elegibles del lunes\n")
    print("Decil 1 = el cupo de la 009 (las mas tranquilas). y menos la media de su sesion.\n")
    Z = E.copy()
    Z["dec"] = np.ceil(Z.groupby("sesion").vr.rank(pct=True) * 10).clip(1, 10)
    Z["y_c"] = Z.y - Z.groupby("sesion").y.transform("mean")
    Z["yr_c"] = Z.y_res - Z.groupby("sesion").y_res.transform("mean")
    print("| decil | filas | y | y_res |\n|---|---|---|---|")
    for v, s in Z.groupby("dec"):
        print("| %d | %d | %+.4f | %+.4f |" % (v, len(s), s.y_c.mean(), s.yr_c.mean()))
    Z["r"] = Z.groupby("sesion").vr.rank(pct=True)
    Z["r_c"] = Z.r - Z.groupby("sesion").r.transform("mean")
    for col in ["y_c", "yr_c"]:
        b, t = ols_agrupado(Z[col].values, np.c_[Z.r_c.values], Z.sesion.values.astype("int64"))
        print("pendiente de %s sobre el rango de vol. residual (0 = mas tranquila, 1 = mas ruidosa):"
              " %+.4f, t %+.2f" % (col[:-2], b[0], t[0]))


if __name__ == "__main__":
    main()
