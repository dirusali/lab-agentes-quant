"""Contraste 023b = 023 hasta simular() + 40 sorteos nuevos sin tope (semillas 1000-1039). Contraste 023 (CRITICO, descriptivo, no es prueba del registro; no sube el liston).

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
M = []
for s in range(40):
    q, _, _, _ = simular(1000 + s, None)
    M.append(q)
M = np.array(M)
print("40 sorteos nuevos (semillas 1000-1039), sin tope, bruto")
print("sorteos con algun dia < -2.000:", int((M.min(1) < -2000).sum()), "de 40")
print("sorteos con > 1% de dias < -1.000:", int(((M < -1000).mean(1) > 0.01).sum()), "de 40")
print("%% dias < -1.000, media de sorteos: %.2f (min %.2f, max %.2f)" % ((M < -1000).mean()*100, (M < -1000).mean(1).min()*100, (M < -1000).mean(1).max()*100))
print("peor dia por sorteo: mediana %.0f, p10 %.0f, minimo %.0f" % (np.median(M.min(1)), np.quantile(M.min(1), .1), M.min()))
c = pd.Series((M < -2000).sum(0), index=IDX); print("dias que dan < -2.000 en algun sorteo:", c[c > 0].to_dict())
c = pd.Series((M < -1000).mean(0), index=IDX).sort_values(ascending=False).head(8); print("dias con mas sorteos < -1.000:", {str(k.date()): round(v, 2) for k, v in c.items()})
w = np.array([pd.Series(m, index=IDX).groupby(IDX.to_period("W")).sum().min() for m in M]); print("peor semana por sorteo: mediana %.0f, minimo %.0f, sorteos con semana < -4.000: %d" % (np.median(w), w.min(), (w < -4000).sum()))
