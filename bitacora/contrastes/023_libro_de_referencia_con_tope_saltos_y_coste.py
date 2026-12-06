"""Contraste 023 (CRITICO, descriptivo, no es prueba del registro; no sube el liston).

Responde la pregunta abierta de 00_ESTADO.md §7, que lleva tres vueltas sin dueno:

  ¿El libro de referencia (100 x 1.500 EUR, mitad largo y mitad corto, cada plaza cubierta con
  beta x SPY) sigue cumpliendo la cola (<= 1% de dias < -1.000 EUR, ninguno < -2.000 EUR) cuando
  (a) se MANTIENE cada plaza 5 sesiones en vez de sortearla cada dia (contrastes/020),
  (b) los saltos reales estan dentro (PCG +74,6% el 2019-01-24; el filtro |r| > 60% de 020 lo quitaba),
  (c) hay tope de perdida por corto (cubrir en la apertura si abre por encima; si no, al precio del tope),
  (d) se paga el coste de rotarlo (un quinto del libro cada dia),
  y cuanto cuesta al dia?

REGLA ESCRITA ANTES DEL NUMERO (00_ESTADO §7, critica 010): si el libro con el mejor tope pasa del 1%
de dias < -1.000 EUR o tiene algun dia < -2.000 EUR en alguno de los sorteos, la cola NO es solo de
estructura y V11 se reabre por su condicion (b).
Prediccion del critico, escrita antes: sin ventaja, 0,15-0,35% de dias < -1.000; peor dia entre
-1.700 y -2.300 (el hueco de PCG cae en un corto con probabilidad ~1/8 por sorteo); coste de rotar
10-30 EUR/dia, es decir, del orden de la mitad de la media que podria dar la opcion B.

Datos limpiados A MANO (vistos todos los |r| > 25% del universo top-400, critica 011):
  - TIE y BMC: precios corruptos; fuera enteras.
  - AAPL 2020-08-31: split 4:1 sin ajustar -> precios anteriores / 4.
  - KDP 2018-07-10: dividendo especial de 103,75 $ de la fusion DPS -> precios anteriores x (1 - 103,75/123,66).
  - Todo lo demas (PCG -52% y +75%, GL -53%, EPAM -46%, CVNA +56%...) es real y se queda.
  - GME y AMC NO estan en los datos: el meme de enero de 2021 no entra. Limite conocido.

Coste por lado: media horquilla de Abdi-Ranaldo (2017, con alto/bajo/cierre diarios, 60 sesiones
hasta D-1) + 0,5 pb de comision. Y una cota optimista: 1 pb de media horquilla + 0,5 pb. Prestamo de
los cortos: 0,30%/anio (ESTIMACION de tipo general, no medida). La cobertura con SPY no se cobra.

    /opt/lopez_prado/venv/bin/python -I -u bitacora/contrastes/023_libro_de_referencia_con_tope_saltos_y_coste.py
"""
import glob
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/opt/lab")
from criba.motor import TRAMOS_MALOS  # noqa: E402

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
DESDE, HASTA = pd.Timestamp("2016-06-01"), pd.Timestamp("2024-05-31")
PLAZAS, EUR, HOLD = 100, 1500.0, 5
NUEVAS = PLAZAS // HOLD            # 20 plazas nuevas al dia: 10 largas y 10 cortas
SORTEOS = 5
VENTANA_BETA = 60
FUERA = {"TIE", "BMC"}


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

C, O, H, L, LIQ, BETA, AR = {}, {}, {}, {}, {}, {}, {}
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
    C[t], O[t], H[t], L[t] = c, d.Open, d.High, d.Low
    LIQ[t] = (c * d.Volume).rolling(20).median().shift(1)
    cov = r.rolling(VENTANA_BETA, min_periods=VENTANA_BETA).cov(rspy)
    var = rspy.rolling(VENTANA_BETA, min_periods=VENTANA_BETA).var()
    BETA[t] = (cov / var).shift(1)
    # Abdi-Ranaldo: s^2 = 4 E[(c_t - eta_t)(c_t - eta_{t+1})], logs; ventana que acaba en D-1
    lc, eta = np.log(c), np.log((d.High * d.Low).clip(lower=1e-9)) / 2
    prod = (lc - eta) * (lc - eta.shift(-1))
    AR[t] = np.sqrt((4 * prod.shift(1).rolling(60, min_periods=40).mean()).clip(lower=0)).shift(1)

C, O, H, L = (pd.DataFrame(x) for x in (C, O, H, L))
LIQ, BETA, AR = pd.DataFrame(LIQ), pd.DataFrame(BETA), pd.DataFrame(AR)
T = C.columns
RET = C / C.shift() - 1
print("acciones:", len(T), "| dias:", len(DIAS))

# universo de entrada: top 400 por liquidez (hasta D-1), con precio hoy y manana
rk = LIQ.rank(axis=1, ascending=False)
ELIG = (rk <= 400) & C.notna() & BETA.notna()
D0 = np.where(DIAS >= DESDE)[0][0]
cn, on, hn, ln_ = C.values, O.values, H.values, L.values
rn, bn, arn, rs = RET.values, BETA.values.clip(-1, 4), AR.values, rspy.values
el = ELIG.values
med_ar = np.nanmedian(arn[D0:][el[D0:]])
print(f"media horquilla Abdi-Ranaldo, mediana en el universo: {med_ar/2*1e4:.1f} pb "
      f"(p25 {np.nanquantile(arn[D0:][el[D0:]], .25)/2*1e4:.1f}, p75 {np.nanquantile(arn[D0:][el[D0:]], .75)/2*1e4:.1f})")


def simular(semilla, tope, sin_salto_pcg=False, no_vender_vispera=None):
    """Devuelve P&L diario bruto, coste AR, coste optimista y n de topes saltados."""
    rng = np.random.default_rng(semilla)
    nD = len(DIAS)
    pnl = np.zeros(nD)
    c_ar = np.zeros(nD)
    c_opt = np.zeros(nD)
    saltos = 0
    vivas = []  # [tick, lado, notional, precio_entrada, dia_salida, activa]
    for i in range(D0, nD - 1):
        j = i + 1  # el P&L del dia j de las plazas abiertas al cierre de i o antes
        # --- abrir 20 nuevas al cierre de i
        cand = np.where(el[i])[0]
        if no_vender_vispera is not None:
            vv = no_vender_vispera[i]
        if len(cand) >= 300:
            pick = rng.choice(cand, NUEVAS, replace=False)
            for k, tk in enumerate(pick):
                lado = 1.0 if k < NUEVAS // 2 else -1.0
                if lado < 0 and no_vender_vispera is not None and vv[tk]:
                    alt = [x for x in rng.permutation(cand) if not vv[x] and x not in pick][:1]
                    if not alt:
                        continue
                    tk = alt[0]
                a = arn[i, tk] if np.isfinite(arn[i, tk]) else med_ar
                c_ar[i] += EUR * (a / 2 + 0.5e-4)
                c_opt[i] += EUR * 1.5e-4
                vivas.append([tk, lado, EUR, cn[i, tk], i + HOLD, True])
        # --- P&L del dia j
        nuevas = []
        for v in vivas:
            tk, lado, N, pe, sal, act = v
            c0, c1 = cn[j - 1, tk], cn[j, tk]
            b = bn[j, tk] if np.isfinite(bn[j, tk]) else 1.0
            if not np.isfinite(c1) or not np.isfinite(c0):   # sin precio: se cierra a c0 sin P&L
                continue
            r = c1 / c0 - 1
            if sin_salto_pcg and T[tk] == "PCG" and DIAS[j] == pd.Timestamp("2019-01-24"):
                r = 0.0
            cerrar = sal <= j
            if lado < 0 and tope is not None:
                lvl = pe * (1 + tope)
                oo, hh = on[j, tk], hn[j, tk]
                if np.isfinite(oo) and oo >= lvl:
                    r, cerrar = oo / c0 - 1, True
                    saltos += 1
                elif np.isfinite(hh) and hh >= lvl:
                    r, cerrar = lvl / c0 - 1, True
            pnl[j] += lado * N * (r - b * rs[j])
            v[2] = N * (1 + r)
            if cerrar:
                a = arn[j, tk] if np.isfinite(arn[j, tk]) else med_ar
                c_ar[j] += v[2] * (a / 2 + 0.5e-4)
                c_opt[j] += v[2] * 1.5e-4
            else:
                nuevas.append(v)
        vivas = nuevas
        # prestamo de los cortos
        c_ar[j] += sum(v[2] for v in vivas if v[1] < 0) * 0.003 / 252
        c_opt[j] += sum(v[2] for v in vivas if v[1] < 0) * 0.003 / 252
    s = slice(D0 + HOLD, nD)
    return pnl[s], c_ar[s], c_opt[s], saltos


IDX = DIAS[D0 + HOLD:]
malo = np.zeros(len(IDX), bool)
for a, b in TRAMOS_MALOS:
    malo |= (IDX >= a) & (IDX <= b)


def fila(nombre, q):
    w = pd.Series(q, index=IDX).groupby(IDX.to_period("W")).sum()
    return (f"| {nombre} | {q.mean():+.1f} | {q.std():.0f} | {np.quantile(q, .01):.0f} | {(q < -1000).mean()*100:.2f} "
            f"| {(q < -2000).sum()} | {q.min():.0f} | {(q[malo] < -1000).mean()*100:.2f} | {(w < -4000).mean()*100:.2f} |")


CAB = ("| libro | media EUR/dia | sd | p1 | % dias < -1.000 | dias < -2.000 | peor dia | % < -1.000 tramos malos "
       "| % semanas < -4.000 |\n|---|---|---|---|---|---|---|---|---|")

# volumen de la vispera >= 3x (dia i, con el volumen del propio dia i al cierre)
VOL = {}
for p in sorted(glob.glob(R + "/*/daily.parquet")):
    t = p.split("/")[-2]
    if t in C.columns:
        v = arreglar(t, leer(p)).Volume.reindex(DIAS)
        VOL[t] = v / v.rolling(20).median().shift(1)
VISP = (pd.DataFrame(VOL)[T] >= 3).values

print("\n## 023. Libro de referencia 100 x 1.500 EUR L/S cubierto, mantenido 5 sesiones, saltos reales dentro\n")
print("P&L bruto (sin costes), sorteo a sorteo; despues, costes.\n")
print(CAB)
res = {}
for tope in (None, 0.25, 0.15, 0.10):
    for s in range(SORTEOS):
        q, car, cop, sal = simular(100 + s, tope)
        res[(tope, s)] = (q, car, cop, sal)
        print(fila(f"tope {tope if tope else 'ninguno'} · sorteo {s} · huecos sobre el tope {sal}", q))
for s in range(SORTEOS):
    q, car, cop, sal = simular(100 + s, 0.15, no_vender_vispera=VISP)
    res[("visp", s)] = (q, car, cop, sal)
    print(fila(f"tope 15% + no vender con vispera >= 3x · sorteo {s}", q))

print("\n### Costes (tope 15%, media de los sorteos)\n")
car = np.mean([res[(0.15, s)][1] for s in range(SORTEOS)], axis=0)
cop = np.mean([res[(0.15, s)][2] for s in range(SORTEOS)], axis=0)
print(f"coste Abdi-Ranaldo + 0,5 pb + prestamo: {car.mean():.1f} EUR/dia")
print(f"coste optimista 1 pb + 0,5 pb + prestamo: {cop.mean():.1f} EUR/dia")
for y in range(2016, 2025):
    m = IDX.year == y
    print(f"  {y}: AR {car[m].mean():.1f}  optimista {cop[m].mean():.1f}")

print("\n### Neto de coste Abdi-Ranaldo, tope 15%\n")
print(CAB)
for s in range(SORTEOS):
    q, c1, _, _ = res[(0.15, s)]
    print(fila(f"neto AR · sorteo {s}", q - c1))

print("\n### Por anio, tope 15%, sorteos juntos (bruto)\n")
Q = np.concatenate([res[(0.15, s)][0] for s in range(SORTEOS)])
YY = np.tile(IDX.year, SORTEOS)
for y in range(2016, 2025):
    q = Q[YY == y]
    print(f"  {y}: sd {q.std():.0f}  % < -1.000 {(q < -1000).mean()*100:.2f}  peor {q.min():.0f}")

# ------------------------------------------------ estres: la que mas sube del dia esta en corto
print("\n### Estres: cada dia, la accion del universo con mayor residuo al alza esta en corto (1.500 EUR)\n")
print("(cota superior: supone que SIEMPRE tienes en corto la peor; con el tope, entrada al cierre de la vispera)\n")
q0 = res[(0.15, 0)][0]
qN = res[(None, 0)][0]
for nombre, tope, base in (("sin tope", None, qN), ("tope 15%", 0.15, q0)):
    extra = np.zeros(len(IDX))
    for n, j in enumerate(range(D0 + HOLD, len(DIAS))):
        m = el[j - 1] & np.isfinite(rn[j])
        if not m.any():
            continue
        b = np.where(np.isfinite(bn[j]), bn[j], 1.0)
        e = np.where(m, rn[j] - b * rs[j], -np.inf)
        tk = int(np.argmax(e))
        r = rn[j, tk]
        if tope is not None:
            lvl = cn[j - 1, tk] * (1 + tope)
            if on[j, tk] >= lvl:
                r = on[j, tk] / cn[j - 1, tk] - 1
            elif hn[j, tk] >= lvl:
                r = tope
        extra[n] = -EUR * (r - b[tk] * rs[j])
    q = base + extra
    print(CAB if nombre == "sin tope" else "", end="\n" if nombre == "sin tope" else "")
    print(fila(f"estres {nombre} (sorteo 0 + la peor en corto)", q))
    k = np.argsort(extra)[:5]
    print("   peores del estres:", ", ".join(f"{IDX[i].date()} {extra[i]:.0f}" for i in k))

print("\n### Efecto de PCG +74,6% (2019-01-24): sorteos con PCG en corto ese dia\n")
for tope in (None, 0.15):
    for s in range(SORTEOS):
        q = res[(tope, s)][0]
        q2, _, _, _ = simular(100 + s, tope, sin_salto_pcg=True)
        d = (q - q2)[IDX == pd.Timestamp("2019-01-24")]
        if abs(d[0]) > 1:
            print(f"  tope {tope}, sorteo {s}: PCG en el libro, aporta {d[0]:+.0f} EUR ese dia; dia total {q[IDX == pd.Timestamp('2019-01-24')][0]:.0f}")
