"""Contraste 020 (CRITICO, descriptivo, no es prueba del registro).
Reutiliza la carga de 019 tal cual. Pregunta: en un libro SIN ventaja con 150.000 EUR brutos,
¿cuanto mueve la cola la COBERTURA y cuanto el NUMERO DE PLAZAS? Sin oraculos, sin signo.

Cabecera original de 019:
Medida de la idea 011 (la cola no es de saltos). Lo escribe el implementador.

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


# ------------------------------------------------------------------ 020: cobertura x plazas
# Cobertura A: beta x SPY (019 E1). B: media del corte de las 400 (018; proxy de un libro largo-corto
# o de una cesta equiponderada). C: libro largo-corto mitad y mitad, cada pata cubierta con beta x SPY
# (negociable de verdad, sin cesta). D: A + cesta equiponderada (e - media de e del dia).
X["e_ls"] = X.e
G = [(d, s) for d, s in X.groupby("dia") if len(s) >= 300]
rng = np.random.default_rng(SEMILLA)
dias = []
res = {}
for n in (30, 60, 100, 200):
    eur = K_FIJO / n
    out = {"A beta x SPY, todo largo": [], "B media del corte, todo largo": [],
           "C largo-corto 50/50, beta x SPY": []}
    dd = []
    for rep in range(REPETICIONES):
        for dia, s in G:
            ii = rng.choice(len(s), n, replace=False)
            ss = s.iloc[ii]
            sgn = np.where(np.arange(n) < n // 2, 1.0, -1.0)
            out["A beta x SPY, todo largo"].append(eur * ss.e.values.sum())
            out["B media del corte, todo largo"].append(eur * ss.e_media.values.sum())
            out["C largo-corto 50/50, beta x SPY"].append(eur * (sgn * ss.e.values).sum())
            dd.append(dia)
    res[n] = (out, pd.DatetimeIndex(dd))

print("\n## 020. Libro sin ventaja, 150.000 EUR brutos, por cobertura y numero de plazas\n")
print("| plazas | EUR/plaza | cobertura | sd EUR/dia | p1 | % dias < -1.000 | % dias < -2.000 | peor dia | % < -1.000 tramos malos | fuera | semanas < -4.000 (%) |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for n, (out, dd) in res.items():
    malo = np.zeros(len(dd), bool)
    for a, b in TRAMOS_MALOS:
        malo |= (dd >= a) & (dd <= b)
    for k, q in out.items():
        q = np.array(q)
        # semanas: suma por semana natural dentro de cada sorteo
        rep = np.repeat(np.arange(REPETICIONES), len(G))
        w = pd.Series(q).groupby([rep, dd.to_period("W").astype(str)]).sum()
        print(f"| {n} | {K_FIJO/n:,.0f} | {k} | {q.std():.0f} | {np.quantile(q,.01):.0f} | {(q<-1000).mean()*100:.2f} "
              f"| {(q<-2000).mean()*100:.2f} | {q.min():.0f} | {(q[malo]<-1000).mean()*100:.2f} | {(q[~malo]<-1000).mean()*100:.2f} "
              f"| {(w<-4000).mean()*100:.2f} |")
cm = X.groupby("dia").e.mean()
print(f"\nmedia diaria del residuo beta x SPY de las 400: sd {cm.std()*100:.3f}% -> {cm.std()*K_FIJO:.0f} EUR/dia con 150.000 largos")
for a, b in [("2016-06-01","2018-05-31"),("2018-06-01","2020-05-31"),("2020-06-01","2022-05-31"),("2022-06-01","2024-05-31")]:
    m = cm[(cm.index>=a)&(cm.index<=b)]
    print(f"  {a[:7]}..{b[:7]}: sd {m.std()*100:.3f}%  media {m.mean()*1e4:+.2f} pb/dia")
