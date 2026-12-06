"""IDEA 015: la orden partida en varios dias vuelve a la misma hora.

A QUIEN LE TOCA LEER ESTO (el implementador). No es una prueba suelta ni un cauce de una variable (V17):
es la TABLA del rumbo de la critica 014, construida UNA vez para los tres usos que vienen, con columnas
nuevas que la tabla de la 014 no tiene.

    tabla_ticker(ticker, diario, cargar_minutos, spy_min, spy_diario) -> una fila por (sesion, hora)

1. Paso 0 del rumbo (sin contador). Las 19 variables, `z`, `vrel`, `sig_h`, `y_*` e `yb_*` se calculan
   EXACTAMENTE como en `inventario_intradia.py` (res_010), con los dos unicos cambios que pide la critica
   014: (i) la beta sale del cierre diario de SPY (`SPY/daily.parquet`), no de la vela de las 15:59, y asi
   vuelven las ~370 sesiones que faltaban; (ii) columna `fuente` por accion-dia ("polygon" si hay vela
   >= 16:00, "av" si no; como `contrastes/022`). Con estas columnas se hace la calibracion y la relectura
   de la 014: las columnas nuevas de abajo no tocan ninguna de las viejas.
2. Pruebas n.º 9 y 10 (ridge y LightGBM). Las columnas `mv_*` y `bvc_*` entran como variables del modelo
   junto a las 19 y las 3 de semejantes. Ver idea 015, §4.
3. Prueba n.º 11 (1 sesion), si llega: `bvc_d1` y `bvc_d5` sirven tal cual a nivel de dia.

LO NUEVO (todo de sesiones ANTERIORES a D; nada de la sesion D despues de H):
  La ventana que se va a cobrar es [H+1, H+61). La tabla de la 014 solo miraba la ventana de ANTES
  [H-60, H). Aqui se mira la ventana que se va a cobrar, pero en los dias previos:
    mv_1      residuo frente a SPY de [H+1, H+61) en D-1, en sigmas de esa ventana
    mv_2_5    suma de D-5..D-2, dividida por sigma*sqrt(n)
    mv_6_20   suma de D-20..D-6, dividida por sigma*sqrt(n)  (Heston-Korajczyk-Sadka: persiste semanas)
    mv_vrel_1 volumen de [H+1, H+61) en D-1 / su mediana en D-20..D-1
    mv_bvc_1  desequilibrio firmado (bulk volume classification) de [H+1, H+61) en D-1, en [-1, 1]
    mv_bvc_5  lo mismo, media de D-5..D-1
    bvc_d1    desequilibrio firmado del dia D-1 entero (09:30-15:59)
    bvc_d5    media de D-5..D-1
  sigma de la ventana objetivo: desviacion de su residuo en las 20 sesiones previas (como `sig_h`).

  BVC (Easley, Lopez de Prado, O'Hara 2012): en cada vela, fraccion compradora = Phi(dP / sigma_dP),
  con sigma_dP la desviacion de los cambios de precio de un minuto de esa accion en la SESION PREVIA
  (no la de hoy: seria mirar al futuro dentro del dia D-1, que aqui no importa, pero se mantiene la
  regla). desequilibrio = sum V*(2*Phi-1) / sum V.

CAUSALIDAD. Las variables nuevas solo leen dias < D. Las viejas, como en la 014: velas con minuto < H,
sigma y volumen normal de las 20 sesiones previas, entrada en la apertura de H+1. La beta es la de 60
sesiones hasta D-1, ahora con el cierre diario de SPY. CORTE: no se abre nada posterior a 2024-05-31
(despues empieza el examen final, que no esta autorizado).
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

DECISIONES = (60, 120, 180, 240, 300)          # 10:30 ... 14:30, fijas (las de la 014)
VENTANA = 60
SALIDAS = {"s15": 15, "s30": 30, "s60": 60}
LOOK = 20
MIN_VELAS = 45
CORTE = pd.Timestamp("2024-05-31")


def _phi(x):
    return 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))


def _dia_a_arrays(m: pd.DataFrame):
    if m is None or m.empty:
        return None
    ix = m.index
    mod = (ix.hour * 60 + ix.minute) - 570
    ok = (mod >= 0) & (mod < 390)
    if ok.sum() < 200:
        return None
    tarde = bool(((ix.hour * 60 + ix.minute) >= 960).any())       # vela >= 16:00 -> Polygon
    mod = np.asarray(mod)[ok]
    out = {"fuente": "polygon" if tarde else "av"}
    for k, n in (("Open", "O"), ("High", "H"), ("Low", "L"), ("Close", "C"), ("Volume", "V")):
        a = np.full(390, np.nan)
        a[mod] = m[k].astype(float).to_numpy()[ok]
        out[n] = a
    return out


def _ret(a_open, a_close, i0, i1):
    o = a_open[i0]
    c = a_close[i1 - 1]
    if not (np.isfinite(o) and np.isfinite(c) and o > 0 and c > 0):
        return np.nan
    return float(np.log(c / o))


def _px(a_open, a_close, i):
    for j in range(i, min(i + 4, 390)):
        v = a_open[j]
        if np.isfinite(v) and v > 0:
            return float(v)
    return np.nan


def _sig_min(a):
    """Desviacion de los log-cambios de un minuto (para la BVC del dia SIGUIENTE)."""
    c = a["C"]
    d = np.diff(np.log(c[np.isfinite(c) & (c > 0)]))
    return float(np.std(d, ddof=1)) if d.size > 30 else np.nan


def _bvc(a, i0, i1, sig_m):
    """Desequilibrio firmado en [i0, i1) con la sigma de un minuto de la sesion anterior."""
    if not (np.isfinite(sig_m) and sig_m > 0):
        return np.nan
    c = a["C"][max(i0 - 1, 0):i1]
    v = a["V"][max(i0 - 1, 0):i1]
    dp = np.diff(np.log(c))
    vv = v[1:]
    ok = np.isfinite(dp) & np.isfinite(vv) & (vv > 0)
    if ok.sum() < 10:
        return np.nan
    frac = _phi(dp[ok] / sig_m)
    return float((vv[ok] * (2 * frac - 1)).sum() / vv[ok].sum())


def _spy_diario():
    from criba.motor import RAIZ_DATOS  # solo lectura de la ruta
    d = pd.read_parquet(Path(RAIZ_DATOS) / "SPY" / "daily.parquet")
    d = d[~d.index.duplicated(keep="last")].sort_index()
    return d[d.index <= CORTE]


def tabla_ticker(ticker: str, diario: pd.DataFrame, cargar_minutos, spy_min: dict | None = None,
                 spy_diario: pd.DataFrame | None = None) -> pd.DataFrame:
    diario = diario[diario.index <= CORTE]
    c_d = diario["Close"].astype(float)
    r_d = np.log(c_d).diff()
    dias = list(diario.index)
    spy_cache = spy_min if spy_min is not None else {}

    def spy_arr(dia):
        if dia not in spy_cache:
            spy_cache[dia] = _dia_a_arrays(cargar_minutos("SPY", dia))
        return spy_cache[dia]

    # (i) beta con el cierre DIARIO de SPY (critica 014), 60 sesiones hasta D-1
    sd = spy_diario if spy_diario is not None else _spy_diario()
    rspy = np.log(sd["Close"].astype(float)).diff().reindex(c_d.index)
    beta = (r_d.rolling(60).cov(rspy) / rspy.rolling(60).var()).shift(1)
    adv = (c_d * diario["Volume"].astype(float)).rolling(20).median().shift(1)
    r_prev = r_d.shift(1)

    hist = []      # ventana PREVIA a H, como la 014: hora -> (residuo, volumen)
    hist_obj = []  # ventana OBJETIVO [H+1, H+61) de cada dia ya cerrado: hora -> (residuo, volumen, bvc)
    hist_d = []    # bvc del dia entero
    sig_m_prev = np.nan
    filas = []

    for dia in dias:
        a = _dia_a_arrays(cargar_minutos(ticker, dia))
        s = spy_arr(dia)
        b = float(beta.get(dia, np.nan))
        if a is None or s is None or not np.isfinite(b):
            hist.append(None); hist_obj.append(None); hist_d.append(np.nan)
            continue
        h_dia, o_dia = {}, {}
        # ---------------- filas de hoy (solo leen hist*, que son dias < D) ----------------
        for H in DECISIONES:
            i0 = H - VENTANA
            nv = int(np.isfinite(a["C"][i0:H]).sum())
            if nv < MIN_VELAS:
                continue
            r_acc = _ret(a["O"], a["C"], i0, H)
            r_spy = _ret(s["O"], s["C"], i0, H)
            if not (np.isfinite(r_acc) and np.isfinite(r_spy)):
                continue
            res = r_acc - b * r_spy
            vol = float(np.nansum(a["V"][i0:H]))
            h_dia[H] = (res, vol)
            prev = [x[H] for x in hist[-LOOK:] if x is not None and H in x]
            if len(prev) < 15:
                continue
            sig = float(np.std([p[0] for p in prev], ddof=1))
            vmed = float(np.median([p[1] for p in prev]))
            if not (sig > 0 and vmed > 0):
                continue
            pe = _px(a["O"], a["C"], H + 1)
            pe_s = _px(s["O"], s["C"], H + 1)
            if not (np.isfinite(pe) and np.isfinite(pe_s)):
                continue
            f = {"ticker": ticker, "sesion": dia, "hora": H, "fuente": a["fuente"], "z": res / sig,
                 "vrel": vol / vmed, "sig_h": sig, "beta": b, "r_spy_win": r_spy}
            for nombre, n in SALIDAS.items():
                px = _px(a["O"], a["C"], H + 1 + n)
                ps = _px(s["O"], s["C"], H + 1 + n)
                if np.isfinite(px) and np.isfinite(ps):
                    rr = float(np.log(px / pe)); rs = float(np.log(ps / pe_s))
                    f["y_" + nombre] = (rr - b * rs) / sig
                    f["yb_" + nombre] = rr / sig
            # entrada en H+2 (el minuto de margen extra que pide la critica 014), salida a 60
            pe2 = _px(a["O"], a["C"], H + 2); pe2_s = _px(s["O"], s["C"], H + 2)
            px2 = _px(a["O"], a["C"], H + 62); ps2 = _px(s["O"], s["C"], H + 62)
            if all(np.isfinite(x) for x in (pe2, pe2_s, px2, ps2)):
                f["y2_s60"] = (float(np.log(px2 / pe2)) - b * float(np.log(ps2 / pe2_s))) / sig
            # --- las 19 de la 014, sin cambiar nada ---
            for nombre, n in (("z30", 30), ("z15", 15), ("z5", 5)):
                rr = _ret(a["O"], a["C"], H - n, H); rs = _ret(s["O"], s["C"], H - n, H)
                f[nombre] = (rr - b * rs) / (sig * np.sqrt(n / VENTANA)) if np.isfinite(rr) and np.isfinite(rs) else np.nan
            f["acel"] = f["z15"] - (f["z"] - f["z15"] * np.sqrt(15 / 60)) / np.sqrt(45 / 60) if np.isfinite(f["z15"]) else np.nan
            ro = _ret(a["O"], a["C"], 0, H); rso = _ret(s["O"], s["C"], 0, H)
            f["z_desde_apertura"] = (ro - b * rso) / (sig * np.sqrt(H / VENTANA)) if np.isfinite(ro) and np.isfinite(rso) else np.nan
            f["r_spy_desde_apertura"] = rso
            tp = (a["H"][:H] + a["L"][:H] + a["C"][:H]) / 3
            vv = a["V"][:H]
            ok = np.isfinite(tp) & np.isfinite(vv) & (vv > 0)
            if ok.sum() > 10:
                vwap = float((tp[ok] * vv[ok]).sum() / vv[ok].sum())
                f["dist_vwap"] = float(np.log(a["C"][H - 1] / vwap)) / sig if np.isfinite(a["C"][H - 1]) else np.nan
            hi = np.nanmax(a["H"][:H]) if np.isfinite(a["H"][:H]).any() else np.nan
            lo = np.nanmin(a["L"][:H]) if np.isfinite(a["L"][:H]).any() else np.nan
            f["pos_rango_dia"] = float((a["C"][H - 1] - lo) / (hi - lo)) if np.isfinite(hi) and hi > lo else np.nan
            v5 = float(np.nansum(a["V"][H - 5:H]))
            f["vrel_5m"] = v5 / (vol / 12.0) if vol > 0 else np.nan
            f["vol_realizada_15_60"] = (np.nanstd(np.diff(np.log(a["C"][H - 15:H]))) /
                                        max(np.nanstd(np.diff(np.log(a["C"][i0:H]))), 1e-9)) if nv > 50 else np.nan
            f["rango_ventana"] = float(np.log(np.nanmax(a["H"][i0:H]) / np.nanmin(a["L"][i0:H]))) / sig
            f["liq"] = float(np.log(max(adv.get(dia, np.nan), 1))) if np.isfinite(adv.get(dia, np.nan)) else np.nan
            f["res_ayer"] = float(r_prev.get(dia, np.nan)) / max(sig, 1e-9) if np.isfinite(r_prev.get(dia, np.nan)) else np.nan
            f["hueco_noche"] = (float(np.log(a["O"][0] / c_d.shift(1).get(dia, np.nan)))
                                if np.isfinite(a["O"][0]) and np.isfinite(c_d.shift(1).get(dia, np.nan)) else np.nan)
            # --- LO NUEVO: la ventana objetivo en los dias previos (solo hist_obj, dias < D) ---
            po = [x.get(H) if x is not None else None for x in hist_obj[-LOOK:]]
            po_ok = [p for p in po if p is not None and np.isfinite(p[0])]
            if len(po_ok) >= 15:
                sig_o = float(np.std([p[0] for p in po_ok], ddof=1))
                vmed_o = float(np.median([p[1] for p in po_ok]))
                if sig_o > 0:
                    def _suma(lo_, hi_):
                        xs = [p[0] for p in po[len(po) - hi_:len(po) - lo_ + 1] if p is not None and np.isfinite(p[0])] \
                            if len(po) >= hi_ else []
                        return float(np.sum(xs) / (sig_o * np.sqrt(len(xs)))) if xs else np.nan
                    f["mv_1"] = _suma(1, 1)
                    f["mv_2_5"] = _suma(2, 5)
                    f["mv_6_20"] = _suma(6, 20)
                    if po[-1] is not None and vmed_o > 0:
                        f["mv_vrel_1"] = po[-1][1] / vmed_o
                        f["mv_bvc_1"] = po[-1][2]
                    b5 = [p[2] for p in po[-5:] if p is not None and np.isfinite(p[2])]
                    f["mv_bvc_5"] = float(np.mean(b5)) if b5 else np.nan
            hd = [x for x in hist_d[-5:] if np.isfinite(x)]
            f["bvc_d1"] = hist_d[-1] if hist_d else np.nan
            f["bvc_d5"] = float(np.mean(hd)) if hd else np.nan
            filas.append(f)
        # ---------------- al CERRAR el dia D se guarda lo que leeran D+1, D+2, ... ----------------
        for H in DECISIONES:
            j0, j1 = H + 1, H + 1 + VENTANA
            r_o = _ret(a["O"], a["C"], j0, j1)
            r_so = _ret(s["O"], s["C"], j0, j1)
            if np.isfinite(r_o) and np.isfinite(r_so):
                o_dia[H] = (r_o - b * r_so, float(np.nansum(a["V"][j0:j1])), _bvc(a, j0, j1, sig_m_prev))
        hist_d.append(_bvc(a, 0, 390, sig_m_prev))
        sig_m_prev = _sig_min(a)
        hist.append(h_dia)
        hist_obj.append(o_dia)
    return pd.DataFrame(filas)


def instantes(ticker, diario, cargar_minutos):
    """Solo cumple la firma. La medida es la tabla (contraste aparte, rumbo de la critica 014).
    Marca las sesiones en las que la ventana de las 12:31-13:31 subio en D-1 y en D-5..D-2 a la vez
    (|mv_1| > 1 y mismo signo que mv_2_5). NO es esta idea: a 5 sesiones mediria otra cosa."""
    try:
        t = tabla_ticker(ticker, diario, cargar_minutos)
    except Exception:
        return []
    if t.empty or "mv_1" not in t:
        return []
    e = t[(t["hora"] == 180) & (t["mv_1"].abs() > 1) & (np.sign(t["mv_1"]) == np.sign(t["mv_2_5"]))]
    return list(pd.to_datetime(e["sesion"]).unique())
