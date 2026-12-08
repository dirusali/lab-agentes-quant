"""Contraste 010 — ¿Las apuestas de un mismo día se ayudan entre ellas o son la misma apuesta?

Lo escribe el creativo (vuelta del 2026-12-05 23:00) para la autopsia de la idea 008.
NO es una prueba del registro: lee una tabla ya construida (las de los contrastes 007/009,
o la que se construya igual para `cusum_15`), no toca el motor, no mira retornos que
no estuvieran ya en la tabla, no elige nada.

Qué mide. Para cada sesión, los k eventos del día. A cada fila se le quita la media de
TODAS las filas comparables de esa sesión (así lo común al día —el mercado— desaparece).
Si los k eventos fueran apuestas independientes, Var(media de los k) = s²/k. Si comparten
algo (sector, factor), Var(media) = s²/k · (1 + (k−1)·ρ). Se estima ρ juntando todas las
sesiones con k ≥ 3, y lo mismo para k filas de control elegidas al azar en la misma sesión
(semilla fija). El control calibra: debe dar ρ ≈ −1/(N−1) ≈ −0,01.

    amplitud efectiva = k / (1 + (k−1)·ρ)

Uso:
    /opt/lopez_prado/venv/bin/python -I bitacora/contrastes/010_rho_entre_apuestas_del_mismo_dia.py \
        /tmp/cortes_004.parquet /tmp/cortes_007.parquet [/tmp/cortes_cusum15.parquet ...]

La tabla necesita: sesion, evento, y_res (o y). Si tiene `ok`, el control son las elegibles
sin evento; si no la tiene, todas las filas sin evento.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

SEMILLA = 20261205
K_MIN = 3


def _rho(g: pd.DataFrame) -> dict:
    m = g.groupby("sesion")["_x"].agg(["mean", "var", "count"])
    m = m[m["count"] >= K_MIN]
    kk = m["count"]
    s2 = m["var"].mean()
    rho = float(((m["mean"] ** 2 * kk / s2) - 1).sum() / (kk - 1).sum())
    k = float(kk.mean())
    return {"rho": rho, "sesiones": int(len(m)), "k_medio": k, "sd": float(np.sqrt(s2)),
            "amplitud_efectiva": k / (1 + (k - 1) * rho)}


def _por_bloques(g: pd.DataFrame, n_bloques: int = 20) -> float:
    """Error estándar de rho por bloques de sesiones contiguas (las ventanas de 5 días se solapan)."""
    ses = np.sort(g["sesion"].unique())
    trozos = np.array_split(ses, n_bloques)
    vals = []
    for t in trozos:
        vals.append(_rho(g[g["sesion"].isin(t)])["rho"])
    return float(np.std(vals, ddof=1) / np.sqrt(n_bloques))


def una(ruta: str) -> list[str]:
    rng = np.random.default_rng(SEMILLA)
    cols = ["sesion", "evento", "y_res", "y"]
    d = pd.read_parquet(ruta)
    tiene_ok = "ok" in d.columns
    d = d[(d["ok"] | (d["evento"] == 1)) if tiene_ok else d.index == d.index]
    lineas = []
    for col in ["y_res", "y"]:
        if col not in d.columns:
            continue
        x = d.dropna(subset=[col])[cols[:2] + [col]].copy()
        x["_x"] = x[col] - x.groupby("sesion")[col].transform("mean")
        ev = x[x["evento"] == 1]
        k = ev.groupby("sesion").size()
        ct = x[x["evento"] == 0].copy()
        ct["_r"] = rng.random(len(ct))
        ct = ct.sort_values("_r")
        ct["_n"] = ct.groupby("sesion").cumcount()
        ct = ct[ct["_n"] < ct["sesion"].map(k).fillna(0)]
        for lab, g in (("evento", ev), ("control", ct)):
            r = _rho(g)
            ee = _por_bloques(g)
            lineas.append("| %s | %s | %s | %+.3f | ±%.3f | %d | %.1f | %.1f |" % (
                ruta.split("/")[-1], col, lab, r["rho"], ee, r["sesiones"], r["k_medio"],
                r["amplitud_efectiva"]))
    return lineas


if __name__ == "__main__":
    print("| tabla | medida | quién | ρ entre apuestas del día | e.e. (20 bloques) | sesiones | k medio | amplitud efectiva |")
    print("|---|---|---|---|---|---|---|---|")
    for ruta in sys.argv[1:]:
        for l in una(ruta):
            print(l)
