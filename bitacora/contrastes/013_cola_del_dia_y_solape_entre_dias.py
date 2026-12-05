"""Contraste 013 (critico, vuelta 6). NO es prueba del registro. Lee la tabla de cusum_15 ya construida.
Mide (1) la COLA de la media diaria de y_res de los eventos (k>=3) frente a k filas de control de la
misma sesion, y (2) la correlacion entre la media de eventos de la sesion t y la de la sesion t+1
(las ventanas a 5 dias se solapan: el ρ del mismo dia no la ve)."""
import sys
import numpy as np, pandas as pd
d = pd.read_parquet(sys.argv[1])
rng = np.random.default_rng(20261205)
d = d[d["y_res"].notna()]
ev = d[d["evento"].astype(bool)]
co = d[~d["evento"].astype(bool)]
k = ev.groupby("sesion").size()
ses = k[k >= 3].index
me = ev[ev.sesion.isin(ses)].groupby("sesion")["y_res"].mean()
mc = {}
for s, g in co[co.sesion.isin(ses)].groupby("sesion"):
    n = int(k[s]); mc[s] = g["y_res"].sample(n, random_state=int(rng.integers(1 << 31))).mean()
mc = pd.Series(mc)
sd_e, sd_c = me.std(), mc.std()
print("| medida | eventos | control |\n|---|---|---|")
print(f"| sesiones k>=3 | {len(me)} | {len(mc)} |")
print(f"| sd de la media diaria | {sd_e:.3f} | {sd_c:.3f} |  (cociente {sd_e/sd_c:.2f})")
for q in (0.01, 0.05):
    print(f"| percentil {int(q*100)} | {me.quantile(q):.3f} | {mc.quantile(q):.3f} |")
print(f"| percentil 1 / sd (gauss=-2.33) | {me.quantile(.01)/sd_e:.2f} | {mc.quantile(.01)/sd_c:.2f} |")
print(f"| curtosis exceso | {me.kurt():.1f} | {mc.kurt():.1f} |")
# sin el 5% de sesiones mas extremas
ex = me.abs().sort_values(ascending=False).index[: int(len(me) * .05)]
print(f"| sd sin el 5% de sesiones mas extremas | {me.drop(ex).std():.3f} | - |")
# solape: sesion t vs siguiente sesion con evento (consecutiva en calendario de sesiones)
todas = np.sort(d.sesion.unique()); pos = {s: i for i, s in enumerate(todas)}
mt = ev.groupby("sesion")["y_res"].mean()
a, b = [], []
for s, v in mt.items():
    s1 = todas[pos[s] + 1] if pos[s] + 1 < len(todas) else None
    if s1 in mt.index: a.append(v); b.append(mt[s1])
print(f"\ncorrelacion media-de-eventos sesion t vs t+1: {np.corrcoef(a,b)[0,1]:+.3f}  (n={len(a)})")
