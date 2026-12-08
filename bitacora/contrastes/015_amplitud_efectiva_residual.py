"""Contraste 015 (critico, vuelta 7). NO es prueba del registro: no mira ningun retorno
futuro de ninguna seleccion ni elige nada.

Pregunta: cuantas apuestas INDEPENDIENTES caben de verdad en el corte transversal de las
400 acciones de la criba, una vez quitado SPY. Es el numero que convierte "amplitud x
independencia" (critica 001) de argumento en cifra.

Medida: por anio natural 2016-2023 (y 2024 hasta mayo), residuos diarios r_i - b_i*r_SPY con b_i
estimada en ese mismo anio (descriptivo, no se usa para operar), matriz de correlacion
de los residuos, y numero efectivo de dimensiones = (sum lambda)^2 / sum lambda^2
(participation ratio). Tambien: correlacion media de pares residual, y fraccion de la
varianza residual en los 5 primeros componentes.
Solo datos hasta 2024-05-31.
"""
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "/opt/lab/criba/muestreos")
import calma_residual as cr

HASTA = pd.Timestamp("2024-05-31")
spy = cr._spy()
spy = spy[spy.index <= HASTA]
rs = np.log(spy).diff()
cols = {}
for tk in cr._universo():
    d = cr._diario(tk)
    if d is None: continue
    c = d["Close"].astype(float)
    c = c[(c.index <= HASTA) & (c.index >= "2016-01-01")]
    r = np.log(c).diff()
    r[r.abs() > 0.4] = np.nan          # splits sin ajustar
    cols[tk] = r
R = pd.DataFrame(cols).reindex(rs.index)
R = R[R.index >= "2016-01-01"]
print("| anio | acciones | N efectivo (residual) | rho media de pares | % var en 5 primeros | N efectivo (bruto) |")
print("|---|---|---|---|---|---|")
for y in range(2016, 2025):
    X = R[R.index.year == y]
    m = rs.reindex(X.index)
    ok = X.notna().mean() > 0.95
    X = X.loc[:, ok]
    X = X.fillna(0.0)
    mm = m.fillna(0.0).values
    b = (X.values * mm[:, None]).sum(0) / (mm ** 2).sum()
    E = X.values - mm[:, None] * b[None, :]
    def pr(A):
        C = np.corrcoef(A, rowvar=False)
        lam = np.linalg.eigvalsh(C)
        n = C.shape[0]
        rho = (C.sum() - n) / (n * (n - 1))
        return lam.sum() ** 2 / (lam ** 2).sum(), rho, np.sort(lam)[::-1][:5].sum() / lam.sum()
    ne, rho, top5 = pr(E)
    nb, _, _ = pr(X.values)
    print("| %d | %d | %.1f | %+.3f | %.0f%% | %.1f |" % (y, X.shape[1], ne, rho, 100 * top5, nb))
