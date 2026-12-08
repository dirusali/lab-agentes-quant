"""Copia de 007_cortes_de_la_004.py para la idea 007 (volumen con precio quieto). Cambiados solo
MUESTREO, TABLA y el rotulo de la curva por veintiles. Lo copia el implementador.

Original:
NO es una prueba del registro: misma tabla que `criba/correr.py`, no toca el motor, no se
apunta en registro_pruebas.csv. Lo escribe el critico (vuelta 4).

Medida principal preregistrada de la 004: contraste de y = ret/(sig*sqrt5) del evento frente
a las ELEGIBLES sin evento de la misma sesion (bandera `ok` del muestreo). El motor, en cambio,
compara con TODAS las filas sin evento, incluidas las que abrieron con hueco de noticia.

    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/007_cortes_de_la_004.py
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
    cargar_minutos, dentro_de_sesion, filas_de_ticker,
)

MUESTREO = str(RAIZ / "criba/muestreos/volumen_quieto.py")
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
TP, SL = 0.8, 1.2
TABLA = Path("/tmp/cortes_007.parquet")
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
    o, c = d["Open"].astype(float), d["Close"].astype(float)
    hi, lo = d["High"].astype(float), d["Low"].astype(float)
    sig = np.log(c).diff().rolling(LOOKBACK).std().shift(1)
    spy = _G["spy"].reindex(d.index)
    spy_fwd = spy.shift(-HORIZONTE) / spy - 1.0          # solo para el residuo de la etiqueta
    pos = {x: i for i, x in enumerate(d.index)}
    noche, dia, hueco = [], [], []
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
        h = 0
        for k in range(HORIZONTE):
            ta, tb = fh[k] >= arriba, fl[k] <= abajo
            if ta or tb:
                h = int((tb and oo[k] <= abajo) or (ta and not tb and oo[k] >= arriba))
                break
        hueco.append(h)
    r = hip._rasgos(t, hip._asegurar([t], cargar_minutos).get(t), hip._rasgos_spy(cargar_minutos))
    f = f[["ticker", "sesion", "evento", "ret", "etiqueta", "liquidez", "beta_60d"]].copy()
    esc = sig.reindex(f.sesion).to_numpy() * np.sqrt(HORIZONTE)
    b = f["beta_60d"].clip(0, 3).fillna(1.0).to_numpy()
    f["y"] = f["ret"].to_numpy() / esc
    f["y_res"] = (f["ret"].to_numpy() - b * spy_fwd.reindex(f.sesion).to_numpy()) / esc
    f["noche"], f["dia"], f["hueco"] = noche, dia, hueco
    if r is None:
        f["ok"], f["z"] = False, np.nan
    else:
        f["ok"] = r["ok"].reindex(f.sesion).fillna(False).to_numpy(bool)
        f["z"] = r["z"].reindex(f.sesion).to_numpy()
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


def fila(col, nom, s, ev):
    g = s.sesion.values.astype("int64")
    b, t, n = dentro_de_sesion(s[col].values, ev, g)
    print("| %s | %s | %+.4f | %+.2f | %d |" % (col, nom, b, t, n))


def main():
    D = tabla()
    D = D[np.isfinite(D.y)].copy()
    malo = pd.Series(False, index=D.index)
    for a, b in TRAMOS_MALOS:
        malo |= (D.sesion >= pd.Timestamp(a)) & (D.sesion <= pd.Timestamp(b))
    D["malo"] = malo
    D["pago"] = D.etiqueta.map({1: TP, 0: 0.0, -1: -SL})
    E = D[D.ok | (D.evento == 1)].copy()                     # eventos + elegibles
    print("filas %d | eventos %d | eventos no elegibles (deberia ser 0) %d | elegibles %d"
          % (len(D), int(D.evento.sum()), int(((D.evento == 1) & ~D.ok).sum()), int(D.ok.sum())))

    print("\n## Puerta 2 (pago de barrera), dos controles\n")
    print("| medida | control | efecto | t | sesiones |\n|---|---|---|---|---|")
    fila("pago", "todas sin evento (motor)", D, D.evento.values)
    fila("pago", "elegibles sin evento", E, E.evento.values)

    print("\n## Medida principal y reparto, frente a elegibles de la misma sesion\n")
    print("| medida | tramo | efecto (sigmas) | t agrupado | sesiones |\n|---|---|---|---|---|")
    for col in ["y", "y_res", "noche", "dia", "pago"]:
        for nom, m in [("todo", np.ones(len(E), bool)), ("tramos malos", E.malo.values),
                       ("fuera", ~E.malo.values)]:
            s = E[m]
            fila(col, nom, s, s.evento.values)

    print("\n## Por tercio de liquidez (dentro de la sesion, entre elegibles)\n")
    E["terc"] = E.groupby("sesion").liquidez.rank(pct=True).pipe(
        lambda x: np.ceil(x * 3).clip(1, 3))
    print("| medida | tercio | efecto | t | sesiones |\n|---|---|---|---|---|")
    for k in (1, 2, 3):
        s = E[E.terc == k]
        fila("y", "%d (%s)" % (k, ["menos liquido", "medio", "mas liquido"][k - 1]), s,
             s.evento.values)
    print("\neventos por tercio:", E[E.evento == 1].terc.value_counts().sort_index().to_dict())

    ev, ct = E[E.evento == 1], E[E.evento == 0]
    print("\n| | eventos | elegibles sin evento |\n|---|---|---|")
    print("| beta 60d media | %.3f | %.3f |" % (ev.beta_60d.mean(), ct.beta_60d.mean()))
    print("| primera barrera saltada por hueco | %.2f%% | %.2f%% |"
          % (100 * ev.hueco.mean(), 100 * ct.hueco.mean()))
    print("| reparto etiquetas (obj/medio/stop) | %s | %s |" % (
        "/".join("%.1f" % (100 * (ev.etiqueta == k).mean()) for k in (1, 0, -1)),
        "/".join("%.1f" % (100 * (ct.etiqueta == k).mean()) for k in (1, 0, -1))))

    print("\n## Anio a anio, y frente a elegibles\n\n| anio | eventos | efecto | t |\n|---|---|---|---|")
    yr = E.sesion.dt.year
    for a in sorted(yr.unique()):
        s = E[(yr == a).values]
        b, t, n = dentro_de_sesion(s.y.values, s.evento.values, s.sesion.values.astype("int64"))
        print("| %d | %d | %+.4f | %+.2f |" % (a, int(s.evento.sum()), b, t))

    print("\n## DIAGNOSTICO (no es prueba): curva entera de z entre elegibles, por veintil de la sesion\n")
    print("y y noche y dia, menos la media de la sesion. Aqui z = log del cociente de volumen: veintil 20 = el cupo de la 007 (volumen alto).\n")
    Z = D[D.ok & np.isfinite(D.z)].copy()
    Z["v"] = np.ceil(Z.groupby("sesion").z.rank(pct=True) * 20).clip(1, 20)
    for col in ["y", "noche", "dia"]:
        Z[col + "_c"] = Z[col] - Z.groupby("sesion")[col].transform("mean")
    print("| veintil | filas | y | noche | dia |\n|---|---|---|---|---|")
    for v, s in Z.groupby("v"):
        print("| %d | %d | %+.4f | %+.4f | %+.4f |"
              % (v, len(s), s.y_c.mean(), s.noche_c.mean(), s.dia_c.mean()))
    # pendiente agrupada de y sobre el rango de z (0..1) con efecto fijo de sesion
    Z["rz"] = Z.groupby("sesion").z.rank(pct=True)
    Z["rz_c"] = Z.rz - Z.groupby("sesion").rz.transform("mean")
    from criba.motor import ols_agrupado
    for col in ["y", "noche", "dia"]:
        b, t = ols_agrupado(Z[col + "_c"].values, np.c_[Z.rz_c.values], Z.sesion.values.astype("int64"))
        print("pendiente de %s sobre el rango de z (de 0 a 1): %+.4f, t %+.2f" % (col, b[0], t[0]))


if __name__ == "__main__":
    main()
