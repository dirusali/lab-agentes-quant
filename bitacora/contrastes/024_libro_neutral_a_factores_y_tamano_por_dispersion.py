"""Contraste 024 = medida de la idea 013 (la cola de factor tiene cota) = pregunta abierta del §7 del estado.

IMPLEMENTADOR, descriptivo. NO es prueba del registro (idea 013, cabecera: "no es prueba de signo, no
sube el liston"). No usa motor.py ni correr.py (solo lee TRAMOS_MALOS por coherencia con 023).

Parte de contrastes/023b sin cambiar nada del libro de referencia: mismo universo (top-400 por
liquidez hasta D-1), misma limpieza (TIE y BMC fuera, AAPL 4:1, KDP dividendo especial), 100 plazas de
1.500 EUR, cada plaza cubierta con beta x SPY (beta 60 sesiones hasta D-1, recortada a [-1, 4]),
40 sorteos con semillas 1000-1039, saltos reales dentro, sin tope, sin costes (bruto).
Con las mismas semillas, los sorteos eligen LAS MISMAS acciones en todas las variantes: la comparacion
es pareada.

Variantes (idea 013 §3):
  ref   libro de 023b.
  (a)   neutral a 5 componentes principales de los residuos beta x SPY (ventana 250 sesiones que acaba
        en D-1, acciones del top-400 de D con > 200 residuos en la ventana). SIN ordenes extra: solo la
        cohorte nueva se ajusta (norma minima) para que la exposicion de TODO el libro a cada componente
        quede en cero.
  (a*)  control: se re-neutraliza todo el libro cada dia (norma minima sobre todas las plazas vivas);
        cada plaza vieja cuyo importe cambia > 1 EUR cuenta como una orden.
  (b)   tamano de la cohorte nueva = k_D x 1.500, k_D = mediana(dispersion hasta D-1) / media
        exponencial (vida media 10) de la dispersion hasta D-1, tope 1,25.
        Dispersion del dia = desviacion transversal de los residuos beta x SPY del top-400.
  (a)+(b) las dos; la dispersion es la que queda tras quitar los 5 componentes (como en el anexo).
  (a*)+(b) control anadido por el implementador: la idea define (a*) solo como control de (a).
  Todo a H = 5 sesiones (20 plazas nuevas al dia) y a H = 20 (5 plazas nuevas al dia).

Lo que sabe cada decision tomada al cierre de D: liquidez, beta, componentes y dispersion, todo hasta D-1.

    /opt/lopez_prado/venv/bin/python -I -u bitacora/contrastes/024_libro_neutral_a_factores_y_tamano_por_dispersion.py
"""
import glob
import sys
import time
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd

sys.path.insert(0, "/opt/lab")

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
PLAZAS, EUR = 100, 1500.0
VENTANA_BETA, VENTANA_PCA, NCOMP, MIN_OBS_PCA = 60, 250, 5, 200
VIDA_MEDIA, TOPE_K = 10, 1.25
SEMILLAS = range(1000, 1040)
FUERA = {"TIE", "BMC"}
T0 = time.time()
np.seterr(all="ignore")
warnings.filterwarnings("ignore")


def leer(p):
    d = pd.read_parquet(p)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    d.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
    return d[d.index <= HASTA][["Open", "High", "Low", "Close", "Volume"]].astype(float)


def arreglar(t, d):
    if t == "AAPL":
        m = d.index < "2020-08-31"
        d.loc[m, ["Open", "High", "Low", "Close"]] /= 4.0
        d.loc[m, "Volume"] *= 4.0
    if t == "KDP":
        m = d.index < "2018-07-10"
        d.loc[m, ["Open", "High", "Low", "Close"]] *= (1 - 103.75 / 123.66)
    return d


spy = leer(R + "/SPY/daily.parquet")
DIAS = spy.index[(spy.index >= DESDE - pd.Timedelta(days=150)) & (spy.index <= HASTA)]
rspy = (spy.Close / spy.Close.shift() - 1).reindex(DIAS)

C, LIQ, BETA = {}, {}, {}
for p in sorted(glob.glob(R + "/*/daily.parquet")):
    t = p.split("/")[-2]
    if t == "SPY" or t in FUERA:
        continue
    d = leer(p)
    if len(d) < 300:
        continue
    d = arreglar(t, d).reindex(DIAS)
    c = d.Close
    r = c / c.shift() - 1
    C[t] = c
    LIQ[t] = (c * d.Volume).rolling(20).median().shift(1)
    cov = r.rolling(VENTANA_BETA, min_periods=VENTANA_BETA).cov(rspy)
    var = rspy.rolling(VENTANA_BETA, min_periods=VENTANA_BETA).var()
    BETA[t] = (cov / var).shift(1)
C, LIQ, BETA = pd.DataFrame(C), pd.DataFrame(LIQ), pd.DataFrame(BETA)
T = C.columns
RET = C / C.shift() - 1
rk = LIQ.rank(axis=1, ascending=False)
ELIG = (rk <= 400) & C.notna() & BETA.notna()
D0 = np.where(DIAS >= DESDE)[0][0]
nD, nT = len(DIAS), len(T)
cn, rn, bn, rs = C.values, RET.values, BETA.values.clip(-1, 4), rspy.values
el = ELIG.values
RES = rn - bn * rs[:, None]          # residuo beta x SPY del dia (beta hasta D-1)
print(f"acciones: {nT} | dias: {nD} | primer dia del libro: {DIAS[D0].date()} | ultimo: {DIAS[-1].date()}")

# ------------------------------------------------ componentes (hasta D-1) y dispersion de cada dia
LOAD = np.zeros((nD, nT, NCOMP))     # cargas validas para decidir al cierre de D (ventana [D-250, D-1])
LOK = np.zeros(nD, bool)
DISP = np.full(nD, np.nan)           # desviacion transversal de los residuos del dia D (top-400)
DISPN = np.full(nD, np.nan)          # la misma, tras quitar los 5 componentes (cargas hasta D-1)
for i in range(nD):
    y = RES[i]
    m = el[i] & np.isfinite(y)
    if m.sum() >= 100:
        DISP[i] = y[m].std()
    if i < VENTANA_PCA:
        continue
    W = RES[i - VENTANA_PCA:i]
    sel = el[i] & (np.isfinite(W).sum(0) > MIN_OBS_PCA)
    if sel.sum() < 100:
        continue
    Ws = W[:, sel]
    Z = np.nan_to_num(Ws - np.nanmean(Ws, 0))
    _, _, Vt = np.linalg.svd(Z, full_matrices=False)
    Lk = Vt[:NCOMP].T
    LOAD[i, sel] = Lk
    LOK[i] = True
    yy = y[sel]
    ok = np.isfinite(yy)
    X = np.column_stack([np.ones(ok.sum()), Lk[ok]])
    b = np.linalg.lstsq(X, yy[ok], rcond=None)[0]
    DISPN[i] = (yy[ok] - X @ b).std()
print(f"[{time.time()-T0:.0f}s] componentes: primer dia con cargas {DIAS[LOK.argmax()].date()}; "
      f"dias del libro sin cargas: {int((~LOK[D0:]).sum())}")


def factor_tamano(disp):
    s = pd.Series(disp, index=DIAS)
    e = s.ewm(halflife=VIDA_MEDIA, ignore_na=True).mean().shift(1)     # hasta D-1
    med = s.expanding(min_periods=20).median().shift(1)                # hasta D-1 (no del periodo entero)
    return (med / e).clip(upper=TOPE_K).fillna(1.0).values


KD, KDN = factor_tamano(DISP), factor_tamano(DISPN)

# comprobacion contra el anexo del creativo (no es insumo)
try:
    A = pd.read_parquet("/opt/lab/bitacora/ideas/013_anexo_dispersion.parquet")
    mine = pd.DataFrame({"d": DISP, "dn": DISPN}, index=DIAS).reindex(A.index)
    print("correlacion con el anexo: d %.3f, dn %.3f" % (A.d.corr(mine.d), A.dn.corr(mine.dn)))
except Exception as ex:  # noqa: BLE001
    print("anexo no comparable:", ex)


def simular(args):
    semilla, hold, neut, tam = args
    rng = np.random.default_rng(semilla)
    nnew = PLAZAS // hold
    K = KD if tam == "d" else KDN if tam == "dn" else None
    pnl, gross, wmax = np.zeros(nD), np.zeros(nD), np.zeros(nD)
    ordenes, extra_eur = np.zeros(nD), np.zeros(nD)
    tks = np.zeros(0, int)
    w = np.zeros(0)
    sal = np.zeros(0, int)
    for i in range(D0, nD - 1):
        j = i + 1
        cand = np.where(el[i])[0]
        if len(cand) >= 300:
            pick = rng.choice(cand, nnew, replace=False)
            nl = nnew // 2 + (i % 2 if nnew % 2 else 0)       # con 5 nuevas: 3/2 y 2/3 en dias alternos
            new_w = np.where(np.arange(nnew) < nl, 1.0, -1.0) * EUR * (K[i] if K is not None else 1.0)
            new_t = pick
        else:
            new_t, new_w = np.zeros(0, int), np.zeros(0)
        ordenes[i] += len(new_t)
        if neut is not None and LOK[i] and len(new_t):
            Lb = LOAD[i]
            if neut == "a":
                A_ = Lb[new_t].T
                rhs = -(Lb[tks].T @ w) - A_ @ new_w
                new_w = new_w + np.linalg.lstsq(A_, rhs, rcond=None)[0]
            else:  # a*
                at = np.concatenate([tks, new_t])
                aw = np.concatenate([w, new_w])
                A_ = Lb[at].T
                dl = np.linalg.lstsq(A_, -(A_ @ aw), rcond=None)[0]
                dold = dl[:len(tks)]
                ordenes[i] += int((np.abs(dold) > 1.0).sum())
                extra_eur[i] += np.abs(dold).sum()
                w = w + dold
                new_w = new_w + dl[len(tks):]
        tks = np.concatenate([tks, new_t])
        w = np.concatenate([w, new_w])
        sal = np.concatenate([sal, np.full(len(new_t), i + hold)])
        gross[i] = np.abs(w).sum()
        wmax[i] = np.abs(w).max() if len(w) else 0.0
        # P&L del dia j
        c0, c1 = cn[j - 1, tks], cn[j, tks]
        ok = np.isfinite(c0) & np.isfinite(c1)
        r = np.where(ok, c1 / np.where(ok, c0, 1.0) - 1, 0.0)
        b = bn[j, tks]
        b = np.where(np.isfinite(b), b, 1.0)
        pnl[j] = np.sum(np.where(ok, w * (r - b * rs[j]), 0.0))
        w = w * (1 + r)
        cierra = ok & (sal <= j)
        ordenes[j] += int(cierra.sum())
        keep = ok & (sal > j)
        tks, w, sal = tks[keep], w[keep], sal[keep]
    s = slice(D0 + hold, nD)              # dias j del P&L
    sv = slice(D0 + hold - 1, nD - 1)     # libro llevado al cierre de j-1, que es el que gana o pierde en j
    return pnl[s], gross[sv], wmax[sv], ordenes[s], extra_eur[s]


VARIANTES = [
    ("ref", 5, None, None), ("(a)", 5, "a", None), ("(a*) control", 5, "a*", None),
    ("(b)", 5, None, "d"), ("(a)+(b)", 5, "a", "dn"), ("(a*)+(b) control", 5, "a*", "dn"),
    ("ref", 20, None, None), ("(a)", 20, "a", None), ("(a*) control", 20, "a*", None),
    ("(b)", 20, None, "d"), ("(a)+(b)", 20, "a", "dn"), ("(a*)+(b) control", 20, "a*", "dn"),
]

if __name__ == "__main__":
    tareas = [(s, h, n, t) for (_, h, n, t) in VARIANTES for s in SEMILLAS]
    with Pool(7) as pool:
        out = pool.map(simular, tareas, chunksize=4)
    print(f"[{time.time()-T0:.0f}s] {len(tareas)} simulaciones hechas\n")
    NOV9 = pd.Timestamp("2020-11-09")
    filas = []
    for v, (nombre, h, n, t) in enumerate(VARIANTES):
        res = out[v * 40:(v + 1) * 40]
        IDX = DIAS[D0 + h:]
        M = np.array([x[0] for x in res])
        G = np.array([x[1] for x in res])
        WX = np.array([x[2] for x in res])
        O = np.array([x[3] for x in res])
        X = np.array([x[4] for x in res])
        malos = (M < -2000)
        c = pd.Series(malos.sum(0), index=IDX)
        fechas = {str(k.date()): int(x) for k, x in c[c > 0].items()}
        semanas = np.array([pd.Series(m, index=IDX).groupby(IDX.to_period("W")).sum().min() for m in M])
        inov = IDX.get_loc(NOV9)
        marabr = (IDX >= "2020-02-20") & (IDX <= "2020-04-30")
        fuera_ma = int((malos[:, ~marabr].any(1)).sum())
        print(f"## {nombre}, H = {h} sesiones ({PLAZAS // h} plazas nuevas al dia)")
        print(f"sorteos con algun dia < -2.000: {int(malos.any(1).sum())} de 40   "
              f"(de ellos con algun dia < -2.000 FUERA de 20-feb/30-abr-2020: {fuera_ma})")
        print(f"fechas < -2.000 (n.º de sorteos): {fechas}")
        print("%% dias < -1.000: media %.3f%% (min %.2f, max %.2f); sorteos > 1%%: %d"
              % ((M < -1000).mean() * 100, (M < -1000).mean(1).min() * 100, (M < -1000).mean(1).max() * 100,
                 int(((M < -1000).mean(1) > 0.01).sum())))
        print(f"peor dia: minimo {M.min():.0f}, mediana de los peores por sorteo {np.median(M.min(1)):.0f}")
        print(f"9-nov-2020: peor {M[:, inov].min():.0f}, mediana {np.median(M[:, inov]):.0f}, "
              f"sorteos < -2.000 ese dia: {int((M[:, inov] < -2000).sum())}")
        print(f"semanas < -4.000: {int((semanas < -4000).sum())} sorteos; peor semana {semanas.min():.0f}")
        print(f"sorteos en los que el libro se dispara (capital > 1,5 M EUR algun dia): "
              f"{int((~np.isfinite(G) | (G > 1.5e6)).any(1).sum())} de 40")
        print(f"capital medio (suma de |importe|): {G.mean():,.0f} EUR (mediana por sorteo {np.median(G.mean(1)):,.0f})")
        print(f"ordenes al dia (abrir + cerrar + reajustes): {O.mean(1).mean():.1f}; "
              f"EUR reajustados al dia en plazas viejas: {X.mean(1).mean():,.0f}")
        print(f"peso maximo de una plaza: {WX.max():,.0f} EUR; % de dias con alguna plaza > 3.000 EUR: "
              f"{(WX > 3000).mean() * 100:.1f}%\n")
        filas.append((nombre, h, int(malos.any(1).sum()), (M < -1000).mean() * 100, M.min(),
                      int((M[:, inov] < -2000).sum()), int((semanas < -4000).sum()), G.mean(), O.mean(1).mean(),
                      WX.max(), (WX > 3000).mean() * 100))
    print("## Tabla\n")
    print("| variante | H | sorteos con dia < -2.000 (de 40) | % dias < -1.000 | peor dia | sorteos < -2.000 el 9-nov-2020 "
          "| sorteos con semana < -4.000 | capital medio | ordenes/dia | peso max plaza | % dias con plaza > 3.000 |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for f in filas:
        print(f"| {f[0]} | {f[1]} | {f[2]} | {f[3]:.3f} | {f[4]:,.0f} | {f[5]} | {f[6]} | {f[7]:,.0f} | {f[8]:.1f} "
              f"| {f[9]:,.0f} | {f[10]:.1f} |")
    print(f"\n[{time.time()-T0:.0f}s] fin")
