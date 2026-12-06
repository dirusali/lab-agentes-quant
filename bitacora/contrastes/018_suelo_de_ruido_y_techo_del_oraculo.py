"""Contraste 018 (creativo, vuelta 3 del 2026-12-06). DESCRIPTIVO: NO es prueba del registro.

Pregunta: la cola diaria de un libro de 30 plazas de 5.000 EUR, cubierto del mercado y SIN NINGUNA
ventaja, ¿de donde sale? ¿De saltos de una accion (resultados, noticias) o de ruido difuso?
Y: ¿cuanto la arreglaria, como mucho, "no dormir lo que va a saltar"?

Las reglas "oraculo" MIRAN AL FUTURO A PROPOSITO: quitan las plazas cuyo hueco de la manana
siguiente (o cuyo retorno del dia) es grande. No son estrategias: son el TECHO de cualquier pieza
de riesgo del tipo "no dormir resultados" (critica 008, rumbo 1), aunque tuvieramos el calendario
perfecto. Si el techo no llega al objetivo, la pieza tampoco.

Datos: daily.parquet de raw_stocks, 2016-06-01 a 2024-05-31 (el examen no se toca).
Universo: cada dia, las 400 mas liquidas por mediana de dolares negociados de 20 sesiones hasta D-1.
Libro: 30 plazas al azar entre ellas, 5.000 EUR cada una, de cierre D-1 a cierre D.
Cobertura: se resta a cada plaza la media del corte de ese dia (no es exactamente negociable;
la version con SPY y beta queda para el implementador, ver idea 011).
Se quitan 23 filas con |r| > 60% (casi todas BMC 2019-2020: precios corruptos, ver INCIDENCIAS).

Uso: /opt/lopez_prado/venv/bin/python -I bitacora/contrastes/018_suelo_de_ruido_y_techo_del_oraculo.py
"""
import glob

import numpy as np
import pandas as pd

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
PLAZAS, EUR = 30, 5000.0
REPETICIONES = 5
SEMILLA = 11

partes = []
for p in sorted(glob.glob(R + "/*/daily.parquet")):
    t = p.split("/")[-2]
    if t == "SPY":
        continue
    d = pd.read_parquet(p)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    d.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
    if len(d) < 300:
        continue
    c, o, v = d.Close.astype(float), d.Open.astype(float), d.Volume.astype(float)
    x = pd.DataFrame({
        "t": t,
        "r": c / c.shift() - 1,                     # cierre D-1 -> cierre D
        "gap": o / c.shift() - 1,                   # cierre D-1 -> apertura D (el hueco que se duerme)
        # volumen de la VISPERA (D-1) sobre la mediana de 20 sesiones hasta D-2: causal para quien
        # decide al cierre de D-1 si duerme la plaza
        "v1": (v / v.rolling(20).median().shift(1)).shift(1),
        "liq": (c * v).rolling(20).median().shift(1),
    })
    partes.append(x[(x.index >= DESDE) & (x.index <= HASTA)].dropna())

X = pd.concat(partes)
X["dia"] = X.index
X["rk"] = X.groupby("dia").liq.rank(ascending=False)
X = X[X.rk <= 400]
print("acciones-dia (top 400 liquidez):", len(X), "| acciones distintas:", X.t.nunique())
print("filas con |r|>60% que se quitan:", int((X.r.abs() > 0.6).sum()),
      "->", X.loc[X.r.abs() > 0.6, "t"].value_counts().to_dict())
X = X[X.r.abs() <= 0.6].copy()

print("\n## Caidas grandes de una accion en un dia, y cuanto avisa el volumen de la vispera\n")
print("| caida | % de acciones-dia | parte con hueco >= la mitad | vispera con vol >= 2x | resto con vol >= 2x |")
print("|---|---|---|---|---|")
for k in (0.10, 0.15, 0.20, 0.30):
    m = X.r <= -k
    print(f"| <= -{k:.0%} | {m.mean()*100:.3f}% | {(X.gap[m] <= -k/2).mean()*100:.0f}% "
          f"| {(X.v1[m] >= 2).mean()*100:.0f}% | {(X.v1[~m] >= 2).mean()*100:.1f}% |")

mu = X.groupby("dia").r.mean()
X["e"] = X.r - X.dia.map(mu)
TRAMOS_MALOS = [("2018-10-01", "2018-12-31"), ("2020-02-15", "2020-04-15"), ("2022-01-01", "2022-12-31")]

reglas = {
    "todas las plazas (cero ventaja)": lambda s: np.ones(len(s), bool),
    "sin vispera de volumen >= 2x (causal)": lambda s: ~(s.v1.values >= 2),
    "ORACULO: sin |hueco| >= 4%": lambda s: np.abs(s.gap.values) < 0.04,
    "ORACULO: sin |hueco| >= 2%": lambda s: np.abs(s.gap.values) < 0.02,
    "ORACULO: sin |r del dia| >= 8%": lambda s: np.abs(s.r.values) < 0.08,
}
rng = np.random.default_rng(SEMILLA)
G = [(d, s) for d, s in X.groupby("dia") if len(s) >= 100]
pnl = {k: [] for k in reglas}
quit = {k: [] for k in reglas}
peor = []
dias = []
for rep in range(REPETICIONES):
    for dia, s in G:
        ss = s.iloc[rng.choice(len(s), PLAZAS, replace=False)]
        for k, f in reglas.items():
            keep = f(ss)
            # las plazas quitadas se quedan en liquidez (no se redistribuye el capital)
            pnl[k].append(EUR * ss.e.values[keep].sum())
            quit[k].append(int((~keep).sum()))
        peor.append(EUR * min(ss.e.min(), 0))
        dias.append(dia)

malo = pd.Series(False, index=pd.DatetimeIndex(dias))
for a, b in TRAMOS_MALOS:
    malo |= (malo.index >= a) & (malo.index <= b)
malo = malo.values

print(f"\n## Libro de {PLAZAS} x {EUR:.0f} EUR cubierto con la media del corte, {len(G)} sesiones x {REPETICIONES} sorteos\n")
print("| regla | plazas quitadas/dia | sd EUR/dia | percentil 1 | % dias < -1.000 | % dias < -2.000 | peor dia "
      "| % < -1.000 en tramos malos | fuera |")
print("|---|---|---|---|---|---|---|---|---|")
for k in reglas:
    q = np.array(pnl[k])
    print(f"| {k} | {np.mean(quit[k]):.2f} | {q.std():.0f} | {np.quantile(q, .01):.0f} | {(q < -1000).mean()*100:.2f} "
          f"| {(q < -2000).mean()*100:.2f} | {q.min():.0f} | {(q[malo] < -1000).mean()*100:.2f} | {(q[~malo] < -1000).mean()*100:.2f} |")

q = np.array(pnl["todas las plazas (cero ventaja)"])
pe = np.array(peor)
b = q < -1000
print(f"\nDias < -1.000 (cero ventaja): la peor plaza pone en mediana el {np.median(pe[b] / q[b])*100:.0f}% de la perdida;"
      f" en el {(pe[b] <= -700).mean()*100:.0f}% de ellos la peor plaza pierde 700 EUR o mas.")
print(f"Media que haria falta para el objetivo con esta sd: +300 EUR/dia -> {300/q.std():.2f} sd diarias "
      f"(Sharpe anual ~{300/q.std()*np.sqrt(252):.1f}).")
