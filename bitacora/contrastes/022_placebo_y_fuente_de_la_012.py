"""022 (CRITICO, critica 010): pregunta de §7 del estado. Copia literal de 021 hasta el placebo,
con UNA columna nueva (fuente de minutos de cada accion-dia: hay vela >= 16:00 -> Polygon, si no AV).
No cuenta como prueba: es un corte de la misma tabla. Predicciones escritas antes del numero en la critica 010.

Original: Medida de la idea 012 (el salto de la subasta de cierre y su devolucion por la noche).
Lo escribe el implementador.

La idea (§7) dice que `correr.py` no puede medirla: la apuesta va del cierre de D a la APERTURA de
D+1, cada evento lleva su propio signo y la decision usa el cierre oficial de D (es un techo). Se mide
aqui, sin tocar motor ni correr, con `ols_agrupado` y `TRAMOS_MALOS` del motor.
Cuenta como UNA prueba del registro (idea §5): la n.º 7, liston sqrt(2 ln 7) = 1,97.

Pasos (idea §6):
  1. Universo: 400 mas liquidas por mediana de 20 sesiones de C*V hasta D-1 (codigo de 019).
     Se quitan las filas con |r del dia| > 60% (como 019) y, ademas, las NOCHES con
     |apertura D+1 / cierre D - 1| > 60% (misma regla aplicada a la noche: TIE, BMC, split de AAPL).
  2. Minutos de D: solo velas 09:30 y 15:49-15:58 (nunca 15:59 ni 16:00).
  3. k = apertura oficial (diario) / apertura de la vela de 09:30; |k-1| > 2% -> el dia se quita.
  4. salto = log(C_D / VWAP 15:54-15:58); placebo = log(VWAP 15:54-15:58 / VWAP 15:49-15:53).
  5. noche = log(O_{D+1}/C_D); residual = noche - beta * noche_SPY, beta de 60 noches hasta la que
     acaba en D; sigma_n = desviacion de ese residual en 60 noches (minimo 20), hasta la que acaba en D.
  6. P = -signo(salto) * residual / sigma_n, menos la media de P de todas las elegibles de la sesion;
     decimo superior de |salto/sigma_n| en cada sesion. t agrupado por sesion.
  7. Pendientes dentro de la sesion: residual ~ salto + placebo.
  8. M2, M3, M4, tramos, E y cola en euros.

Datos: raw_stocks; cada serie diaria CORTADA en 2024-05-31 nada mas leerla, y solo se abren ficheros
de minutos con fecha <= 2024-05-31 (el nombre del fichero es la fecha; se filtra antes de abrirlo).

    /opt/lopez_prado/venv/bin/python -I -u bitacora/contrastes/021_medida_de_la_012.py
"""
import glob
import os
import sys
import time
from multiprocessing import get_context

import numpy as np
import pandas as pd

sys.path.insert(0, "/opt/lab")
from criba.motor import TRAMOS_MALOS, ols_agrupado, dentro_de_sesion, listón  # noqa: E402

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
N_UNIV = 400
VENT = 60
MIN_SIG = 20
DECIMO = 0.10
MIN_VELAS = 3          # de 5 en cada ventana, con volumen > 0 (decision del implementador)
TOL_K = 0.02
CAPITAL = 150000.0
COMISIONES = (0.35, 1.0)   # $ por orden, tomados 1 $ = 1 EUR como hace la idea (§4)
N_PRUEBA = 7
T0 = time.time()


def leer(p):
    d = pd.read_parquet(p)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    d.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
    return d[d.index <= HASTA]   # el examen no entra en ningun calculo


def rolling_beta_sig(y, x):
    """beta y sigma del residual con datos hasta la fila anterior (shift 1)."""
    cov = y.rolling(VENT, min_periods=VENT).cov(x)
    var = x.rolling(VENT, min_periods=VENT).var()
    beta = (cov / var).shift(1)
    b1 = beta.fillna(1.0)
    sig = (y - b1 * x).rolling(VENT, min_periods=MIN_SIG).std().shift(1)
    return beta, sig


# ------------------------------------------------------------------ diario
spy = leer(R + "/SPY/daily.parquet")
spy_c, spy_o = spy.Close.astype(float), spy.Open.astype(float)
spy_dias = spy.index
spy_sig = pd.Series(spy_dias[1:].append(pd.DatetimeIndex([pd.NaT])), index=spy_dias)  # siguiente sesion
n_spy = np.log(spy_o.shift(-1) / spy_c)            # noche que empieza en D
oc_spy = np.log(spy_c / spy_o).shift(-1)           # apertura->cierre de D+1, indexado en D
rd_spy = np.log(spy_c).diff()                      # cierre->cierre de D

partes = []
for p in sorted(glob.glob(R + "/*/daily.parquet")):
    t = p.split("/")[-2]
    if t == "SPY":
        continue
    d = leer(p)
    if len(d) < 300:
        continue
    c, o, v = d.Close.astype(float), d.Open.astype(float), d.Volume.astype(float)
    r = c / c.shift() - 1
    sig_dia = pd.Series(d.index[1:].append(pd.DatetimeIndex([pd.NaT])), index=d.index)
    noche = np.log(o.shift(-1) / c)
    ns = n_spy.reindex(d.index)
    # noches limpias para las ventanas: fuera las de |simple| > 60% (datos rotos y splits)
    noche_l = noche.where((np.exp(noche) - 1).abs() <= 0.6)
    beta_n, sig_n = rolling_beta_sig(noche_l, ns)
    oc = np.log(c / o).shift(-1)
    beta_oc, _ = rolling_beta_sig(oc.where(oc.abs() <= 0.5), oc_spy.reindex(d.index))
    rd = np.log(c).diff()
    beta_d, sig_d = rolling_beta_sig(rd.where(r.abs() <= 0.6), rd_spy.reindex(d.index))
    x = pd.DataFrame({
        "t": t, "r": r, "O": o, "C": c,
        "liq": (c * v).rolling(20).median().shift(1),
        "noche": noche, "noche_spy": ns,
        "sig_ok": (sig_dia == spy_sig.reindex(d.index)),   # D+1 del valor = D+1 de SPY
        "beta_n": beta_n, "sig_n": sig_n,
        "oc": oc, "oc_spy": oc_spy.reindex(d.index), "beta_oc": beta_oc,
        "beta_d": beta_d, "sig_d": sig_d,
    })
    x = x[(x.index >= DESDE) & (x.index <= HASTA)]
    x = x.dropna(subset=["liq", "r"])
    partes.append(x)

X = pd.concat(partes)
X["dia"] = X.index
X["rk"] = X.groupby("dia").liq.rank(ascending=False)
X = X[X.rk <= N_UNIV].copy()
print("acciones-dia (top 400 liquidez):", len(X), "| acciones distintas:", X.t.nunique(),
      "| sesiones:", X.dia.nunique())
print("filas con |r del dia| > 60% que se quitan:", int((X.r.abs() > 0.6).sum()))
X = X[X.r.abs() <= 0.6]
print("filas sin noche siguiente (ultima sesion del tramo o fin de serie):", int(X.noche.isna().sum()))
X = X[X.noche.notna()]
mala_n = (np.exp(X.noche) - 1).abs() > 0.6
print("noches con |simple| > 60% que se quitan (TIE, BMC, splits):", int(mala_n.sum()))
X = X[~mala_n]
print("noches cuya sesion siguiente no es la de SPY (huecos en la serie) que se quitan:",
      int((~X.sig_ok).sum()))
X = X[X.sig_ok]
print(f"filas sin beta de 60 noches (beta = 1): {int(X.beta_n.isna().sum())} "
      f"({X.beta_n.isna().mean()*100:.2f}%)")
X["beta_n"] = X.beta_n.fillna(1.0)
X["beta_oc"] = X.beta_oc.fillna(1.0)
X["beta_d"] = X.beta_d.fillna(1.0)
print("filas sin sigma_n (menos de 20 noches) que se quitan:", int(X.sig_n.isna().sum()))
X = X[X.sig_n.notna() & (X.sig_n > 0)]
print(f"[{time.time()-T0:.0f}s] diario listo: {len(X)} filas")


# ------------------------------------------------------------------ minutos
def minutos_de(args):
    t, dias = args
    filas = []
    for dia in dias:
        f = f"{R}/{t}/intraday/{dia}.parquet"
        if pd.Timestamp(dia) > HASTA:          # nunca abrir el examen
            continue
        if not os.path.exists(f):
            filas.append((t, dia, np.nan, np.nan, np.nan, 0, 0, "sin fichero", -1))
            continue
        try:
            m = pd.read_parquet(f)
        except Exception:
            filas.append((t, dia, np.nan, np.nan, np.nan, 0, 0, "fichero ilegible", -1))
            continue
        idx = pd.DatetimeIndex(m.index)
        if idx.tz is not None:
            idx = idx.tz_convert("America/New_York")
        mm = idx.hour * 60 + idx.minute
        o930 = m.Open.values[mm == 570]
        o930 = float(o930[0]) if len(o930) else np.nan
        tp = (m.High.values + m.Low.values + m.Close.values) / 3.0
        vol = m.Volume.values.astype(float)

        def vwap(a, b):
            s = (mm >= a) & (mm <= b) & (vol > 0)
            n = int(s.sum())
            if n == 0:
                return np.nan, 0
            return float((tp[s] * vol[s]).sum() / vol[s].sum()), n
        va, na = vwap(949, 953)
        vb, nb = vwap(954, 958)
        filas.append((t, dia, o930, va, vb, na, nb, "", int(mm.max() >= 960)))
    return filas


trabajos = [(t, [str(d.date()) for d in s.dia]) for t, s in X.groupby("t")]
with get_context("fork").Pool(7) as pool:   # python 3.14 usa forkserver por defecto y reejecuta el script
    res = []
    for i, r_ in enumerate(pool.imap_unordered(minutos_de, trabajos, chunksize=1)):
        res.extend(r_)
        if (i + 1) % 100 == 0:
            print(f"[{time.time()-T0:.0f}s] minutos: {i+1}/{len(trabajos)} acciones")
M = pd.DataFrame(res, columns=["t", "dia", "o930", "va", "vb", "na", "nb", "falta", "poly"])
M["dia"] = pd.to_datetime(M.dia)
X = X.merge(M, on=["t", "dia"], how="left")
print(f"[{time.time()-T0:.0f}s] minutos leidos")

n0 = len(X)
print("sin fichero de minutos:", int((X.falta == "sin fichero").sum()),
      "| ilegible:", int((X.falta == "fichero ilegible").sum()))
X = X[X.falta == ""]
sin_930 = X.o930.isna()
pocas = (X.na < MIN_VELAS) | (X.nb < MIN_VELAS)
print("sin vela de 09:30:", int(sin_930.sum()),
      f"| con menos de {MIN_VELAS} velas con volumen en 15:49-15:53 o 15:54-15:58 "
      "(incluye medias sesiones):", int((~sin_930 & pocas).sum()))
X = X[~sin_930 & ~pocas].copy()
X["k"] = X.O / X.o930
k_mal = (X.k - 1).abs() > TOL_K
print(f"dias con |k - 1| > 2% (diario y minutos no casan) que se quitan: {int(k_mal.sum())} "
      f"({k_mal.mean()*100:.2f}%)")
K_QUITADOS = X[k_mal][["t", "dia", "k"]].copy()
X = X[~k_mal].copy()
print(f"elegibles: {len(X)} de {n0} ({len(X)/n0*100:.1f}%), sesiones: {X.dia.nunique()}")

# ------------------------------------------------------------------ variables
X["salto"] = np.log(X.C / X.vb)
X["placebo"] = np.log(X.vb / X.va)
X["res_n"] = X.noche - X.beta_n * X.noche_spy
X["z"] = X.salto / X.sig_n
X["s"] = -np.sign(X.salto)
X["P"] = X.s * X.res_n / X.sig_n
X["P_adj"] = X.P - X.groupby("dia").P.transform("mean")
X["res_oc"] = X.oc - X.beta_oc * X.oc_spy
X["E"] = X.s * X.res_oc / X.sig_d
X["E_adj"] = X.E - X.groupby("dia").E.transform("mean")
X["Pd"] = X.s * X.res_n / X.sig_d
X["Pd_adj"] = X.Pd - X.groupby("dia").Pd.transform("mean")
X["pct"] = X.groupby("dia").z.transform(lambda s: s.abs().rank(pct=True))
X["top"] = X.pct > 1 - DECIMO
X["q"] = np.ceil(X.pct * 5).clip(1, 5).astype(int)
gid = X.dia.values.astype("datetime64[D]").astype(np.int64)
X["gid"] = gid
malo = np.zeros(len(X), bool)
for a, b in TRAMOS_MALOS:
    malo |= (X.dia >= a).values & (X.dia <= b).values
X["malo"] = malo

print(f"filas sin sigma diaria (solo afecta a las columnas en sigma diaria): {int(X.sig_d.isna().sum())}")
print(f"sigma_n mediana {X.sig_n.median()*100:.3f}% por noche; sigma diaria mediana "
      f"{X.sig_d.median()*100:.3f}%")
print(f"salto: mediana |salto| {X.salto.abs().median()*1e4:.1f} pb; p99 {X.salto.abs().quantile(.99)*1e4:.1f} pb; "
      f"en el decimo superior mediana |salto| {X[X.top].salto.abs().median()*1e4:.1f} pb, "
      f"mediana |z| {X[X.top].z.abs().median():.2f} sigma_n")
T = X[X.top]
print(f"eventos (decimo superior): {len(T)}, por sesion: mediana {T.groupby('dia').size().median():.0f}; "
      f"al alza {int((T.salto>0).sum())}, a la baja {int((T.salto<0).sum())}")


def media_t(df, col):
    # ARREGLO tras la primera pasada completa: sig_d falta en algunas filas y las columnas en sigma
    # diaria (Pd, E) salian nan. Se quitan las filas sin dato de esa columna; P no tiene ninguna.
    df = df[df[col].notna()]
    y = df[col].values.astype(float)
    if len(y) < 10:
        return np.nan, np.nan, len(y)
    b, t = ols_agrupado(y, np.ones((len(y), 1)), df.gid.values)
    return float(b[0]), float(t[0]), len(y)


def fila(nombre, df, col="P_adj"):
    m, t, n = media_t(df, col)
    return f"| {nombre} | {n} | {df.dia.nunique()} | {m:+.4f} | {t:.2f} |"


LIS = listón(N_PRUEBA)
print("\n## Medida principal (P en sigmas de la noche, decimo superior, menos la media de las elegibles "
      "de la sesion)\n")
print("| corte | eventos | sesiones | P | t |\n|---|---|---|---|---|")
print(fila("**todo 2016-06 a 2024-05**", T))
print(fila("sin restar la media de la sesion (P bruto, descriptivo)", T, "P"))
print(fila("en sigmas DIARIAS (descriptivo)", T, "Pd_adj"))
print(fila("tramos malos", T[T.malo]))
print(fila("resto (al alza)", T[~T.malo]))
print(fila("M4 saltos al alza (se vende)", T[T.salto > 0]))
print(fila("M4 saltos a la baja (se compra)", T[T.salto < 0]))
for y in sorted(T.dia.dt.year.unique()):
    print(fila(f"año {y}", T[T.dia.dt.year == y]))
b_dd, t_dd, _ = dentro_de_sesion(X.P.values, X.top.values.astype(float), X.gid.values)
print(f"\n(descriptivo) dentro_de_sesion del motor, decimo superior contra el resto de elegibles: "
      f"{b_dd:+.4f} sigma_n, t {t_dd:.2f}")
P0, tP, nP = media_t(T, "P_adj")
print(f"liston para la prueba n.º {N_PRUEBA}: {LIS:.2f}")

# ------------------------------------------------------------------ pendientes
print("\n## Pendientes dentro de la sesion: residual de la noche ~ salto + placebo (todas las elegibles)\n")


def pendientes(df):
    cols = ["res_n", "salto", "placebo"]
    dm = df[cols] - df.groupby("dia")[cols].transform("mean")
    b, t = ols_agrupado(dm.res_n.values, dm[["salto", "placebo"]].values, df.gid.values)
    return b, t


b, t = pendientes(X)
fr_s, fr_p = -b[0], -b[1]
print(f"fraccion devuelta del salto (subasta): {fr_s*100:+.1f}% (t de la pendiente {t[0]:.2f})")
print(f"fraccion devuelta del placebo (continuo): {fr_p*100:+.1f}% (t {t[1]:.2f})")
bt, tt = pendientes(T)
print(f"(descriptivo, solo decimo superior) salto {-bt[0]*100:+.1f}% (t {tt[0]:.2f}), "
      f"placebo {-bt[1]*100:+.1f}% (t {tt[1]:.2f})")
m1 = fr_s >= 1.5 * fr_p
print(f"M1: subasta {fr_s*100:+.1f}% frente a 1,5 x placebo = {1.5*fr_p*100:+.1f}% -> "
      f"{'CUMPLE' if m1 else 'FALLA'}")
# placebo del mismo tamano: decimo superior por |placebo/sigma_n| y su pago (descriptivo)
X["zp"] = X.placebo / X.sig_n
X["pct_p"] = X.groupby("dia").zp.transform(lambda s: s.abs().rank(pct=True))
X["Pp"] = -np.sign(X.placebo) * X.res_n / X.sig_n
X["Pp_adj"] = X.Pp - X.groupby("dia").Pp.transform("mean")
mp, tp_, np_ = media_t(X[X.pct_p > 1 - DECIMO], "Pp_adj")
print(f"(descriptivo) P del decimo superior de |placebo/sigma_n|, apostando contra el placebo: "
      f"{mp:+.4f} sigma_n, t {tp_:.2f}, {np_} eventos")

# ------------------------------------------------------------------ M2

# ================================================================== 022: lo nuevo
X["anio"] = X.dia.dt.year
X["topp"] = X.pct_p > 1 - DECIMO
print("\n## 022 — fuente de minutos por año (% de acciones-dia con vela >= 16:00, Polygon)\n")
print(X.groupby("anio").poly.mean().mul(100).round(1).to_string())
print("\n## 022 — salto (subasta) y placebo (continuo), decimo superior, por año\n")
print("| año | P salto | t | P placebo | t | frac. salto | t | frac. placebo | t |\n|---|---|---|---|---|---|---|---|---|")
for y, g in X.groupby("anio"):
    a = media_t(g[g.top], "P_adj"); b = media_t(g[g.topp], "Pp_adj"); bb, tt = pendientes(g)
    print(f"| {y} | {a[0]:+.4f} | {a[1]:.2f} | {b[0]:+.4f} | {b[1]:.2f} | {-bb[0]*100:+.1f}% | {tt[0]:.2f} | {-bb[1]*100:+.1f}% | {tt[1]:.2f} |")
for nom, g in [("2016-2021", X[X.anio <= 2021]), ("2022-2024", X[X.anio >= 2022])]:
    a = media_t(g[g.top], "P_adj"); b = media_t(g[g.topp], "Pp_adj"); bb, tt = pendientes(g)
    print(f"| **{nom}** | {a[0]:+.4f} | {a[1]:.2f} | {b[0]:+.4f} | {b[1]:.2f} | {-bb[0]*100:+.1f}% | {tt[0]:.2f} | {-bb[1]*100:+.1f}% | {tt[1]:.2f} |")

print("\n## 022 — misma sesion, distinta fuente: decimo superior partido por fuente (P ya centrado en la sesion)\n")
print("| tramo | fuente | eventos salto | P salto | t | eventos placebo | P placebo | t |\n|---|---|---|---|---|---|---|---|")
for nom, g in [("2016-2020", X[X.anio <= 2020]), ("2021", X[X.anio == 2021]), ("2022-2024", X[X.anio >= 2022])]:
    for f in (0, 1):
        gs = g[g.top & (g.poly == f)]; gp = g[g.topp & (g.poly == f)]
        a = media_t(gs, "P_adj"); b = media_t(gp, "Pp_adj")
        print(f"| {nom} | {'Polygon' if f else 'AV'} | {a[2]} | {a[0]:+.4f} | {a[1]:.2f} | {b[2]} | {b[0]:+.4f} | {b[1]:.2f} |")

print("\n## 022 — tamaño del salto por año y fuente (mediana |salto| en pb, todas las elegibles)\n")
print((X.assign(a=X.salto.abs()*1e4).groupby(["anio","poly"]).a.median().round(1)).to_string())
print(f"\n[{time.time()-T0:.0f}s] fin 022")
