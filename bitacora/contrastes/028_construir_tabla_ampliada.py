"""Construccion de la tabla intradia ampliada limpia (028 — Bloques 1 a 4, Pruebas n.º 11-14).

Implementa las secciones 0 y 1 del encargo `ENCARGO — Lo que hay que agotar ANTES de pedir un euro`:
  - Periodo estricto: 2016-06-01 a 2024-05-31 (corte inmediato al leer; no se abre nada > 2024-05-31).
  - Deja `026_tabla_intradia_v2.parquet` INTACTA en disco.
  - Exclusion fija auditada (`FUERA`):
      * 17 tickers obligatorios de §0:
        - Diarios corruptos (9): TIE, BMC, CBE, CFC, GLK, PTV, RX, COL, MHS
        - Microcaps / reverse-splits rotos (6): EP, MI, SLE, STI, LIFE, GRN
        - Colisiones permanentes daily != intraday (2): BBBY, BNY
      * 4 exclusiones adicionales documentadas en §0:
        - USL (ETF de petroleo, ADV mediana 0,81 M$, 0/30 dias validos >=200 velas en 2022)
        - HAR, TEG (series diarias corruptas con precios 2.170-17.600 $, 0 intradia, ya excluidas en 027)
        - EMC (reutilizacion de ticker: 66 dias en 2016 + hueco de 7 anos + 264 dias en 2023-2024, ADV 1,25 M$)
  - Ajustes de `AAPL` (< 2020-08-31: OHLC/4, V*4) y `KDP` (< 2018-07-10: OHLC*(1-103.75/123.66))
    en diario y en minutos previos a esas fechas.
  - Filtro `len(daily) >= 300` (hasta 2024-05-31).
  - Arreglo obligatorio y 100% causal de `hueco_noche`: `log(diario["Open"] / diario["Close"].shift(1))`
    integramente sobre `daily.parquet` limpio y ajustado (elimina fuga de splits futuros).
  - Filtro causal obligatorio de colision pre-fusion (`daily` vs `intraday`):
      * `err_oc(D) = |log(C_intra / O_intra) - log(C_daily / O_daily)|` (invariante a splits)
      * Excluye la sesion D si `rolling(20, min_periods=5).median().shift(1) > 0.015` o `err_oc.shift(1) > 0.03`.
  - Sin recorte `rk <= 400`: procesa TODOS los tickers limpios con intradia (~576).
  - Guarda columnas auxiliares 100% causales:
      * `rk_liq`: rango diario de liquidez causal (1 = mas liquido) sobre todas las acciones limpias
      * `adv_m`: mediana movil 20d de Close*Volume hasta D-1 en millones de USD
      * `close_prev`: Close_{D-1} ajustado (para el filtro Close_{D-1} >= 5 $)
      * `ar_half_pb`: media horquilla de Abdi-Ranaldo (60 sesiones hasta D-1, exacto como 023) en pb
      * `rs_s60`: log-retorno de SPY en [H+1, H+61)
  - Post-proceso causal mensual de 10 semejantes sobre el universo ampliado completo:
      * `z_sem`, `z_menos_sem`, `vrel_sem` (como en 026, pero sobre el universo ampliado)
      * `res_ayer_menos_sem` (valor relativo diario de D-1 frente a los 10 semejantes)
      * `disp_sem` (desviacion tipica transversal de `z` entre los 10 semejantes en (sesion, hora))

Guarda: `bitacora/contrastes/028_tabla_intradia_ampliada.parquet`
Auditoria JSON: `bitacora/contrastes/028_auditoria_tabla.json`

Uso:
    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/028_construir_tabla_ampliada.py
    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/028_construir_tabla_ampliada.py --smoke 20
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time
from multiprocessing import get_context

import numpy as np
import pandas as pd

sys.path.insert(0, "/opt/lab")
sys.path.insert(0, "/opt/lab/bitacora/muestreos_sin_medir")

from criba.motor import cargar_minutos  # noqa: E402
import misma_ventana_dias_previos as M  # noqa: E402

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
DESDE = pd.Timestamp("2016-06-01")
HASTA = pd.Timestamp("2024-05-31")

FUERA_17 = {
    # Diarios corruptos / basura de precios (9)
    "TIE", "BMC", "CBE", "CFC", "GLK", "PTV", "RX", "COL", "MHS",
    # Microcaps / reverse-splits inflados con intradia roto (6)
    "EP", "MI", "SLE", "STI", "LIFE", "GRN",
    # Colisiones permanentes daily != intraday (2)
    "BBBY", "BNY",
}
FUERA_EXTRA = {
    "USL": "ETF de petroleo (United States 12 Month Oil Fund), ADV mediana 0,81 M$, 0/30 dias >=200 velas en 2022",
    "HAR": "Serie diaria corrupta (precios 2.170-15.800 $, ADV 2.452 M$, 0 intradia, ya excluida en 027)",
    "TEG": "Serie diaria corrupta (precios 2.880-17.600 $, ADV 159 M$, 0 intradia, ya excluida en 027)",
    "EMC": "Reutilizacion de ticker (66 dias en 2016 + hueco 7 anios + 264 dias 2023-2024, ADV 1,25 M$)",
}
FUERA = FUERA_17 | set(FUERA_EXTRA.keys())

SALIDA = "/opt/lab/bitacora/contrastes/028_tabla_intradia_ampliada.parquet"
AUDITORIA_JSON = "/opt/lab/bitacora/contrastes/028_auditoria_tabla.json"

AAPL_SPLIT = pd.Timestamp("2020-08-31")
KDP_DIV = pd.Timestamp("2018-07-10")
KDP_FAC = 1.0 - 103.75 / 123.66

COLS_19 = [
    "z", "vrel", "sig_h", "beta", "r_spy_win",
    "z30", "z15", "z5", "acel",
    "z_desde_apertura", "r_spy_desde_apertura",
    "dist_vwap", "pos_rango_dia", "vrel_5m",
    "vol_realizada_15_60", "rango_ventana",
    "liq", "res_ayer", "hueco_noche",
]
COLS_8 = [
    "mv_1", "mv_2_5", "mv_6_20", "mv_vrel_1",
    "mv_bvc_1", "mv_bvc_5", "bvc_d1", "bvc_d5",
]
COLS_3 = ["z_sem", "z_menos_sem", "vrel_sem"]
COLS_30 = COLS_19 + COLS_8 + COLS_3

# Globals inicializados antes del fork para los workers
_SPY_D = None
_SPY_MIN = None


def leer_diario(p: str) -> pd.DataFrame:
    d = pd.read_parquet(p)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    d.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
    return d[d.index <= HASTA].copy()


def arreglar_diario(t: str, d: pd.DataFrame) -> pd.DataFrame:
    if t == "AAPL":
        m = d.index < AAPL_SPLIT
        if m.any():
            d.loc[m, ["Open", "High", "Low", "Close"]] = d.loc[m, ["Open", "High", "Low", "Close"]] / 4.0
            d.loc[m, "Volume"] = d.loc[m, "Volume"] * 4.0
    elif t == "KDP":
        m = d.index < KDP_DIV
        if m.any():
            d.loc[m, ["Open", "High", "Low", "Close"]] = d.loc[m, ["Open", "High", "Low", "Close"]] * KDP_FAC
    return d


def minutos_seguros(ticker: str, dia) -> pd.DataFrame | None:
    ts = pd.Timestamp(dia)
    if ts > HASTA:
        return None
    m = cargar_minutos(ticker, ts)
    if m is None or m.empty:
        return m
    if ticker == "AAPL" and ts < AAPL_SPLIT:
        m = m.copy()
        for c in ("Open", "High", "Low", "Close"):
            m[c] = m[c].astype(float) / 4.0
        m["Volume"] = m["Volume"].astype(float) * 4.0
    elif ticker == "KDP" and ts < KDP_DIV:
        m = m.copy()
        for c in ("Open", "High", "Low", "Close"):
            m[c] = m[c].astype(float) * KDP_FAC
    return m


def _procesar_ticker(t: str):
    """Construye tabla_ticker con hueco_noche limpio y filtro causal de colision err_oc."""
    try:
        diario = arreglar_diario(t, leer_diario(f"{R}/{t}/daily.parquet"))
        # Registrar O_intra y C_intra al vuelo mientras tabla_ticker lee cada dia (0 lecturas extra)
        oc_intra: dict[pd.Timestamp, tuple[float, float]] = {}

        def _minutos_con_oc(tk: str, dia):
            m = minutos_seguros(tk, dia)
            if tk == t and m is not None and not m.empty:
                ix = m.index
                mod = (ix.hour * 60 + ix.minute) - 570
                ok = (mod >= 0) & (mod < 390)
                if int(ok.sum()) >= 200:
                    o_arr = m["Open"].astype(float).to_numpy()[ok]
                    c_arr = m["Close"].astype(float).to_numpy()[ok]
                    o_ok = o_arr[np.isfinite(o_arr) & (o_arr > 0)]
                    c_ok = c_arr[np.isfinite(c_arr) & (c_arr > 0)]
                    if len(o_ok) > 0 and len(c_ok) > 0:
                        oc_intra[pd.Timestamp(dia)] = (float(o_ok[0]), float(c_ok[-1]))
            return m

        tab = M.tabla_ticker(t, diario, _minutos_con_oc, spy_min=_SPY_MIN, spy_diario=_SPY_D)
    except Exception as exc:  # noqa: BLE001
        return t, None, repr(exc), {}

    if tab is None or tab.empty:
        return t, pd.DataFrame(), "", {"ses_brutas": 0, "ses_cortadas": 0, "filas_cortadas": 0}

    tab["sesion"] = pd.to_datetime(tab["sesion"])
    tab["fuente"] = (tab["fuente"] == "polygon").astype(np.int8)

    # 1. Arreglo obligatorio y 100% causal de hueco_noche sobre daily.parquet limpio y ajustado
    o_d = diario["Open"].astype(float)
    c_d = diario["Close"].astype(float)
    c_prev = c_d.shift(1)
    with np.errstate(divide="ignore", invalid="ignore"):
        hueco_limpio = np.where((o_d > 0) & (c_prev > 0), np.log(o_d / c_prev), np.nan)
    hueco_ser = pd.Series(hueco_limpio, index=diario.index)
    tab["hueco_noche"] = tab["sesion"].map(hueco_ser).astype(np.float64)

    # 2. Close_{D-1} causal y Abdi-Ranaldo media horquilla causal (60 sesiones hasta D-1, exacto 023)
    tab["close_prev"] = tab["sesion"].map(c_prev).astype(np.float64)
    lc = np.log(c_d.clip(lower=1e-9))
    eta = np.log((diario["High"].astype(float) * diario["Low"].astype(float)).clip(lower=1e-9)) / 2.0
    prod = (lc - eta) * (lc - eta.shift(-1))
    ar_s = np.sqrt((4.0 * prod.shift(1).rolling(60, min_periods=40).mean()).clip(lower=0.0)).shift(1)
    ar_half_pb = (ar_s / 2.0) * 1e4
    tab["ar_half_pb"] = tab["sesion"].map(ar_half_pb).astype(np.float64)

    # 3. Filtro causal obligatorio de colision pre-fusion (daily vs intraday)
    err_dates = []
    err_vals = []
    for dia in sorted(oc_intra.keys()):
        if dia not in diario.index:
            continue
        od = float(o_d.loc[dia])
        cd = float(c_d.loc[dia])
        oi, ci = oc_intra[dia]
        if od > 0 and cd > 0 and oi > 0 and ci > 0:
            err_dates.append(dia)
            err_vals.append(abs(float(np.log(ci / oi)) - float(np.log(cd / od))))
    err_s = pd.Series(err_vals, index=pd.DatetimeIndex(err_dates)).sort_index()
    med20_prev = err_s.rolling(20, min_periods=5).median().shift(1)
    prev1 = err_s.shift(1)
    bad_mask = (med20_prev > 0.015) | (prev1 > 0.03)
    bad_dates = set(err_s.index[bad_mask])

    ses_brutas = int(tab["sesion"].nunique())
    m_cut = tab["sesion"].isin(bad_dates)
    filas_cortadas = int(m_cut.sum())
    ses_cortadas = int(tab.loc[m_cut, "sesion"].nunique()) if filas_cortadas > 0 else 0
    if filas_cortadas > 0:
        tab = tab[~m_cut].copy()

    # Asegurar todas las columnas esperadas
    for c in COLS_19 + COLS_8 + ["y_s15", "yb_s15", "y_s30", "yb_s30", "y_s60", "yb_s60", "y2_s60"]:
        if c not in tab.columns:
            tab[c] = np.nan

    col_info = {
        "ses_brutas": ses_brutas,
        "dias_colision_brutos": int(len(bad_dates)),
        "ses_cortadas": ses_cortadas,
        "filas_cortadas": filas_cortadas,
        "ses_cortadas_22_24": int(
            pd.Series(list(bad_dates)).ge(pd.Timestamp("2022-01-01")).sum()
        ) if bad_dates else 0,
    }
    return t, tab, "", col_info


def construir_semejantes_ampliado(
    X: pd.DataFrame, res_diario: pd.DataFrame, activo_por_dia: dict
) -> tuple[pd.DataFrame, dict]:
    """Anade z_sem, z_menos_sem, vrel_sem, res_ayer_menos_sem y disp_sem de forma estrictamente
    causal por mes natural sobre el universo ampliado completo."""
    all_tickers = sorted(X["ticker"].unique())
    t2i = {t: i for i, t in enumerate(all_tickers)}
    n_t = len(all_tickers)

    res_mat = res_diario.reindex(columns=all_tickers).sort_index()
    res_dates = res_mat.index

    X = X.copy()
    X["_mes"] = X["sesion"].dt.to_period("M")
    meses = sorted(X["_mes"].unique())

    z_sem_out = np.full(len(X), np.nan, dtype=np.float64)
    vrel_sem_out = np.full(len(X), np.nan, dtype=np.float64)
    ra_sem_out = np.full(len(X), np.nan, dtype=np.float64)
    disp_sem_out = np.full(len(X), np.nan, dtype=np.float64)
    n_peers_out = np.zeros(len(X), dtype=np.int16)

    mes_grupos = X.groupby("_mes", sort=False).indices
    n_meses_con_pares = 0

    for mes in meses:
        inicio_mes = mes.start_time  # estrictamente < inicio_mes
        prev_dates = res_dates[res_dates < inicio_mes]
        if len(prev_dates) < 150:
            continue
        win_dates = prev_dates[-250:]
        win = res_mat.loc[win_dates]

        ultima_prev = prev_dates[-1]
        cand_set = activo_por_dia.get(ultima_prev, set())
        valid_cnt = win.notna().sum(axis=0)
        cand_cols = [t for t in all_tickers if t in cand_set and valid_cnt[t] >= 150]
        row_cols = [t for t in all_tickers if valid_cnt[t] >= 150]
        if len(cand_cols) < 2 or not row_cols:
            continue

        sub_cols = sorted(set(row_cols) | set(cand_cols))
        corr_df = win[sub_cols].corr(min_periods=150)

        W = np.zeros((n_t, n_t), dtype=np.float64)
        cand_in_corr = [c for c in cand_cols if c in corr_df.columns]
        cand_idx_global = np.array([t2i[c] for c in cand_in_corr], dtype=np.int64)
        corr_sub = corr_df.loc[row_cols, cand_in_corr].to_numpy(dtype=np.float64)

        for r_pos, tk in enumerate(row_cols):
            gi = t2i[tk]
            row_c = corr_sub[r_pos].copy()
            row_c[cand_idx_global == gi] = np.nan
            ok = np.isfinite(row_c)
            if not ok.any():
                continue
            ok_pos = np.flatnonzero(ok)
            vals = row_c[ok_pos]
            if len(vals) > 10:
                ord_desc = np.argsort(-vals, kind="mergesort")[:10]
                chosen = cand_idx_global[ok_pos[ord_desc]]
            else:
                chosen = cand_idx_global[ok_pos]
            W[gi, chosen] = 1.0

        n_meses_con_pares += 1
        idx_m = mes_grupos[mes]
        sub_m = X.iloc[idx_m]

        gsh_m = sub_m["gsh"].to_numpy()
        ti_m = sub_m["ticker"].map(t2i).to_numpy(dtype=np.int64)
        z_m = sub_m["z"].to_numpy(dtype=np.float64)
        v_m = sub_m["vrel"].to_numpy(dtype=np.float64)
        ra_m = sub_m["res_ayer"].to_numpy(dtype=np.float64)

        ugsh, inv_g = np.unique(gsh_m, return_inverse=True)
        n_g = len(ugsh)

        Z_mat = np.zeros((n_g, n_t), dtype=np.float64)
        Z2_mat = np.zeros((n_g, n_t), dtype=np.float64)
        Z_ok = np.zeros((n_g, n_t), dtype=np.float64)
        V_mat = np.zeros((n_g, n_t), dtype=np.float64)
        V_ok = np.zeros((n_g, n_t), dtype=np.float64)
        RA_mat = np.zeros((n_g, n_t), dtype=np.float64)
        RA_ok = np.zeros((n_g, n_t), dtype=np.float64)

        fz = np.isfinite(z_m)
        Z_mat[inv_g[fz], ti_m[fz]] = z_m[fz]
        Z2_mat[inv_g[fz], ti_m[fz]] = z_m[fz] * z_m[fz]
        Z_ok[inv_g[fz], ti_m[fz]] = 1.0

        fv = np.isfinite(v_m)
        V_mat[inv_g[fv], ti_m[fv]] = v_m[fv]
        V_ok[inv_g[fv], ti_m[fv]] = 1.0

        fra = np.isfinite(ra_m)
        RA_mat[inv_g[fra], ti_m[fra]] = ra_m[fra]
        RA_ok[inv_g[fra], ti_m[fra]] = 1.0

        sum_z = Z_mat @ W.T
        sum_z2 = Z2_mat @ W.T
        cnt_z = Z_ok @ W.T
        sum_v = V_mat @ W.T
        cnt_v = V_ok @ W.T
        sum_ra = RA_mat @ W.T
        cnt_ra = RA_ok @ W.T

        cz = cnt_z[inv_g, ti_m]
        sz = sum_z[inv_g, ti_m]
        sz2 = sum_z2[inv_g, ti_m]
        cv = cnt_v[inv_g, ti_m]
        sv = sum_v[inv_g, ti_m]
        cra = cnt_ra[inv_g, ti_m]
        sra = sum_ra[inv_g, ti_m]

        with np.errstate(divide="ignore", invalid="ignore"):
            mz = np.where(cz > 0, sz / cz, np.nan)
            z_sem_out[idx_m] = mz
            vrel_sem_out[idx_m] = np.where(cv > 0, sv / cv, np.nan)
            ra_sem_out[idx_m] = np.where(cra > 0, sra / cra, np.nan)
            # Desviacion tipica muestral (ddof=1) de z entre los semejantes presentes (>= 2)
            var_z = np.where(cz >= 2, (sz2 - (sz * sz) / cz) / (cz - 1.0), np.nan)
            disp_sem_out[idx_m] = np.sqrt(np.clip(var_z, 0.0, None))
        n_peers_out[idx_m] = cz.astype(np.int16)

    X["z_sem"] = z_sem_out
    X["z_menos_sem"] = X["z"] - X["z_sem"]
    X["vrel_sem"] = vrel_sem_out
    X["res_ayer_menos_sem"] = X["res_ayer"] - ra_sem_out
    X["disp_sem"] = disp_sem_out
    X = X.drop(columns=["_mes"])

    m18 = X["sesion"] >= pd.Timestamp("2018-01-01")
    m22 = X["sesion"] >= pd.Timestamp("2022-01-01")
    m23 = X["sesion"] >= pd.Timestamp("2023-01-01")
    info = {
        "n_meses_con_pares": int(n_meses_con_pares),
        "n_meses_tot": int(len(meses)),
        "cob_z_sem_tot_pct": float(X["z_sem"].notna().mean() * 100.0),
        "cob_z_sem_18_24_pct": float(X.loc[m18, "z_sem"].notna().mean() * 100.0),
        "cob_res_ayer_menos_sem_18_24_pct": float(X.loc[m18, "res_ayer_menos_sem"].notna().mean() * 100.0),
        "cob_disp_sem_18_24_pct": float(X.loc[m18, "disp_sem"].notna().mean() * 100.0),
        "med_peers_18_24": float(np.median(n_peers_out[m18])),
        "med_peers_22_24": float(np.median(n_peers_out[m22])),
        "med_peers_23_24": float(np.median(n_peers_out[m23])),
    }
    print(f"semejantes ampliados en {n_meses_con_pares}/{len(meses)} meses; "
          f"cob z_sem 2018-2024: {info['cob_z_sem_18_24_pct']:.2f}%, "
          f"mediana vecinos 18-24: {info['med_peers_18_24']:.0f} "
          f"(22-24: {info['med_peers_22_24']:.0f}, 23-24: {info['med_peers_23_24']:.0f})")
    return X, info


def auditar_disco_supervivencia() -> dict:
    """Auditoria completa del disco raw_stocks/ <= 2024-05-31 para documentar sesgo de supervivencia."""
    dirs = sorted([d for d in os.listdir(R) if os.path.isdir(os.path.join(R, d))])
    n_dirs_total = len(dirs)
    n_sin_daily = 0
    n_daily_lt300 = 0
    n_daily_0intra = 0
    n_con_intra = 0
    acaban_antes_may24 = []
    sin_2022_limpios = 0
    activos_por_anio = {2022: 0, 2023: 0, 2024: 0}

    for d in dirs:
        if d == "SPY":
            continue
        dp = f"{R}/{d}/daily.parquet"
        ip = f"{R}/{d}/intraday"
        if not os.path.exists(dp):
            n_sin_daily += 1
            continue
        df = leer_diario(dp)
        ifiles = sorted(os.listdir(ip)) if os.path.isdir(ip) else []
        dates = [f[:-8] for f in ifiles if f.endswith(".parquet") and "2016-06-01" <= f[:-8] <= "2024-05-31"]
        if len(dates) == 0:
            n_daily_0intra += 1
        else:
            n_con_intra += 1
            if dates[-1] < "2024-05-01":
                acaban_antes_may24.append({
                    "ticker": d, "desde": dates[0], "hasta": dates[-1],
                    "n_ficheros": len(dates), "excluido_fuera": d in FUERA,
                })
        if len(df) < 300:
            n_daily_lt300 += 1
        elif d not in FUERA and len(dates) > 0:
            y22 = sum(1 for x in dates if x.startswith("2022-"))
            y23 = sum(1 for x in dates if x.startswith("2023-"))
            y24 = sum(1 for x in dates if x.startswith("2024-"))
            if y22 == 0:
                sin_2022_limpios += 1
            if y22 > 0:
                activos_por_anio[2022] += 1
            if y23 > 0:
                activos_por_anio[2023] += 1
            if y24 > 0:
                activos_por_anio[2024] += 1

    return {
        "carpetas_totales": n_dirs_total,
        "carpetas_sin_daily": n_sin_daily,
        "con_daily_y_0_intradia_en_rango": n_daily_0intra,
        "con_daily_lt_300": n_daily_lt300,
        "con_intradia_en_rango_excl_spy": n_con_intra,
        "acaban_antes_mayo_2024": acaban_antes_may24,
        "limpios_sin_2022_intradia": sin_2022_limpios,
        "limpios_activos_por_anio": activos_por_anio,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", type=int, default=0, help="Si > 0, corre solo N acciones para prueba de humo")
    ap.add_argument("--workers", type=int, default=7)
    ap.add_argument("--salida", type=str, default=SALIDA)
    args = ap.parse_args()

    t0 = time.time()
    print(f"Inicio construccion tabla intradia ampliada 028 | periodo {DESDE.date()} a {HASTA.date()} | smoke={args.smoke}")

    aud_disco = auditar_disco_supervivencia()
    print(f"[{time.time()-t0:.1f}s] Auditoria disco: {aud_disco['carpetas_totales']} carpetas, "
          f"{aud_disco['carpetas_sin_daily']} sin daily, "
          f"{aud_disco['con_intradia_en_rango_excl_spy']} con intradia (excl SPY), "
          f"{len(aud_disco['acaban_antes_mayo_2024'])} acaban < 2024-05, "
          f"{aud_disco['limpios_sin_2022_intradia']} limpios sin 2022")

    # 1. Cargar SPY diario y en minutos (cortado en 2024-05-31)
    spy_d = leer_diario(f"{R}/SPY/daily.parquet")
    spy_min = {}
    for dia in spy_d.index:
        spy_min[dia] = M._dia_a_arrays(minutos_seguros("SPY", dia))
    rspy_d = np.log(spy_d["Close"].astype(float)).diff()
    print(f"[{time.time()-t0:.1f}s] SPY diario: {len(spy_d)} sesiones; SPY minutos validos: "
          f"{sum(v is not None for v in spy_min.values())}")

    # 2. Ranking de liquidez causal sobre TODAS las acciones limpias (sin recorte rk <= 400)
    #    y seleccion de acciones limpias con >= 1 fichero intradia en 2016-06..2024-05
    partes_liq = []
    res_diario_dict = {}
    tickers_con_intra = []

    for p in sorted(glob.glob(f"{R}/*/daily.parquet")):
        t = p.split("/")[-2]
        if t == "SPY" or t in FUERA:
            continue
        d = leer_diario(p)
        if len(d) < 300:
            continue
        d = arreglar_diario(t, d)
        c = d["Close"].astype(float)
        v = d["Volume"].astype(float)
        adv = (c * v).rolling(20).median().shift(1)
        x = pd.DataFrame({"t": t, "adv": adv})
        x = x[(x.index >= DESDE) & x["adv"].notna()]
        partes_liq.append(x)

        r_d = np.log(c).diff()
        rs_al = rspy_d.reindex(c.index)
        beta_d = (r_d.rolling(60).cov(rs_al) / rs_al.rolling(60).var()).shift(1)
        res_diario_dict[t] = r_d - beta_d * rs_al

        ip = f"{R}/{t}/intraday"
        if os.path.isdir(ip):
            has_i = any(
                f.endswith(".parquet") and "2016-06-01" <= f[:-8] <= "2024-05-31"
                for f in os.listdir(ip)
            )
            if has_i:
                tickers_con_intra.append(t)

    U = pd.concat(partes_liq)
    U["dia"] = U.index
    U["rk_liq"] = U.groupby("dia")["adv"].rank(ascending=False, method="first").astype(np.int32)
    U["adv_m"] = U["adv"] / 1e6
    U_meta = U[["t", "dia", "rk_liq", "adv_m"]].reset_index(drop=True)
    activo_por_dia = U.groupby("dia")["t"].apply(set).to_dict()

    tickers = sorted(tickers_con_intra)
    print(f"[{time.time()-t0:.1f}s] Universo diario limpio: {U['t'].nunique()} acciones; "
          f"acciones limpias con intradia a procesar: {len(tickers)}")

    if args.smoke > 0:
        # Incluir algunos tickers con colision conocida (GEN, AXON) + top liquidos + #401+ para validar todo
        must = [tk for tk in ("AAPL", "NVDA", "MSFT", "GEN", "AXON") if tk in tickers]
        rest = [tk for tk in tickers if tk not in must][: max(0, args.smoke - len(must))]
        tickers = sorted(must + rest)
        U_meta = U_meta[U_meta["t"].isin(tickers)].copy()
        activo_por_dia = U_meta.groupby("dia")["t"].apply(set).to_dict()
        print(f"MODO SMOKE: limitado a {len(tickers)} acciones: {tickers[:10]}")

    res_diario = pd.DataFrame({t: res_diario_dict[t] for t in tickers})

    # 3. Construir tablas por ticker en paralelo (importando misma_ventana_dias_previos.tabla_ticker)
    global _SPY_D, _SPY_MIN
    _SPY_D = spy_d
    _SPY_MIN = spy_min

    try:
        import pyarrow as pa
        pa.set_cpu_count(1)
        pa.set_io_thread_count(1)
    except Exception:
        pass

    tablas, errores = [], []
    colision_por_ticker = {}
    with get_context("fork").Pool(args.workers) as pool:
        for i, (t, tab, err, cinfo) in enumerate(pool.imap_unordered(_procesar_ticker, tickers, chunksize=1)):
            if err:
                errores.append((t, err))
            else:
                if cinfo.get("ses_cortadas", 0) > 0:
                    colision_por_ticker[t] = cinfo
                if tab is not None and len(tab):
                    tablas.append(tab)
            if (i + 1) % 25 == 0 or (i + 1) == len(tickers):
                print(f"[{time.time()-t0:.1f}s] tablas: {i+1}/{len(tickers)} acciones | errores: {len(errores)}",
                      flush=True)

    if errores:
        print("ERRORES EN TICKERS:", errores[:10])
    X = pd.concat(tablas, ignore_index=True)
    print(f"[{time.time()-t0:.1f}s] filas brutas tras filtro de colision: {len(X):,}")

    # Resumen de colisiones cortadas
    tot_tk_cortados = len(colision_por_ticker)
    tot_ses_cortadas = sum(v["ses_cortadas"] for v in colision_por_ticker.values())
    tot_filas_cortadas = sum(v["filas_cortadas"] for v in colision_por_ticker.values())
    top_col = sorted(colision_por_ticker.items(), key=lambda kv: -kv[1]["ses_cortadas"])[:15]
    print(f"Filtro causal de colision (err_oc): corto {tot_ses_cortadas:,} accion-sesiones "
          f"({tot_filas_cortadas:,} filas) en {tot_tk_cortados} tickers.")
    print("Top tickers cortados por colision:", [(k, v["ses_cortadas"]) for k, v in top_col])

    # 4. Unir metadatos causales (rk_liq, adv_m), filtrar periodo estricto y filas con y_s60 valido
    X = X.merge(
        U_meta.rename(columns={"t": "ticker", "dia": "sesion"}),
        on=["ticker", "sesion"],
        how="inner",
    )
    X = X[(X["sesion"] >= DESDE) & (X["sesion"] <= HASTA)]
    n_sin_y = int(X["y_s60"].isna().sum())
    X = X[X["y_s60"].notna()].copy()

    X = X.sort_values(["sesion", "hora", "ticker"], kind="mergesort").reset_index(drop=True)
    X["gid"] = X["sesion"].values.astype("datetime64[D]").astype(np.int64)
    X["gsh"] = X["gid"] * 1000 + X["hora"].astype(np.int64)

    # 5. Anadir rs_s60 (log-retorno de SPY en [H+1, H+61))
    rs_map = {}
    for dia, sa in spy_min.items():
        if sa is None:
            continue
        for H in M.DECISIONES:
            pe_s = M._px(sa["O"], sa["C"], H + 1)
            px_s = M._px(sa["O"], sa["C"], H + 1 + 60)
            if np.isfinite(pe_s) and np.isfinite(px_s):
                rs_map[(pd.Timestamp(dia), H)] = float(np.log(px_s / pe_s))
    X["rs_s60"] = [rs_map.get((d, h), np.nan) for d, h in zip(X["sesion"], X["hora"])]

    # 6. Anadir las 5 variables cruzadas de semejantes (3 de 026 + res_ayer_menos_sem + disp_sem)
    X, info_sem = construir_semejantes_ampliado(X, res_diario, activo_por_dia)

    # 7. Verificaciones de higiene antes de guardar
    assert X["sesion"].max() <= HASTA, "Fuga de fecha > 2024-05-31!"
    assert not X["ticker"].isin(FUERA).any(), "Ticker excluido presente!"
    assert set(COLS_30).issubset(set(X.columns)), "Faltan columnas predictoras!"
    assert {"res_ayer_menos_sem", "disp_sem", "rk_liq", "adv_m", "close_prev", "ar_half_pb"}.issubset(set(X.columns))

    # Verificar que hueco_noche ya no tiene anomalias de split (e.g., > 1.5 en abs)
    max_abs_hueco = float(X["hueco_noche"].abs().max())
    n_hueco_gt_05 = int((X["hueco_noche"].abs() > 0.5).sum())

    m22 = X["sesion"] >= pd.Timestamp("2022-01-01")
    print()
    print("=== Resumen de tabla ampliada 028 ===")
    print(f"filas elegibles: {len(X):,} (quitadas sin y_s60: {n_sin_y:,})")
    print(f"acciones distintas: {X['ticker'].nunique()} | sesiones: {X['sesion'].nunique()} "
          f"| 2022-2024 sesiones: {X.loc[m22, 'sesion'].nunique()}")
    print("acciones distintas por anio:", X.groupby(X["sesion"].dt.year)["ticker"].nunique().to_dict())
    print("filas por tramo rk_liq en 2022-2024: top-400 =", int((m22 & (X["rk_liq"] <= 400)).sum()),
          "| #401+ =", int((m22 & (X["rk_liq"] > 400)).sum()))
    print(f"hueco_noche limpio: max|hueco|={max_abs_hueco:.3f}, filas |hueco|>0.5={n_hueco_gt_05}")
    print(f"filas con close_prev < 5 $: total={int((X['close_prev'] < 5.0).sum()):,}, "
          f"2022-2024={int((m22 & (X['close_prev'] < 5.0)).sum()):,}")
    print("fuente (0=AV, 1=Poly) en 2022-2024:", X.loc[m22, "fuente"].value_counts().to_dict())

    out_path = args.salida if args.smoke == 0 else "/tmp/028_smoke.parquet"
    X.to_parquet(out_path, index=False)
    sz_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"[{time.time()-t0:.1f}s] Guardada en {out_path} ({sz_mb:.1f} MB)")

    if args.smoke == 0:
        aud = {
            "disco_supervivencia": aud_disco,
            "fuera_17": sorted(FUERA_17),
            "fuera_extra": FUERA_EXTRA,
            "colision_filtro": {
                "tickers_cortados": tot_tk_cortados,
                "accion_sesiones_cortadas": tot_ses_cortadas,
                "filas_cortadas": tot_filas_cortadas,
                "top_20_tickers": [
                    {"ticker": k, **v} for k, v in sorted(
                        colision_por_ticker.items(), key=lambda kv: -kv[1]["ses_cortadas"]
                    )[:20]
                ],
            },
            "semejantes": info_sem,
            "tabla": {
                "filas": int(len(X)),
                "quitadas_sin_y_s60": n_sin_y,
                "acciones_distintas": int(X["ticker"].nunique()),
                "sesiones": int(X["sesion"].nunique()),
                "sesiones_22_24": int(X.loc[m22, "sesion"].nunique()),
                "acciones_por_anio": {int(k): int(v) for k, v in X.groupby(X["sesion"].dt.year)["ticker"].nunique().items()},
                "sesiones_por_anio": {int(k): int(v) for k, v in X.groupby(X["sesion"].dt.year)["sesion"].nunique().items()},
                "filas_22_24_top400": int((m22 & (X["rk_liq"] <= 400)).sum()),
                "filas_22_24_401plus": int((m22 & (X["rk_liq"] > 400)).sum()),
                "filas_22_24_lt5usd": int((m22 & (X["close_prev"] < 5.0)).sum()),
                "max_abs_hueco_noche": max_abs_hueco,
                "filas_abs_hueco_gt_05": n_hueco_gt_05,
                "tamano_mb": round(sz_mb, 2),
                "tiempo_s": round(time.time() - t0, 1),
            },
        }
        with open(AUDITORIA_JSON, "w", encoding="utf-8") as f:
            json.dump(aud, f, indent=2, ensure_ascii=False)
        print(f"Auditoria guardada en {AUDITORIA_JSON}")


if __name__ == "__main__":
    main()
