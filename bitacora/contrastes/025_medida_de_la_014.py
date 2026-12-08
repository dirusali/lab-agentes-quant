"""Medida de la idea 014 (el inventario del creador de mercado se devuelve en la hora siguiente).
Lo escribe el implementador.

La idea dice que `correr.py` no la puede medir: la apuesta dura de 15 a 60 MINUTOS, y la vara solo
etiqueta de cierre a cierre en sesiones. Se mide aqui, sin tocar motor ni correr, con `ols_agrupado`,
`dentro_de_sesion`, `listón` y `TRAMOS_MALOS` del motor. La tabla la construye `tabla_ticker` del
muestreo del creativo (`criba/muestreos/inventario_intradia.py`), sin cambiarle nada.
Cuenta como UNA prueba del registro (idea §4): la n.º 8, liston sqrt(2 ln 8) = 2,04.
El ridge de la segunda pregunta (prueba n.º 9) NO se corre aqui: la idea (§4, «Orden y coste») lo deja
para cuando el cauce quede en pie o lo pida el humano. La tabla se guarda para poder correrlo despues sin
volver a leer los minutos.

Pasos:
  1. Universo: cada sesion, las 400 mas liquidas por mediana de 20 sesiones de C*V hasta D-1 (como 021).
  2. Para cada accion que entra alguna vez, `tabla_ticker` sobre toda su serie (lo necesita: sigma y
     volumen normal salen de las 20 sesiones previas), y se quedan las filas (accion, sesion) del universo.
  3. Filtro de la idea (§5): fuera las acciones-dia con alguna ventana de |retorno| > 25%.
  4. P = -signo(z) * y_s60 para todas las elegibles; P_adj = P - media de P de las elegibles de la misma
     sesion y hora. Evento: |z| > 1,5 y vrel > 2. Media de P_adj en los eventos, t agrupado por sesion.
  5. Cortes de la misma tabla (no suben el liston): 15/30 min, hora, año, tramos, 2022-2024, tercil de
     vrel, placebo de volumen bajo, bruto, entrada en H en vez de H+1, accion-dias que cruzan un split.

Datos: raw_stocks; cada serie diaria CORTADA en 2024-05-31 nada mas leerla, y solo se abren ficheros de
minutos con fecha <= 2024-05-31 (se comprueba la fecha antes de abrir). Igual que la 021.

    /opt/lopez_prado/venv/bin/python -I -u bitacora/contrastes/025_medida_de_la_014.py
"""
import glob
import sys
import time
from multiprocessing import get_context

import numpy as np
import pandas as pd

sys.path.insert(0, "/opt/lab")
from criba.motor import TRAMOS_MALOS, ols_agrupado, dentro_de_sesion, listón, cargar_minutos  # noqa: E402
from criba.muestreos import inventario_intradia as M  # noqa: E402

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
N_UNIV = 400
TOPE_VENTANA = 0.25      # idea §5
Z_EV, V_EV, V_PLACEBO = 1.5, 2.0, 1.0   # idea §3 y §4 (c)
TOL_SPLIT = 0.02         # decision del implementador (misma tolerancia que la k de la 021)
CAPITAL = 150000.0       # idea §4: «150.000 EUR repartidos por hora»
N_PRUEBA = 8
SALIDA_TABLA = "/opt/lab/bitacora/contrastes/025_tabla_de_la_014.parquet"
T0 = time.time()


def leer(p):
    d = pd.read_parquet(p)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    d.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
    return d[d.index <= HASTA]   # el examen no entra en ningun calculo


def minutos_seguros(ticker, dia):
    if pd.Timestamp(dia) > HASTA:   # nunca abrir el examen
        return None
    return cargar_minutos(ticker, dia)


# ------------------------------------------------------------------ universo
partes = []
for p in sorted(glob.glob(R + "/*/daily.parquet")):
    t = p.split("/")[-2]
    if t == "SPY":
        continue
    d = leer(p)
    if len(d) < 300:
        continue
    liq = (d.Close.astype(float) * d.Volume.astype(float)).rolling(20).median().shift(1)
    x = pd.DataFrame({"t": t, "liq": liq})
    x = x[(x.index >= DESDE) & x.liq.notna()]
    partes.append(x)
U = pd.concat(partes)
U["dia"] = U.index
U["rk"] = U.groupby("dia").liq.rank(ascending=False, method="first")
U = U[U.rk <= N_UNIV][["t", "dia"]].reset_index(drop=True)
print(f"universo: {len(U)} acciones-dia, {U.t.nunique()} acciones distintas, {U.dia.nunique()} sesiones")

# ------------------------------------------------------------------ SPY en minutos, una vez
spy_d = leer(R + "/SPY/daily.parquet")
SPY = {}
for dia in spy_d.index:
    SPY[dia] = M._dia_a_arrays(minutos_seguros("SPY", dia))
print(f"[{time.time()-T0:.0f}s] SPY en minutos: {sum(v is not None for v in SPY.values())} sesiones utiles")


# ------------------------------------------------------------------ tabla por accion
def una(t):
    diario = leer(f"{R}/{t}/daily.parquet")
    o930, opens = {}, {}

    def cm(tk, dia):   # envoltorio: guarda la apertura de 09:30 (para los splits) y las aperturas por minuto
        m = minutos_seguros(tk, dia)
        if tk == t:
            a = M._dia_a_arrays(m)
            if a is not None:
                o930[pd.Timestamp(dia)] = a["O"][0]
                opens[pd.Timestamp(dia)] = (a["O"], a["C"])
        return m
    try:
        tab = M.tabla_ticker(t, diario, cm, spy_min=SPY)
    except Exception as e:  # noqa: BLE001
        return t, None, repr(e)
    if tab.empty:
        return t, tab, ""
    tab["sesion"] = pd.to_datetime(tab["sesion"])
    # entrada en H (la vela justo despues de la ventana) en vez de H+1: solo para el corte (d) de la idea
    yH = np.full(len(tab), np.nan)
    for i, (dia, H, b, sig) in enumerate(zip(tab.sesion, tab.hora, tab.beta, tab.sig_h)):
        aO, aC = opens[dia]
        sO, sC = SPY[dia]["O"], SPY[dia]["C"]
        pe, px = M._px(aO, aC, H), M._px(aO, aC, H + 60)
        se, sx = M._px(sO, sC, H), M._px(sO, sC, H + 60)
        if np.isfinite([pe, px, se, sx]).all():
            yH[i] = (np.log(px / pe) - b * np.log(sx / se)) / sig
    tab["y_s60_H"] = yH
    # k = apertura del diario (ajustado) / apertura de la vela 09:30 (sin ajustar); cambia en un split
    k = (diario.Open.astype(float) / pd.Series(o930, dtype=float).reindex(diario.index))
    kk = k.ffill()
    cruza = (kk.rolling(M.LOOK + 1, min_periods=1).max() / kk.rolling(M.LOOK + 1, min_periods=1).min() - 1) > TOL_SPLIT
    tab["cruza_split"] = cruza.reindex(tab.sesion).fillna(False).values
    return t, tab, ""


tickers = sorted(U.t.unique())
tablas, errores = [], []
with get_context("fork").Pool(7) as pool:
    for i, (t, tab, err) in enumerate(pool.imap_unordered(una, tickers, chunksize=1)):
        if err:
            errores.append((t, err))
        elif tab is not None and len(tab):
            tablas.append(tab)
        if (i + 1) % 50 == 0:
            print(f"[{time.time()-T0:.0f}s] tablas: {i+1}/{len(tickers)} acciones")
print(f"[{time.time()-T0:.0f}s] tablas listas; acciones con error: {len(errores)} {errores[:5]}")
X = pd.concat(tablas, ignore_index=True)
X.to_parquet(SALIDA_TABLA)
print(f"filas de tabla_ticker (todas las acciones, todas las sesiones): {len(X)}; guardada en {SALIDA_TABLA}")

# ------------------------------------------------------------------ elegibles
X = X.merge(U.rename(columns={"t": "ticker", "dia": "sesion"}), on=["ticker", "sesion"], how="inner")
X = X[(X.sesion >= DESDE) & (X.sesion <= HASTA)]
print(f"filas en el universo de 400: {len(X)} ({X.ticker.nunique()} acciones, {X.sesion.nunique()} sesiones)")
X["r_ventana"] = X.z * X.sig_h + X.beta * X.r_spy_win
malo_dia = (np.exp(X.r_ventana) - 1).abs() > TOPE_VENTANA
dias_malos = X.loc[malo_dia, ["ticker", "sesion"]].drop_duplicates()
print(f"acciones-dia con alguna ventana de |retorno| > 25% que se quitan: {len(dias_malos)}")
X = X.merge(dias_malos.assign(_m=1), on=["ticker", "sesion"], how="left")
X = X[X._m.isna()].drop(columns="_m")
print(f"filas sin y_s60 (falta la vela de salida) que se quitan: {int(X.y_s60.isna().sum())}")
X = X[X.y_s60.notna()].copy()

X["s"] = -np.sign(X.z)
X["gid"] = X.sesion.values.astype("datetime64[D]").astype(np.int64)
X["gsh"] = X.gid * 1000 + X.hora
for c in ("y_s15", "y_s30", "y_s60", "yb_s60", "y_s60_H"):
    X["P_" + c] = X.s * X[c]
    X["A_" + c] = X["P_" + c] - X.groupby("gsh")["P_" + c].transform("mean")
X["ev"] = (X.z.abs() > Z_EV) & (X.vrel > V_EV)
X["plac"] = (X.z.abs() > Z_EV) & (X.vrel < V_PLACEBO)
malo = np.zeros(len(X), bool)
for a, b in TRAMOS_MALOS:
    malo |= (X.sesion >= a).values & (X.sesion <= b).values
X["malo"] = malo
X["anio"] = X.sesion.dt.year
E = X[X.ev].copy()
print(f"elegibles: {len(X)} filas (accion x sesion x hora), {X.sesion.nunique()} sesiones")
print(f"sigma de la ventana de 60 min (sig_h): mediana {X.sig_h.median()*100:.3f}%; en eventos {E.sig_h.median()*100:.3f}%")
print(f"eventos (|z| > 1,5 y vrel > 2): {len(E)} ({len(E)/len(X)*100:.2f}% de las elegibles); "
      f"por sesion y hora con algun evento: mediana {E.groupby('gsh').size().median():.0f}; "
      f"sesiones-hora con algun evento: {E.gsh.nunique()} de {X.gsh.nunique()}")
print(f"  al alza (se vende) {int((E.z > 0).sum())}, a la baja (se compra) {int((E.z < 0).sum())}; "
      f"mediana |z| {E.z.abs().median():.2f}, mediana vrel {E.vrel.median():.2f}")
print(f"  eventos en acciones-dia que cruzan un split en las 20 sesiones previas: {int(E.cruza_split.sum())} "
      f"({E.cruza_split.mean()*100:.1f}%); en elegibles: {X.cruza_split.mean()*100:.1f}%")


def media_t(df, col):
    df = df[df[col].notna()]
    y = df[col].values.astype(float)
    if len(y) < 10:
        return np.nan, np.nan, len(y)
    b, t = ols_agrupado(y, np.ones((len(y), 1)), df.gid.values)
    return float(b[0]), float(t[0]), len(y)


def fila(nombre, df, col="A_y_s60"):
    m, t, n = media_t(df, col)
    return f"| {nombre} | {n} | {df.sesion.nunique()} | {m:+.4f} | {t:.2f} |"


CAB = "| corte | eventos | sesiones | pago (sigmas de la ventana) | t |\n|---|---|---|---|---|"
LIS = listón(N_PRUEBA)
P0, tP, nP = media_t(E, "A_y_s60")
print(f"\n## Medida principal: pago = -signo(z) x y_s60, menos la media de las elegibles de la misma sesion y hora\n")
print(CAB)
print(fila("**todo 2016-06 a 2024-05, salida a 60 min**", E))
print(fila("salida a 15 min", E, "A_y_s15"))
print(fila("salida a 30 min", E, "A_y_s30"))
print(fila("sin restar la media de la sesion y hora (descriptivo)", E, "P_y_s60"))
print(fila("bruto (sin quitar beta x SPY), menos media de sesion y hora", E, "A_yb_s60"))
print(fila("entrada en H (sin el minuto de margen)", E, "A_y_s60_H"))
print(fila("tramos malos", E[E.malo]))
print(fila("resto", E[~E.malo]))
print(fila("**2022-2024 (hasta 2024-05)**", E[E.anio >= 2022]))
print(fila("2016-2021", E[E.anio < 2022]))
print(fila("al alza (se vende)", E[E.z > 0]))
print(fila("a la baja (se compra)", E[E.z < 0]))
print(fila("sin acciones-dia que cruzan un split", E[~E.cruza_split]))
for y in sorted(E.anio.unique()):
    print(fila(f"año {y}", E[E.anio == y]))
for H in M.DECISIONES:
    hh = f"{9 + (30 + H) // 60}:{(30 + H) % 60:02d}"
    print(fila(f"decision a las {hh}", E[E.hora == H]))
b_dd, t_dd, u_dd = dentro_de_sesion(X.P_y_s60.values, X.ev.values.astype(float), X.gsh.values)
print(f"\n(descriptivo) dentro_de_sesion del motor con grupo = sesion y hora, eventos contra el resto: "
      f"{b_dd:+.4f} sigmas, t {t_dd:.2f} (errores agrupados por sesion-hora, no por sesion), {u_dd} grupos")
print(f"liston para la prueba n.º {N_PRUEBA}: {LIS:.2f}")

# ------------------------------------------------------------------ dosis
print("\n## Dosis: terciles de vrel dentro de los eventos (cortes fijos sobre todos los eventos)\n")
q1, q2 = E.vrel.quantile([1 / 3, 2 / 3])
E["terc"] = np.where(E.vrel <= q1, 1, np.where(E.vrel <= q2, 2, 3))
print(f"cortes de vrel: {q1:.2f} y {q2:.2f}")
print(CAB)
pt = {}
for k_ in (1, 2, 3):
    print(fila(f"tercil {k_} de vrel", E[E.terc == k_]))
    pt[k_] = media_t(E[E.terc == k_], "A_y_s60")[0]
d31 = E[E.terc.isin([1, 3])]
b31, t31 = ols_agrupado(d31.A_y_s60.values, np.c_[np.ones(len(d31)), (d31.terc == 3).astype(float)], d31.gid.values)
print(f"alto - bajo: {b31[1]:+.4f} sigmas, t {t31[1]:.2f}")
print("\n(descriptivo) |z| > 1,5 por tramos de vrel, todos los tramos:")
print(CAB)
Z = X[X.z.abs() > Z_EV]
for a, b in ((0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 3), (3, 5), (5, np.inf)):
    print(fila(f"vrel en [{a}, {b})", Z[(Z.vrel >= a) & (Z.vrel < b)]))
print("\n(descriptivo) vrel > 2 por tramos de |z|:")
print(CAB)
V = X[X.vrel > V_EV]
for a, b in ((0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2.5), (2.5, 4), (4, np.inf)):
    print(fila(f"|z| en [{a}, {b})", V[(V.z.abs() >= a) & (V.z.abs() < b)]))

# ------------------------------------------------------------------ placebo (c)
Pl = X[X.plac]
print("\n## Placebo (c): |z| > 1,5 con volumen BAJO (vrel < 1)\n")
print(CAB)
print(fila("placebo, salida 60 min", Pl))
print(fila("placebo, salida 15 min", Pl, "A_y_s15"))
print(fila("placebo, 2022-2024", Pl[Pl.anio >= 2022]))
pp = media_t(Pl, "A_y_s60")[0]
EP = pd.concat([E.assign(_e=1.0), Pl.assign(_e=0.0)])
bep, tep = ols_agrupado(EP.A_y_s60.values, np.c_[np.ones(len(EP)), EP._e.values], EP.gid.values)
print(f"evento - placebo: {bep[1]:+.4f} sigmas, t {tep[1]:.2f}")

# ------------------------------------------------------------------ euros (estimacion de la idea §4)
print("\n## En euros (sin comisiones, §0.3): en cada sesion y hora con eventos, 150.000 EUR repartidos a partes iguales\n")
E["eur_res"] = CAPITAL * E.s * (E.y_s60 * E.sig_h)   # log-retorno residual frente a SPY ~ retorno cubierto
E["eur_bruto"] = CAPITAL * E.s * (E.yb_s60 * E.sig_h)
g = E.groupby("gsh")
Lh = pd.DataFrame({"res": g.eur_res.mean(), "bruto": g.eur_bruto.mean(), "gid": g.gid.first()})
Ld = Lh.groupby("gid")[["res", "bruto"]].sum()
n_ses = X.gid.nunique()
for c in ("res", "bruto"):
    s_ = Ld[c].reindex(X.gid.unique(), fill_value=0.0)
    print(f"{'cubierto beta x SPY' if c == 'res' else 'sin cubrir'}: media {s_.mean():+.1f} EUR/sesion "
          f"(sobre {n_ses} sesiones), sd {s_.std():.0f}, Sharpe anual {s_.mean()/s_.std()*np.sqrt(252):.2f}; "
          f"por año: " + ", ".join(f"{a}: {v:+.0f}" for a, v in
                                   s_.groupby(pd.to_datetime(s_.index, unit='D').year).mean().items()))
print(f"ordenes por sesion (entrada y salida de cada evento): mediana {2*E.groupby('gid').size().median():.0f}")

# ------------------------------------------------------------------ veredicto
pa, ta, _ = media_t(E[E.anio >= 2022], "A_y_s60")
pH = media_t(E, "A_y_s60_H")[0]
print("\n## Veredicto por las reglas de la idea (§4)\n")
print("| medida | prediccion | resultado | que la mata | ¿muere? |\n|---|---|---|---|---|")
print(f"| pago a 60 min | +0,03σ, t >= {LIS:.2f} | {P0:+.4f} (t {tP:.2f}) | (a) < +0,015σ | "
      f"{'SI' if P0 < 0.015 else 'no'}; t {'>=' if tP >= LIS else '<'} liston |")
print(f"| 2022-2024 | >= +0,015σ | {pa:+.4f} (t {ta:.2f}) | (b) <= 0 | {'SI' if pa <= 0 else 'no'} |")
print(f"| dosis (tercil alto - bajo) | >= +0,02σ | {b31[1]:+.4f} (t {t31[1]:.2f}) | — | "
      f"{'cumple' if b31[1] >= 0.02 else 'no cumple'} |")
print(f"| placebo vrel < 1 | menor que el evento | placebo {pp:+.4f}; evento - placebo {bep[1]:+.4f} (t {tep[1]:.2f}) | "
      f"(c) devuelve igual (decision: t de la diferencia < 2 o placebo >= evento) | "
      f"{'SI' if (tep[1] < 2 or pp >= P0) else 'no'} |")
print(f"| entrada H+1 frente a H | parecidas | H+1 {P0:+.4f}; H {pH:+.4f} | (d) H+1 mucho menor (decision: < mitad de H, con H > 0) | "
      f"{'SI' if (pH > 0 and P0 < 0.5 * pH) else 'no'} |")
print(f"| signo contrario | — | t {tP:.2f} | t <= -{LIS:.2f} es OTRA idea (continuacion) | "
      f"{'continuacion' if tP <= -LIS else 'no'} |")
print(f"\n[{time.time()-T0:.0f}s] fin")
