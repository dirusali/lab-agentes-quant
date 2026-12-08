"""Medida de la idea 011 (la cola no es de saltos). Lo escribe el implementador.

La idea (§6) dice que `correr.py` no puede medirla: E1 tiene reglas de ORACULO que miran al futuro
a proposito (son el techo de cualquier pieza "no dormir resultados", no estrategias), y E2 no marca
sesiones sino que pone TAMANO a cada sesion. Se mide aqui, sin tocar motor ni correr, con
TRAMOS_MALOS del motor. No es prueba del registro (idea §4, ultimo parrafo).

Pasos, en el orden de la idea (§7):
  0. Reproduccion de contrastes/018 (cobertura = media del corte). Solo para comprobar que el
     universo y los sorteos son los mismos; no decide nada.
  E1. Lo mismo con cobertura NEGOCIABLE: cada plaza se cubre con beta x SPY, beta de 60 sesiones
      hasta D-1. Prediccion: sin ventaja 1,6-2,8% de dias < -1.000; oraculo |hueco|>=4% > 1,4%.
      MUERE (y E2/E3 no se corren) si el oraculo |hueco|>=4% baja del 1,0%.
  E2. Libro de riesgo constante: K_D = c / s_D, tope 300.000 EUR, c tal que la media de K_D en el
      tramo sea 150.000. s_D = media exponencial (vida media 10 sesiones) de la desviacion
      transversal de los residuos de E1 de las elegibles, HASTA D-1, x sqrt(30) x 5.000.
      Prediccion: <= 1,0% dias < -1.000; ningun dia < -2.000 en >= 4 de 5 sorteos;
      <= 2,0% en tramos malos; capital medio en tramos malos <= 110.000.
      MUERE si > 1,3% de dias < -1.000.
  E3. Ventaja ficticia de +0,03 sigmas diarias por plaza; libro fijo frente a riesgo constante.
      Prediccion: el riesgo constante pierde < 15% de la media en EUR y gana > 20% en
      media / |percentil 1|. MUERE si pierde > 30% de la media.

Datos: daily.parquet de raw_stocks, cada serie CORTADA en 2024-05-31 nada mas leerla.

    /opt/lopez_prado/venv/bin/python -I -u bitacora/contrastes/019_medida_de_la_011.py
"""
import glob
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/opt/lab")
from criba.motor import TRAMOS_MALOS  # noqa: E402

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
PLAZAS, EUR = 30, 5000.0
K_FIJO = PLAZAS * EUR            # 150.000
TOPE = 2 * K_FIJO                # 300.000
REPETICIONES = 5
SEMILLA = 11                     # la misma de contrastes/018: mismos sorteos
VENTANA_BETA = 60
VIDA_MEDIA = 10
VENTAJA = 0.03                   # sigmas diarias por plaza (E3)


def leer(p):
    d = pd.read_parquet(p)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    d.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
    return d[d.index <= HASTA]   # el examen no entra en ningun calculo


spy = leer(R + "/SPY/daily.parquet").Close.astype(float)
r_spy = spy / spy.shift() - 1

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
    x = pd.DataFrame({
        "t": t,
        "r": r,
        "gap": o / c.shift() - 1,
        "v1": (v / v.rolling(20).median().shift(1)).shift(1),
        "liq": (c * v).rolling(20).median().shift(1),
    })
    # columnas nuevas: NO entran en el dropna para conservar el universo de 018 tal cual
    rs = r_spy.reindex(x.index)
    # ARREGLO del implementador tras la primera pasada: los precios corruptos de BMC y TIE
    # (|r| > 60%, la misma regla que quita esas filas en 018) entraban en la ventana de la beta y
    # daban betas de 20 a 70 y un "peor dia" de -300.000 EUR. Esos retornos se quitan de la ventana;
    # una ventana que los contenga se queda sin beta (y la plaza se cubre con beta = 1).
    r = r.where(r.abs() <= 0.6)
    cov = r.rolling(VENTANA_BETA, min_periods=VENTANA_BETA).cov(rs)
    var = rs.rolling(VENTANA_BETA, min_periods=VENTANA_BETA).var()
    beta = (cov / var).shift(1)                                   # hasta D-1
    # sigma propia del residuo negociable, 60 sesiones hasta D-1, sobre la serie entera de la
    # accion (solo para la ventaja ficticia de E3)
    b1 = beta.fillna(1.0)
    sig = (r - b1 * rs).rolling(VENTANA_BETA, min_periods=20).std().shift(1)
    x = x[(x.index >= DESDE) & (x.index <= HASTA)].dropna()
    x["beta"] = beta.reindex(x.index)
    x["rspy"] = rs.reindex(x.index)
    x["sig_e"] = sig.reindex(x.index)
    partes.append(x)

X = pd.concat(partes)
X["orden"] = np.arange(len(X))   # orden del concat de 018: los sorteos dependen de el
X["dia"] = X.index
X["rk"] = X.groupby("dia").liq.rank(ascending=False)
X = X[X.rk <= 400]
print("acciones-dia (top 400 liquidez):", len(X), "| acciones distintas:", X.t.nunique())
print("filas con |r|>60% que se quitan:", int((X.r.abs() > 0.6).sum()))
X = X[X.r.abs() <= 0.6].copy()
print("filas sin rspy (dia sin SPY):", int(X.rspy.isna().sum()))
sin_beta = X.beta.isna()
print(f"filas sin beta de 60 sesiones (se cubren con beta = 1): {int(sin_beta.sum())} "
      f"({sin_beta.mean()*100:.2f}%)")
X["beta"] = X.beta.fillna(1.0)
print(f"beta: mediana {X.beta.median():.2f}, p1 {X.beta.quantile(.01):.2f}, p99 {X.beta.quantile(.99):.2f}")

X["e_media"] = X.r - X.dia.map(X.groupby("dia").r.mean())          # cobertura de 018
X["e"] = X.r - X.beta * X.rspy                                      # cobertura negociable (E1)

print(f"filas sin sigma propia (se usa la mediana del corte de ese dia): {int(X.sig_e.isna().sum())}")
X["sig_e"] = X.sig_e.fillna(X.groupby("dia").sig_e.transform("median"))
X = X.sort_values("orden")

# ---------------------------------------------------------------- prevision de dispersion (E2)
disp = X.groupby("dia").e.std()                                    # desviacion transversal del dia
s_prev = disp.ewm(halflife=VIDA_MEDIA, adjust=True).mean().shift(1) * np.sqrt(PLAZAS) * EUR  # hasta D-1

reglas = {
    "todas las plazas (cero ventaja)": lambda s: np.ones(len(s), bool),
    "sin vispera de volumen >= 2x (causal)": lambda s: ~(s.v1.values >= 2),
    "ORACULO: sin |hueco| >= 4%": lambda s: np.abs(s.gap.values) < 0.04,
    "ORACULO: sin |hueco| >= 2%": lambda s: np.abs(s.gap.values) < 0.02,
    "ORACULO: sin |r del dia| >= 8%": lambda s: np.abs(s.r.values) < 0.08,
}
rng = np.random.default_rng(SEMILLA)
G = [(d, s) for d, s in X.groupby("dia") if len(s) >= 100]
pnl_m = {k: [] for k in reglas}
pnl_b = {k: [] for k in reglas}
quit = {k: [] for k in reglas}
ventaja = []
dias, rep_de = [], []
for rep in range(REPETICIONES):
    for dia, s in G:
        ss = s.iloc[rng.choice(len(s), PLAZAS, replace=False)]
        for k, f in reglas.items():
            keep = f(ss)
            pnl_m[k].append(EUR * ss.e_media.values[keep].sum())
            pnl_b[k].append(EUR * ss.e.values[keep].sum())
            quit[k].append(int((~keep).sum()))
        ventaja.append(EUR * VENTAJA * ss.sig_e.values.sum())
        dias.append(dia)
        rep_de.append(rep)

dias = pd.DatetimeIndex(dias)
rep_de = np.array(rep_de)
malo = np.zeros(len(dias), bool)
for a, b in TRAMOS_MALOS:
    malo |= (dias >= a) & (dias <= b)


def fila(k, q):
    por_sorteo = [(q[rep_de == i] < -1000).mean() * 100 for i in range(REPETICIONES)]
    return (f"| {k} | {np.mean(quit[k]) if k in quit else 0:.2f} | {q.std():.0f} | {np.quantile(q, .01):.0f} "
            f"| {(q < -1000).mean()*100:.2f} | {min(por_sorteo):.2f}-{max(por_sorteo):.2f} "
            f"| {(q < -2000).mean()*100:.2f} | {q.min():.0f} "
            f"| {(q[malo] < -1000).mean()*100:.2f} | {(q[~malo] < -1000).mean()*100:.2f} |")


CAB = ("| regla | plazas fuera/dia | sd EUR/dia | percentil 1 | % dias < -1.000 | rango en los 5 sorteos "
       "| % dias < -2.000 | peor dia | % < -1.000 en tramos malos | fuera |\n"
       "|---|---|---|---|---|---|---|---|---|---|")

print(f"\n## 0. Reproduccion de contrastes/018 (cobertura = media del corte), {len(G)} sesiones x {REPETICIONES} sorteos\n")
print(CAB)
for k in reglas:
    print(fila(k, np.array(pnl_m[k])))

print(f"\n## E1. Cobertura negociable (beta de {VENTANA_BETA} sesiones hasta D-1 x SPY)\n")
print(CAB)
for k in reglas:
    print(fila(k, np.array(pnl_b[k])))
q0 = np.array(pnl_b["todas las plazas (cero ventaja)"])
qo = np.array(pnl_b["ORACULO: sin |hueco| >= 4%"])
p0, po = (q0 < -1000).mean() * 100, (qo < -1000).mean() * 100
print(f"\nPrediccion E1: sin ventaja entre 1,6% y 2,8% -> {p0:.2f}% "
      f"({'dentro' if 1.6 <= p0 <= 2.8 else 'FUERA'}); oraculo |hueco|>=4% > 1,4% -> {po:.2f}% "
      f"({'si' if po > 1.4 else 'NO'}).")
muere_e1 = po < 1.0
print(f"Regla de muerte E1 (oraculo < 1,0%): {'MUERE: E2 y E3 no se corren' if muere_e1 else 'no muere'}.")
print(f"sd del libro cubierto con beta: {q0.std():.0f} EUR/dia -> +300 EUR/dia son {300/q0.std():.2f} sd "
      f"(Sharpe anual ~{300/q0.std()*np.sqrt(252):.1f}).")
if muere_e1:
    sys.exit(0)

# ---------------------------------------------------------------- E2
sp = s_prev.reindex(dias).values
print(f"\n## E2. Libro de riesgo constante\n")
print(f"sesiones sin prevision (primer dia del tramo): {int(np.isnan(sp[:len(G)]).sum())} "
      "-> ese dia se usa el capital fijo de 150.000")
inv = 1.0 / sp
sp_ses = s_prev.reindex(pd.DatetimeIndex([d for d, _ in G])).values
inv_ses = 1.0 / sp_ses


def capital(c, inv_):
    k = np.minimum(c * inv_, TOPE)
    return np.where(np.isnan(k), K_FIJO, k)


def calibrar(mascara):
    lo, hi = 0.0, 1e12
    for _ in range(200):
        c = 0.5 * (lo + hi)
        if capital(c, inv_ses[mascara]).mean() < K_FIJO:
            lo = c
        else:
            hi = c
    return 0.5 * (lo + hi)


ses = pd.DatetimeIndex([d for d, _ in G])
c_todo = calibrar(np.ones(len(ses), bool))
c_1617 = calibrar(ses <= pd.Timestamp("2017-12-31"))
K_ses = capital(c_todo, inv_ses)
malo_ses = np.zeros(len(ses), bool)
for a, b in TRAMOS_MALOS:
    malo_ses |= (ses >= a) & (ses <= b)
print(f"escala c fijada con todo el tramo: capital medio {K_ses.mean():,.0f} EUR; "
      f"dias en el tope de 300.000: {(K_ses >= TOPE - 1).mean()*100:.1f}%; "
      f"capital minimo {K_ses.min():,.0f}; p10 {np.quantile(K_ses, .1):,.0f}; p90 {np.quantile(K_ses, .9):,.0f}")
print(f"capital medio en tramos malos: {K_ses[malo_ses].mean():,.0f} EUR; fuera: {K_ses[~malo_ses].mean():,.0f} EUR")

esc = capital(c_todo, inv) / K_FIJO
esc_1617 = capital(c_1617, inv) / K_FIJO
print("\n" + CAB)
print(fila("fijo, cero ventaja (= E1)", q0))
q2 = q0 * esc
print(fila("RIESGO CONSTANTE, cero ventaja", q2))
q2b = q0 * esc_1617
print(fila("(descriptivo) riesgo constante con c fijada solo con 2016-2017", q2b))
print(f"\n(con c de 2016-2017 el capital medio de 2018-06 a 2024-05 sale "
      f"{capital(c_1617, inv_ses)[ses >= pd.Timestamp('2018-01-01')].mean():,.0f} EUR)")
ndos = [int((q2[rep_de == i] < -2000).sum()) for i in range(REPETICIONES)]
p2 = (q2 < -1000).mean() * 100
pm = (q2[malo] < -1000).mean() * 100
print(f"\ndias < -2.000 por sorteo: {ndos}")
print("\n| medida | prediccion | resultado | ¿cumple? |\n|---|---|---|---|")
print(f"| % dias < -1.000 | <= 1,0% | {p2:.2f}% | {'si' if p2 <= 1.0 else 'no'} |")
print(f"| dias < -2.000 | 0 en >= 4 de 5 sorteos | {sum(n == 0 for n in ndos)} de 5 sorteos con 0 "
      f"| {'si' if sum(n == 0 for n in ndos) >= 4 else 'no'} |")
print(f"| % < -1.000 en tramos malos | <= 2,0% | {pm:.2f}% | {'si' if pm <= 2.0 else 'no'} |")
print(f"| capital medio en tramos malos | <= 110.000 | {K_ses[malo_ses].mean():,.0f} "
      f"| {'si' if K_ses[malo_ses].mean() <= 110000 else 'no'} |")
print(f"\nRegla de muerte E2 (> 1,3% de dias < -1.000): {'MUERE' if p2 > 1.3 else 'no muere'} ({p2:.2f}%).")

# calidad de la prevision: realizado del libro frente a previsto
real = pd.Series(np.abs(q0), index=dias).groupby(level=0).mean() * np.sqrt(np.pi / 2)
cr = np.corrcoef(np.log(real.reindex(ses).values[~np.isnan(sp_ses)]),
                 np.log(sp_ses[~np.isnan(sp_ses)]))[0, 1]
print(f"\ncorrelacion (log) entre la desviacion prevista del dia y la realizada del libro fijo "
      f"(media de |pnl| de los 5 sorteos x raiz(pi/2)): {cr:.2f}")
z = q0 / np.where(np.isnan(sp), np.nan, sp)
print(f"pnl del libro fijo / desviacion prevista: sd {np.nanstd(z):.2f}; p1 {np.nanquantile(z, .01):.2f}; "
      f"% por debajo de -2,33 {(z < -2.33).mean()*100:.2f}% (normal: 1,0%)")

# ---------------------------------------------------------------- E3
v = np.array(ventaja)
print(f"\n## E3. Ventaja ficticia de +{VENTAJA} sigmas diarias por plaza\n")
print(f"ventaja media del libro fijo: {v.mean():.1f} EUR/dia (sigma propia mediana del residuo: "
      f"{X.sig_e.median()*100:.2f}% diario)")
f_fijo = q0 + v
f_rc = (q0 + v) * esc
print("| libro | media EUR/dia | sd | percentil 1 | media / |p1| | % dias < -1.000 |\n|---|---|---|---|---|---|")
for nom, q in (("fijo", f_fijo), ("riesgo constante", f_rc)):
    print(f"| {nom} | {q.mean():.1f} | {q.std():.0f} | {np.quantile(q, .01):.0f} | "
          f"{q.mean()/abs(np.quantile(q, .01)):.4f} | {(q < -1000).mean()*100:.2f} |")
perd = 1 - f_rc.mean() / f_fijo.mean()
gana = (f_rc.mean() / abs(np.quantile(f_rc, .01))) / (f_fijo.mean() / abs(np.quantile(f_fijo, .01))) - 1
print(f"\nmedia perdida por el riesgo constante: {perd*100:.1f}% (prediccion < 15%; muere si > 30%)")
print(f"ganancia en media/|p1|: {gana*100:+.1f}% (prediccion > +20%)")
print(f"Regla de muerte E3: {'MUERE' if perd > 0.30 else 'no muere'}.")
# solo la parte de la ventaja (sin ruido de muestra): cuanto se pierde de la ventaja pura
print(f"(parte sin ruido: ventaja pura escalada / ventaja pura fija = {(v*esc).mean()/v.mean():.3f})")
