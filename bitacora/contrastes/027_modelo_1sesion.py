"""027 — Paso 0 + Prueba n.º 11: Modelo transversal a 1 sesion (MOC D -> MOC D+1)
+ lectura descriptiva a 5 y 20 sesiones.

Implementa al pie de la letra `bitacora/ENCARGO_IMPLEMENTADOR.md` (Prueba n.º 11,
liston |t| = 2,17; motor.listón(11) = 2,19):
  - NO usa `criba/correr.py`, NO modifica `criba/motor.py`, NO abre ningun fichero
    crudo de minutos (usa `bitacora/contrastes/026_tabla_intradia_v2.parquet` en `hora == 300`).
  - Corte estricto de todos los `daily.parquet` en `<= 2024-05-31` nada mas leerlos.
  - Limpieza diaria auditada: excluye `FUERA = {"TIE", "BMC", "HAR", "TEG", "CBE", "CFC", "SLE"}`;
    ajusta `AAPL` (< 2020-08-31: OHLC/4, Volume*4) y `KDP` (< 2018-07-10: OHLC * (1 - 103.75/123.66)).
  - Reindexacion obligatoria al calendario de `SPY/daily.parquet` (<= 2024-05-31) ANTES de cualquier
    shift, rolling o retorno futuro.
  - Sesiones validas: 2016-09-21..2024-05-31 con >= 200 acciones en `hora == 300` (elimina las 15
    medias sesiones de NYSE).
  - Universo elegible: top-400 por mediana movil 20d de Close*Volume (.shift(1)), Close_{D-1} >= 5,
    beta causal valida acotada a [-1, 4], sig_d causal valida > 0, Close_D y Close_{D+1} validos.
    LEFT JOIN con `hora == 300` (sin `dropna` sobre X).
  - 65 variables causales a las 15:35 NY:
      * Bloque A: 25 diarias (18 de `variables_baratas` + 7 de residuo/rango/hueco limpio)
      * Bloque B: 27 intradia hasta 15:31 NY (6 frescas + 21 de `hora == 300`)
      * Bloque C: 8 de valor relativo frente a 10 semejantes causales mensuales
      * Bloque D: 5 de regimen de mercado (sin ranquear)
  - Paso 0 (0 plazas): puerta de calibracion (aborta si |t| >= 2,00) + descriptivo de valor relativo puro.
  - Prueba n.º 11 (1 plaza): LightGBM fijo walk-forward anual expansivo 2018..2024 con embargo de 5 sesiones.
  - Cortes completos: 1 sesion, Noche vs Sesion D+1, curva diaria en EUR (150.000 EUR, 0 comisiones),
    neteo de ordenes, liquidez, intradia/fuente, 10 deciles + Spearman, top-15 importancia,
    y lectura descriptiva a 5 y 20 sesiones (agrupacion semanal/mensual + libro escalonado real 1/5 y 1/20).

Uso:
    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/027_modelo_1sesion.py
"""
from __future__ import annotations

import glob
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor

sys.path.insert(0, "/opt/lab")
from criba.motor import TRAMOS_MALOS, listón, ols_agrupado, variables_baratas  # noqa: E402

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
TABLA_INTRA = "/opt/lab/bitacora/contrastes/026_tabla_intradia_v2.parquet"
SALIDA_MD = "/opt/lab/bitacora/contrastes/027_modelo_1sesion.salida.md"

DESDE = pd.Timestamp("2016-09-21")
HASTA = pd.Timestamp("2024-05-31")
N_UNIV = 400
FUERA = {"TIE", "BMC", "HAR", "TEG", "CBE", "CFC", "SLE"}

AAPL_SPLIT = pd.Timestamp("2020-08-31")
KDP_DIV = pd.Timestamp("2018-07-10")
KDP_FAC = 1.0 - 103.75 / 123.66

CAPITAL_TOTAL = 150000.0
CAPITAL_LADO = 75000.0
ANIOS_WF = (2018, 2019, 2020, 2021, 2022, 2023, 2024)
EMBARGO_SESIONES = 5
LISTON_CRITICO = 2.17
N_PRUEBA = 11

# Bloques de variables (60 de accion ranqueadas + 5 de regimen sin ranquear = 65)
COLS_A_MOTOR = [
    "vol_20d", "vol_60d", "vol_ratio",
    "ret_1d", "ret_5d", "ret_20d", "ret_60d", "ret_120d",
    "dist_ma20", "dist_ma50", "dist_ma200",
    "pos_rango_20d", "pos_rango_60d", "rsi14",
    "vol_negociado", "liquidez", "beta_60d", "rango_atr",
]
COLS_A_EXTRA = [
    "gap_d", "gap_res_d",
    "res_1d_prev", "res_5d_prev", "res_20d_prev",
    "hl_ratio_prev", "clv_prev",
]
COLS_A = COLS_A_MOTOR + COLS_A_EXTRA  # 25

COLS_B_FRESCAS = [
    "z_1431_1531", "z_1431_1501", "z_1431_1446",
    "z_1501_1531", "z_dia_1531", "z_cierre_a_1531",
]
COLS_B_H300 = [
    "z", "vrel", "sig_h", "z30", "z15", "z5", "acel",
    "dist_vwap", "pos_rango_dia", "vrel_5m",
    "vol_realizada_15_60", "rango_ventana",
    "mv_1", "mv_2_5", "mv_6_20", "mv_vrel_1",
    "mv_bvc_1", "mv_bvc_5", "bvc_d1", "bvc_d5", "vrel_sem",
]
COLS_B = COLS_B_FRESCAS + COLS_B_H300  # 27

COLS_C = [
    "z_sem", "z_menos_sem",
    "y60_sem", "y60_menos_sem",
    "dia1531_sem", "dia1531_menos_sem",
    "res1d_menos_sem", "res5d_menos_sem",
]  # 8

COLS_D = [
    "spy_ret_5d", "spy_ret_20d", "spy_vol_20d", "disp_d1", "r_spy_1531",
]  # 5

COLS_ACCION = COLS_A + COLS_B + COLS_C  # 60
COLS_X_ALL = COLS_ACCION + COLS_D       # 65

assert len(COLS_A) == 25 and len(COLS_B) == 27 and len(COLS_C) == 8 and len(COLS_D) == 5
assert len(COLS_ACCION) == 60 and len(COLS_X_ALL) == 65
assert len(set(COLS_X_ALL)) == 65


class Log:
    def __init__(self, path: str):
        self.path = path
        self.lines: list[str] = []

    def p(self, s: str = ""):
        print(s, flush=True)
        self.lines.append(s)

    def save(self):
        nl = chr(10)
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(nl.join(self.lines) + nl)


def leer_diario_cortado(path: str) -> pd.DataFrame:
    d = pd.read_parquet(path)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    d.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
    d = d[d.index <= HASTA][["Open", "High", "Low", "Close", "Volume"]].astype(float).copy()
    return d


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


def media_t_agrupado(y: np.ndarray, grupos: np.ndarray):
    ok = np.isfinite(y)
    y = y[ok].astype(np.float64)
    g = grupos[ok]
    n_g = int(len(np.unique(g))) if len(g) else 0
    if len(y) < 3 or n_g < 2:
        return np.nan, np.nan, int(len(y)), n_g
    b, t = ols_agrupado(y, np.ones((len(y), 1), dtype=np.float64), g)
    return float(b[0]), float(t[0]), int(len(y)), n_g


def asignar_deciles_sesion(gid: np.ndarray, score: np.ndarray, min_n: int = 20) -> np.ndarray:
    """Asigna deciles 1..10 dentro de cada sesion (desempate determinista por orden previo de ticker)."""
    dec = np.zeros(len(score), dtype=np.int8)
    ok = np.isfinite(score)
    if not ok.any():
        return dec
    sub = pd.DataFrame({"gid": gid[ok], "sc": score[ok], "idx": np.flatnonzero(ok)})
    cnt = sub.groupby("gid", sort=False)["sc"].transform("size").to_numpy()
    rk = sub.groupby("gid", sort=False)["sc"].rank(method="first", ascending=True).to_numpy()
    d = np.floor((rk - 1.0) * 10.0 / cnt).astype(np.int8) + 1
    d = np.clip(d, 1, 10)
    d = np.where(cnt >= min_n, d, 0)
    dec[sub["idx"].to_numpy()] = d
    return dec


def spearman_10(vals: np.ndarray) -> float:
    """Correlacion de Spearman exacta entre [1..10] y las medias de los 10 deciles."""
    x = np.arange(1, len(vals) + 1, dtype=np.float64)
    ry = pd.Series(vals).rank(method="average").to_numpy(dtype=np.float64)
    if not np.isfinite(ry).all() or np.std(ry) == 0:
        return np.nan
    return float(np.corrcoef(x, ry)[0, 1])


def construir_pares_mensuales(df: pd.DataFrame, res_mat: pd.DataFrame, univ_por_dia: dict) -> pd.DataFrame:
    """Calcula y60_sem, y60_menos_sem, dia1531_sem, dia1531_menos_sem, res1d_menos_sem, res5d_menos_sem
    de forma estrictamente causal por mes natural M (250 sesiones < M, min 150 comunes, top-10 entre top-400 de M-1)."""
    all_tickers = sorted(df["ticker"].unique())
    t2i = {t: i for i, t in enumerate(all_tickers)}
    n_t = len(all_tickers)

    res_mat = res_mat.reindex(columns=all_tickers).sort_index()
    res_dates = res_mat.index

    meses_ser = df["sesion"].dt.to_period("M")
    meses = sorted(meses_ser.unique())
    mes_grupos = df.groupby(meses_ser, sort=False).indices

    cols_in = ["z_1431_1531", "z_cierre_a_1531", "res_1d_prev", "res_5d_prev"]
    outs = {c: np.full(len(df), np.nan, dtype=np.float64) for c in cols_in}
    n_peers_res1d = np.zeros(len(df), dtype=np.int16)
    n_meses_ok = 0

    for mes in meses:
        inicio_mes = mes.start_time  # estrictamente < inicio_mes
        prev_dates = res_dates[res_dates < inicio_mes]
        if len(prev_dates) < 150:
            continue
        win_dates = prev_dates[-250:]
        win = res_mat.loc[win_dates]

        ultima_prev = prev_dates[-1]
        cand_set = univ_por_dia.get(ultima_prev, set())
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
                # orden determinista descendente en correlacion
                ord_desc = np.argsort(-vals, kind="mergesort")[:10]
                chosen = cand_idx_global[ok_pos[ord_desc]]
            else:
                chosen = cand_idx_global[ok_pos]
            W[gi, chosen] = 1.0

        n_meses_ok += 1
        idx_m = mes_grupos[mes]
        sub_m = df.iloc[idx_m]
        gid_m = sub_m["gid"].to_numpy()
        ti_m = sub_m["ticker"].map(t2i).to_numpy(dtype=np.int64)
        ug, inv_g = np.unique(gid_m, return_inverse=True)
        n_g = len(ug)

        for c in cols_in:
            arr = sub_m[c].to_numpy(dtype=np.float64)
            M_val = np.zeros((n_g, n_t), dtype=np.float64)
            M_ok = np.zeros((n_g, n_t), dtype=np.float64)
            fa = np.isfinite(arr)
            M_val[inv_g[fa], ti_m[fa]] = arr[fa]
            M_ok[inv_g[fa], ti_m[fa]] = 1.0
            sum_v = M_val @ W.T
            cnt_v = M_ok @ W.T
            cv = cnt_v[inv_g, ti_m]
            sv = sum_v[inv_g, ti_m]
            with np.errstate(divide="ignore", invalid="ignore"):
                outs[c][idx_m] = np.where(cv > 0, sv / cv, np.nan)
            if c == "res_1d_prev":
                n_peers_res1d[idx_m] = cv.astype(np.int16)

    df["y60_sem"] = outs["z_1431_1531"]
    df["y60_menos_sem"] = df["z_1431_1531"] - df["y60_sem"]
    df["dia1531_sem"] = outs["z_cierre_a_1531"]
    df["dia1531_menos_sem"] = df["z_cierre_a_1531"] - df["dia1531_sem"]
    df["res1d_menos_sem"] = df["res_1d_prev"] - outs["res_1d_prev"]
    df["res5d_menos_sem"] = df["res_5d_prev"] - outs["res_5d_prev"]

    m18 = df["sesion"] >= pd.Timestamp("2018-01-01")
    info = {
        "n_meses_ok": n_meses_ok,
        "n_meses_tot": len(meses),
        "cob_res1d_18": float(df.loc[m18, "res1d_menos_sem"].notna().mean() * 100.0),
        "cob_y60_18": float(df.loc[m18, "y60_menos_sem"].notna().mean() * 100.0),
        "med_peers_18": float(np.median(n_peers_res1d[m18])),
    }
    return df, info


def transformar_X(df: pd.DataFrame) -> np.ndarray:
    """Bloques A, B, C (60 cols): rango percentil centrado en [-0.5, +0.5] dentro de D, NaN -> 0.0.
    Bloque D (5 cols): sin ranquear, +-inf -> NaN -> 0.0."""
    n = len(df)
    X = np.empty((n, len(COLS_X_ALL)), dtype=np.float64)
    gid = df["gid"]
    for j, c in enumerate(COLS_ACCION):
        s = df[c].replace([np.inf, -np.inf], np.nan)
        rk = s.groupby(gid, sort=False).rank(method="average", na_option="keep")
        cnt = s.groupby(gid, sort=False).transform("count")
        val = ((rk - 0.5) / cnt - 0.5).replace([np.inf, -np.inf], np.nan).fillna(0.0).to_numpy(dtype=np.float64)
        X[:, j] = val
    for k, c in enumerate(COLS_D):
        s = df[c].replace([np.inf, -np.inf], np.nan).fillna(0.0).to_numpy(dtype=np.float64)
        X[:, len(COLS_ACCION) + k] = s
    assert np.isfinite(X).all(), "NaN/Inf residual en matriz X!"
    assert X[:, :len(COLS_ACCION)].min() >= -0.5 - 1e-12 and X[:, :len(COLS_ACCION)].max() <= 0.5 + 1e-12
    return X


def stats_curva_diaria(ser: pd.Series) -> dict:
    q = ser.to_numpy(dtype=np.float64)
    mean = float(q.mean())
    sd = float(q.std(ddof=1)) if len(q) > 1 else np.nan
    sharpe = (mean / sd * np.sqrt(252.0)) if (np.isfinite(sd) and sd > 0) else np.nan
    n_m1 = int((q < -1000.0).sum())
    n_m2 = int((q < -2000.0).sum())
    w = ser.groupby(ser.index.to_period("W")).sum()
    n_w4 = int((w < -4000.0).sum())
    i_min = int(np.argmin(q))
    return {
        "n_dias": len(q),
        "n_sem": len(w),
        "media": mean,
        "sd": sd,
        "sharpe": sharpe,
        "n_m1": n_m1,
        "pct_m1": n_m1 / len(q) * 100.0,
        "n_m2": n_m2,
        "pct_m2": n_m2 / len(q) * 100.0,
        "n_w4": n_w4,
        "pct_w4": n_w4 / len(w) * 100.0 if len(w) else 0.0,
        "peor": float(q[i_min]),
        "peor_dt": str(ser.index[i_min].date()),
    }


def evaluar_senial_ls_1d(df: pd.DataFrame, score: np.ndarray, min_n: int = 20):
    """Devuelve DataFrame diario con pago_sig, pago_pb_cub, pago_pb_ls por sesion para D10-D1."""
    dec = asignar_deciles_sesion(df["gid"].to_numpy(), score, min_n=min_n)
    tmp = df[["gid", "sesion", "anio", "A_y_d1", "r_cub_d1", "r_sim_d1"]].copy()
    tmp["dec"] = dec
    d10 = tmp[tmp["dec"] == 10].groupby("gid").agg(
        a=("A_y_d1", "mean"), rc=("r_cub_d1", "mean"), rs=("r_sim_d1", "mean"),
        sesion=("sesion", "first"), anio=("anio", "first"),
    )
    d1 = tmp[tmp["dec"] == 1].groupby("gid").agg(
        a=("A_y_d1", "mean"), rc=("r_cub_d1", "mean"), rs=("r_sim_d1", "mean"),
    )
    com = d10.index.intersection(d1.index)
    out = pd.DataFrame({
        "gid": com.to_numpy(dtype=np.int64),
        "sesion": d10.loc[com, "sesion"].to_numpy(),
        "anio": d10.loc[com, "anio"].to_numpy(),
        "pago_sig": 0.5 * (d10.loc[com, "a"].to_numpy() - d1.loc[com, "a"].to_numpy()),
        "pago_pb_cub": 0.5 * (d10.loc[com, "rc"].to_numpy() - d1.loc[com, "rc"].to_numpy()) * 1e4,
        "pago_pb_ls": 0.5 * (d10.loc[com, "rs"].to_numpy() - d1.loc[com, "rs"].to_numpy()) * 1e4,
    })
    return out


def calcular_neteo_diario_1d(oos: pd.DataFrame, dec_col: str) -> dict:
    """Regla exacta del encargo §5.4 entre sesiones consecutivas D-1 -> D:
      - misma accion sigue en D10 o sigue en D1: 0 ordenes
      - cambio de lado D10 <-> D1: 1 orden de doble tamano
      - entrada o salida: 1 orden
    Sin netear: abrir D10+D1 y cerrar al dia siguiente = 2 * (|D10| + |D1|) ordenes/dia, 300.000 EUR/dia."""
    sub = oos[oos[dec_col].isin([1, 10])][["sesion", "ticker", dec_col]].copy()
    sub["side"] = np.where(sub[dec_col] == 10, 1, -1)

    sesiones = sorted(sub["sesion"].unique())
    pos_por_dia = {}
    for ses, g in sub.groupby("sesion", sort=True):
        n10 = int((g["side"] == 1).sum())
        n1 = int((g["side"] == -1).sum())
        pos = {}
        for tk, sd in zip(g["ticker"].to_numpy(), g["side"].to_numpy()):
            eur = CAPITAL_LADO / (n10 if sd == 1 else n1)
            pos[tk] = (int(sd), eur)
        pos_por_dia[ses] = pos

    ord_sin = []
    eur_sin = []
    ord_net = []
    eur_net = []

    prev_pos: dict[str, tuple[int, float]] | None = None
    for ses in sesiones:
        curr = pos_por_dia[ses]
        ord_sin.append(2 * len(curr))
        eur_sin.append(2.0 * CAPITAL_TOTAL)
        if prev_pos is None:
            # Primera sesion del tramo: solo entrada inicial (no se cuenta en la media de transiciones D-1 -> D)
            prev_pos = curr
            continue
        n_o = 0
        e_o = 0.0
        for tk in set(prev_pos.keys()) | set(curr.keys()):
            in_p = tk in prev_pos
            in_c = tk in curr
            if in_p and in_c:
                sp, ep = prev_pos[tk]
                sc, ec = curr[tk]
                if sp == sc:
                    continue  # 0 ordenes
                else:
                    n_o += 1
                    e_o += ep + ec  # 1 orden de doble tamano
            elif in_p:
                n_o += 1
                e_o += prev_pos[tk][1]
            else:
                n_o += 1
                e_o += curr[tk][1]
        ord_net.append(n_o)
        eur_net.append(e_o)
        prev_pos = curr

    ord_sin_a = np.array(ord_sin, dtype=np.float64)
    eur_sin_a = np.array(eur_sin, dtype=np.float64)
    ord_net_a = np.array(ord_net, dtype=np.float64)
    eur_net_a = np.array(eur_net, dtype=np.float64)

    return {
        "ord_sin_media": float(ord_sin_a.mean()),
        "ord_sin_mediana": float(np.median(ord_sin_a)),
        "tam_sin_eur": float(eur_sin_a.sum() / ord_sin_a.sum()),
        "ord_net_media": float(ord_net_a.mean()),
        "ord_net_mediana": float(np.median(ord_net_a)),
        "tam_net_eur": float(eur_net_a.sum() / ord_net_a.sum()),
        "reduccion_pct": float((1.0 - ord_net_a.mean() / ord_sin_a.mean()) * 100.0),
        "rot_un_lado_pct": float((eur_net_a.mean() / (2.0 * CAPITAL_TOTAL)) * 100.0),
        "rot_bruta_pct": float((eur_net_a.mean() / CAPITAL_TOTAL) * 100.0),
    }


def simular_libro_escalonado(
    oos: pd.DataFrame,
    dec_col: str,
    H: int,
    spy_cal: pd.DatetimeIndex,
    C_df: pd.DataFrame,
    B_df: pd.DataFrame,
    spy_c: pd.Series,
) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Libro escalonado real sin solape: 1/H de 150.000 EUR rotado cada sesion valida y mantenido H sesiones SPY.
    Devuelve (pnl_cub_diario, pnl_ls_diario, ordenes_netas_diarias) indexadas por sesion SPY desde 2018-01-02."""
    first_oos = oos["sesion"].min()
    cal = spy_cal[spy_cal >= first_oos]
    cal_pos = {d: i for i, d in enumerate(cal)}
    n_days = len(cal)

    # Pre-construir mangas por sesion valida
    sub = oos[oos[dec_col].isin([1, 10])][["sesion", "ticker", dec_col]].copy()
    sub["side"] = np.where(sub[dec_col] == 10, 1, -1)
    sleeves_by_day: dict[int, dict[str, float]] = {}
    cap_lado_sleeve = CAPITAL_LADO / float(H)
    for ses, g in sub.groupby("sesion", sort=True):
        if ses not in cal_pos:
            continue
        n10 = int((g["side"] == 1).sum())
        n1 = int((g["side"] == -1).sum())
        if n10 == 0 or n1 == 0:
            continue
        sl = {}
        for tk, sd in zip(g["ticker"].to_numpy(), g["side"].to_numpy()):
            sl[tk] = (cap_lado_sleeve / n10) if sd == 1 else -(cap_lado_sleeve / n1)
        sleeves_by_day[cal_pos[ses]] = sl

    # Retornos diarios y betas alineados a `cal`
    C_sub = C_df.reindex(cal)
    B_sub = B_df.reindex(cal)
    spy_sub = spy_c.reindex(cal)
    rs_arr = (spy_sub / spy_sub.shift(1) - 1.0).to_numpy(dtype=np.float64)

    tickers_u = sorted({tk for sl in sleeves_by_day.values() for tk in sl.keys()})
    t2i = {tk: i for i, tk in enumerate(tickers_u)}
    C_np = C_sub.reindex(columns=tickers_u).to_numpy(dtype=np.float64)
    B_np = B_sub.reindex(columns=tickers_u).to_numpy(dtype=np.float64)

    pnl_cub = np.zeros(n_days, dtype=np.float64)
    pnl_ls = np.zeros(n_days, dtype=np.float64)
    ord_net = np.zeros(n_days, dtype=np.float64)

    active: list[tuple[int, dict[str, float]]] = []  # (expiry_idx, {tk: dollars})
    pos_prev: dict[str, float] = {}

    for i in range(n_days):
        # 1. Realizar P&L del dia i (desde cierre i-1 hasta cierre i)
        if i >= 1 and pos_prev:
            rs_i = rs_arr[i]
            tot_c = 0.0
            tot_l = 0.0
            for tk, dol in pos_prev.items():
                j = t2i[tk]
                c0 = C_np[i - 1, j]
                c1 = C_np[i, j]
                if not (np.isfinite(c0) and np.isfinite(c1) and c0 > 0 and c1 > 0):
                    continue
                r_acc = c1 / c0 - 1.0
                b = B_np[i - 1, j]
                if not np.isfinite(b):
                    b = 1.0
                tot_l += dol * r_acc
                tot_c += dol * (r_acc - b * rs_i)
            pnl_cub[i] = tot_c
            pnl_ls[i] = tot_l

        # 2. Expirar mangas que cumplen H sesiones en i y abrir nueva manga si i es sesion valida
        active = [(exp, sl) for (exp, sl) in active if exp > i]
        if i in sleeves_by_day:
            active.append((i + H, sleeves_by_day[i]))

        pos_curr: dict[str, float] = {}
        for _, sl in active:
            for tk, dol in sl.items():
                pos_curr[tk] = pos_curr.get(tk, 0.0) + dol

        # Ordenes neteadas al cierre de i
        n_ord = 0
        for tk in set(pos_prev.keys()) | set(pos_curr.keys()):
            if abs(pos_curr.get(tk, 0.0) - pos_prev.get(tk, 0.0)) > 1e-6:
                n_ord += 1
        ord_net[i] = n_ord
        pos_prev = pos_curr

    s_cub = pd.Series(pnl_cub, index=cal)
    s_ls = pd.Series(pnl_ls, index=cal)
    s_ord = pd.Series(ord_net, index=cal)
    return s_cub, s_ls, s_ord


def main():
    t0 = time.time()
    log = Log(SALIDA_MD)
    log.p("# 027 — Prueba n.º 11: Modelo transversal a 1 sesión (MOC D → MOC D+1) + lectura descriptiva a 5 y 20 sesiones")
    log.p("")

    # =========================================================================
    # 1. CARGAR SPY, SESIONES VALIDAS Y TABLA INTRADIA (hora == 300)
    # =========================================================================
    spy_df = leer_diario_cortado(f"{R}/SPY/daily.parquet")
    spy_cal = spy_df.index
    spy_c = spy_df["Close"]
    spy_o = spy_df["Open"]
    r_spy = np.log(spy_c / spy_c.shift(1))
    gap_spy = np.log(spy_o / spy_c.shift(1))
    rs_d1_ser = np.log(spy_c.shift(-1) / spy_c)
    rs_sim_d1_ser = spy_c.shift(-1) / spy_c - 1.0
    rs_noche_ser = np.log(spy_o.shift(-1) / spy_c)
    rs_sim_noche_ser = spy_o.shift(-1) / spy_c - 1.0
    rs_ses_d1_ser = np.log(spy_c.shift(-1) / spy_o.shift(-1))
    rs_sim_ses_d1_ser = spy_c.shift(-1) / spy_o.shift(-1) - 1.0
    rs_d5_ser = np.log(spy_c.shift(-5) / spy_c)
    rs_sim_d5_ser = spy_c.shift(-5) / spy_c - 1.0
    rs_d20_ser = np.log(spy_c.shift(-20) / spy_c)
    rs_sim_d20_ser = spy_c.shift(-20) / spy_c - 1.0

    # Variables de regimen de SPY (todas causales <= D-1)
    spy_ret_5d_ser = (spy_c / spy_c.shift(5) - 1.0).shift(1)
    spy_ret_20d_ser = (spy_c / spy_c.shift(20) - 1.0).shift(1)
    spy_vol_20d_ser = r_spy.rolling(20).std().shift(1)

    # Leer tabla intradia SOLO hora == 300, excluyendo columnas prohibidas (hueco_noche, y2_s60, yb_*, res_ayer, liq)
    cols_h300_read = [
        "ticker", "sesion", "hora", "fuente",
        "y_s60", "y_s30", "y_s15", "rs_s60",
        "z_desde_apertura", "r_spy_desde_apertura",
        "z", "vrel", "sig_h", "z30", "z15", "z5", "acel",
        "dist_vwap", "pos_rango_dia", "vrel_5m",
        "vol_realizada_15_60", "rango_ventana",
        "mv_1", "mv_2_5", "mv_6_20", "mv_vrel_1",
        "mv_bvc_1", "mv_bvc_5", "bvc_d1", "bvc_d5", "vrel_sem",
        "z_sem", "z_menos_sem",
    ]
    h300 = pd.read_parquet(TABLA_INTRA, columns=cols_h300_read, filters=[("hora", "==", 300)])
    h300["sesion"] = pd.to_datetime(h300["sesion"]).dt.normalize()
    assert h300["sesion"].max() <= HASTA, "Fuga de fecha en tabla intradia!"
    h300_cnt = h300.groupby("sesion").size()
    ses_rango = spy_cal[(spy_cal >= DESDE) & (spy_cal <= HASTA)]
    ses_validas = pd.DatetimeIndex([d for d in ses_rango if h300_cnt.get(d, 0) >= 200])
    ses_excluidas = sorted(set(ses_rango) - set(ses_validas))
    ses_validas_set = set(ses_validas)
    print(f"[{time.time()-t0:.1f}s] SPY sesiones en rango: {len(ses_rango)} | validas (>=200 en h300): {len(ses_validas)} "
          f"| excluidas (medias sesiones): {len(ses_excluidas)}", flush=True)

    # r_spy_1531 por sesion valida: mediana transversal de (r_spy_desde_apertura + rs_s60) en hora == 300
    r_spy_1531_map = (h300["r_spy_desde_apertura"] + h300["rs_s60"]).groupby(h300["sesion"]).median().to_dict()

    # =========================================================================
    # 2. CARGAR TODOS LOS DAILY.PARQUET, LIMPIAR, REINDEXAR A SPY Y CONSTRUIR PANEL
    # =========================================================================
    dv_dict = {}
    res_d_dict = {}
    c_dict = {}
    b_dict = {}
    partes = []

    daily_paths = sorted(glob.glob(f"{R}/*/daily.parquet"))
    n_tickers_leidos = 0
    for p in daily_paths:
        t = Path(p).parent.name
        if t == "SPY" or t in FUERA:
            continue
        d_raw = leer_diario_cortado(p)
        if d_raw.empty:
            continue
        n_tickers_leidos += 1
        d_raw = arreglar_diario(t, d_raw)
        # Reindexacion obligatoria al calendario de SPY ANTES de cualquier shift/rolling/retorno futuro
        d = d_raw.reindex(spy_cal)
        for col_px in ("Open", "High", "Low", "Close"):
            bad = d[col_px] <= 0.0
            if bad.any():
                d.loc[bad, col_px] = np.nan

        c = d["Close"]
        o = d["Open"]
        hi = d["High"]
        lo = d["Low"]
        vol = d["Volume"]

        dv_med20 = (c * vol).rolling(20).median().shift(1)
        dv_dict[t] = dv_med20
        c_dict[t] = c

        r_d = np.log(c / c.shift(1))
        beta = (r_d.rolling(60, min_periods=40).cov(r_spy) / r_spy.rolling(60, min_periods=40).var()).shift(1).clip(-1.0, 4.0)
        b_dict[t] = beta
        res_d = r_d - beta * r_spy
        res_d_dict[t] = res_d
        sig_d = res_d.rolling(60, min_periods=40).std().shift(1)

        # Mascara preliminar en sesiones validas (antes de top-400)
        c_prev = c.shift(1)
        c_p1 = c.shift(-1)
        o_p1 = o.shift(-1)
        c_p5 = c.shift(-5)
        c_p20 = c.shift(-20)

        m_ses = spy_cal.isin(ses_validas_set)
        m_pre = (
            m_ses
            & dv_med20.notna().to_numpy()
            & (c_prev >= 5.0).to_numpy()
            & np.isfinite(beta.to_numpy())
            & np.isfinite(sig_d.to_numpy()) & (sig_d.to_numpy() > 0.0)
            & np.isfinite(c.to_numpy()) & (c.to_numpy() > 0.0)
            & np.isfinite(c_p1.to_numpy()) & (c_p1.to_numpy() > 0.0)
        )
        if not m_pre.any():
            continue

        # 18 variables de accion de motor.variables_baratas (todas .shift(1))
        Xb = variables_baratas(d, spy_c)[COLS_A_MOTOR].replace([np.inf, -np.inf], np.nan)
        Xb["beta_60d"] = beta

        # 7 variables diarias construidas (todas causales a las 15:35 de D)
        gap_d = np.log(o / c_prev)
        gap_res_d = (gap_d - beta * gap_spy) / sig_d
        res_1d_prev = res_d.shift(1) / sig_d
        res_5d_prev = res_d.rolling(5).sum().shift(1) / (sig_d * np.sqrt(5.0))
        res_20d_prev = res_d.rolling(20).sum().shift(1) / (sig_d * np.sqrt(20.0))
        hl_ratio_prev = np.log(hi.shift(1) / lo.shift(1)) / sig_d
        hl_diff_prev = (hi.shift(1) - lo.shift(1)).replace(0.0, np.nan)
        clv_prev = (2.0 * c_prev - hi.shift(1) - lo.shift(1)) / hl_diff_prev

        # Objetivos 1 sesion, noche/sesion D+1, 5 y 20 sesiones
        r_d1 = np.log(c_p1 / c)
        y_d1 = (r_d1 - beta * rs_d1_ser) / sig_d
        r_sim_d1 = c_p1 / c - 1.0
        r_cub_d1 = r_sim_d1 - beta * rs_sim_d1_ser

        y_noche = (np.log(o_p1 / c) - beta * rs_noche_ser) / sig_d
        r_cub_noche = (o_p1 / c - 1.0) - beta * rs_sim_noche_ser
        y_ses_d1 = (np.log(c_p1 / o_p1) - beta * rs_ses_d1_ser) / sig_d
        r_cub_ses_d1 = (c_p1 / o_p1 - 1.0) - beta * rs_sim_ses_d1_ser

        y_d5 = (np.log(c_p5 / c) - beta * rs_d5_ser) / (sig_d * np.sqrt(5.0))
        r_cub_d5 = (c_p5 / c - 1.0) - beta * rs_sim_d5_ser
        y_d20 = (np.log(c_p20 / c) - beta * rs_d20_ser) / (sig_d * np.sqrt(20.0))
        r_cub_d20 = (c_p20 / c - 1.0) - beta * rs_sim_d20_ser

        idx_ok = spy_cal[m_pre]
        sub_df = Xb.loc[idx_ok].copy()
        sub_df["ticker"] = t
        sub_df["sesion"] = idx_ok
        sub_df["beta"] = beta.loc[idx_ok].to_numpy()
        sub_df["sig_d"] = sig_d.loc[idx_ok].to_numpy()
        sub_df["gap_d"] = gap_d.loc[idx_ok].to_numpy()
        sub_df["gap_res_d"] = gap_res_d.loc[idx_ok].to_numpy()
        sub_df["res_1d_prev"] = res_1d_prev.loc[idx_ok].to_numpy()
        sub_df["res_5d_prev"] = res_5d_prev.loc[idx_ok].to_numpy()
        sub_df["res_20d_prev"] = res_20d_prev.loc[idx_ok].to_numpy()
        sub_df["hl_ratio_prev"] = hl_ratio_prev.loc[idx_ok].to_numpy()
        sub_df["clv_prev"] = clv_prev.loc[idx_ok].to_numpy()
        sub_df["y_d1"] = y_d1.loc[idx_ok].to_numpy()
        sub_df["r_sim_d1"] = r_sim_d1.loc[idx_ok].to_numpy()
        sub_df["r_cub_d1"] = r_cub_d1.loc[idx_ok].to_numpy()
        sub_df["y_noche"] = y_noche.loc[idx_ok].to_numpy()
        sub_df["r_cub_noche"] = r_cub_noche.loc[idx_ok].to_numpy()
        sub_df["y_ses_d1"] = y_ses_d1.loc[idx_ok].to_numpy()
        sub_df["r_cub_ses_d1"] = r_cub_ses_d1.loc[idx_ok].to_numpy()
        sub_df["y_d5"] = y_d5.loc[idx_ok].to_numpy()
        sub_df["r_cub_d5"] = r_cub_d5.loc[idx_ok].to_numpy()
        sub_df["y_d20"] = y_d20.loc[idx_ok].to_numpy()
        sub_df["r_cub_d20"] = r_cub_d20.loc[idx_ok].to_numpy()
        partes.append(sub_df.reset_index(drop=True))

    print(f"[{time.time()-t0:.1f}s] Leidos {n_tickers_leidos} daily.parquet limpios y alineados a SPY", flush=True)

    # Top-400 causal diario (estrictamente sobre dv_med20 <= D-1, antes de filtrar por Close_{D+1})
    dv_df = pd.DataFrame(dv_dict, index=spy_cal)
    dv_df = dv_df.reindex(columns=sorted(dv_df.columns))
    rk_top = dv_df.rank(axis=1, ascending=False, method="first")
    in_top400 = rk_top <= N_UNIV
    univ_por_dia = {}
    cols_arr = np.array(dv_df.columns)
    for dt_i, row_mask in zip(spy_cal, in_top400.to_numpy()):
        univ_por_dia[dt_i] = set(cols_arr[row_mask])

    # Construir tabla top-400 (ticker, sesion) en sesiones validas para hacer inner join limpio
    top_pairs = in_top400.loc[ses_validas].stack()
    top_pairs = top_pairs[top_pairs].index.to_frame(index=False, name=["sesion", "ticker"])
    n_top400_bruto = len(top_pairs)

    df = pd.concat(partes, ignore_index=True)
    df = df.merge(top_pairs, on=["sesion", "ticker"], how="inner")
    n_drop_filtros = n_top400_bruto - len(df)
    assert df["sesion"].max() < HASTA, "La ultima sesion 2024-05-31 no deberia tener Close_{D+1}!"
    assert not df["ticker"].isin(FUERA).any(), "Ticker excluido presente!"

    # LEFT JOIN con hora == 300 de 026_tabla_intradia_v2.parquet
    h300_join = h300.drop(columns=["hora"]).rename(columns={
        "y_s60": "z_1431_1531",
        "y_s30": "z_1431_1501",
        "y_s15": "z_1431_1446",
    })
    h300_join["tiene_intra"] = np.int8(1)
    df = df.merge(h300_join, on=["ticker", "sesion"], how="left")
    df["tiene_intra"] = df["tiene_intra"].fillna(0).astype(np.int8)
    df["fuente"] = df["fuente"].fillna(-1).astype(np.int8)

    # Completar Bloque B (variables derivadas hasta 15:31)
    df["z_1501_1531"] = df["z_1431_1531"] - df["z_1431_1501"]
    df["z_dia_1531"] = (df["z_desde_apertura"] * np.sqrt(5.0) + df["z_1431_1531"]) / np.sqrt(6.0)
    df["z_cierre_a_1531"] = df["gap_res_d"] + (df["z_dia_1531"] * np.sqrt(6.0) * df["sig_h"]) / df["sig_d"]

    # Orden determinista por (sesion, ticker)
    df = df.sort_values(["sesion", "ticker"], kind="mergesort").reset_index(drop=True)
    df["gid"] = df["sesion"].values.astype("datetime64[D]").astype(np.int64)
    df["anio"] = df["sesion"].dt.year
    malo = np.zeros(len(df), dtype=bool)
    for a, b in TRAMOS_MALOS:
        malo |= (df["sesion"] >= a).to_numpy() & (df["sesion"] <= b).to_numpy()
    df["malo"] = malo

    # Bloque C: 10 semejantes causales mensuales
    res_mat = pd.DataFrame(res_d_dict, index=spy_cal)
    df, peers_info = construir_pares_mensuales(df, res_mat, univ_por_dia)

    # Bloque D: 5 variables de regimen (causales, sin ranquear)
    df["spy_ret_5d"] = df["sesion"].map(spy_ret_5d_ser)
    df["spy_ret_20d"] = df["sesion"].map(spy_ret_20d_ser)
    df["spy_vol_20d"] = df["sesion"].map(spy_vol_20d_ser)
    df["disp_d1"] = df.groupby("gid", sort=False)["res_1d_prev"].transform("std")
    df["r_spy_1531"] = df["sesion"].map(r_spy_1531_map)

    # Objetivos centrados transversalmente dentro de D (sin recortar ni winsorizar)
    df["A_y_d1"] = df["y_d1"] - df.groupby("gid", sort=False)["y_d1"].transform("mean")
    df["A_y_d5"] = df["y_d5"] - df.groupby("gid", sort=False)["y_d5"].transform("mean")
    df["A_y_d20"] = df["y_d20"] - df.groupby("gid", sort=False)["y_d20"].transform("mean")
    df["A_r_cub_pb"] = (df["r_cub_d1"] - df.groupby("gid", sort=False)["r_cub_d1"].transform("mean")) * 1e4

    # Auditoria de resumen de tabla
    n_ses_tot = int(df["sesion"].nunique())
    n_ses_22 = int(df.loc[df["anio"] >= 2022, "sesion"].nunique())
    n_ses_18 = int(df.loc[df["anio"] >= 2018, "sesion"].nunique())
    cob_intra_tot = float(df["tiene_intra"].mean() * 100.0)
    cob_intra_22 = float(df.loc[df["anio"] >= 2022, "tiene_intra"].mean() * 100.0)
    med_n_dia = float(df.groupby("gid").size().median())

    log.p("## 0. Higiene y resumen del universo diario + LEFT JOIN intradía (`hora == 300`)")
    log.p("")
    log.p(f"- Periodo efectivo con `Close_{{D+1}}` válido: **`{df['sesion'].min().date()}` a `{df['sesion'].max().date()}`** "
          f"(corte estricto de todos los ficheros en `<= {HASTA.date()}`).")
    log.p(f"- Sesiones de SPY en `2016-09-21..2024-05-31`: **{len(ses_rango)}** | "
          f"Sesiones válidas (`>= 200` en `hora == 300`): **{len(ses_validas)}** "
          f"(excluidas **{len(ses_excluidas)}** medias sesiones de NYSE) | "
          f"Sesiones con `Close_{{D+1}}` válido: **{n_ses_tot}** "
          f"(2016-2021: **{n_ses_tot - n_ses_22}**, 2018-2024: **{n_ses_18}**, 2022-2024: **{n_ses_22}**).")
    log.p(f"- Filas elegibles: **{len(df):,}** (top-400 bruto en sesiones válidas: {n_top400_bruto:,}; "
          f"descartadas por `Close_{{D-1}} < 5`, `beta`/`sig_d` o `Close_D`/`Close_{{D+1}}` faltantes: {n_drop_filtros:,}).")
    log.p(f"- Acciones distintas: **{df['ticker'].nunique()}** | Mediana de acciones elegibles/sesión: **{med_n_dia:.0f}**.")
    log.p(f"- Cobertura LEFT JOIN con `hora == 300`: **{cob_intra_tot:.2f}%** total (**{cob_intra_22:.2f}%** en 2022-2024; "
          f"~{med_n_dia * (1.0 - cob_intra_tot / 100.0):.0f} acciones/día conservadas sin intradía).")
    log.p(f"- `sig_d`: mediana **{df['sig_d'].median():.5f}** ({df['sig_d'].median()*1e4:.1f} pb), "
          f"mínimo **{df['sig_d'].min():.5f}**, p95 **{df['sig_d'].quantile(0.95):.5f}**.")
    log.p(f"- `y_d1`: media `{df['y_d1'].mean():+.4f}`, sd `{df['y_d1'].std():.4f}`, "
          f"min `{df['y_d1'].min():.2f}`, max `{df['y_d1'].max():.2f}` (sin recortar ni winsorizar).")
    log.p(f"- Semejantes causales mensuales: **{peers_info['n_meses_ok']}/{peers_info['n_meses_tot']}** meses con pares; "
          f"cobertura en 2018-2024 de `res1d_menos_sem` **{peers_info['cob_res1d_18']:.2f}%** "
          f"(mediana **{peers_info['med_peers_18']:.0f}** vecinos), de `y60_menos_sem` **{peers_info['cob_y60_18']:.2f}%**.")
    log.p(f"- Variables `X`: **65** ({len(COLS_A)} Bloque A + {len(COLS_B)} Bloque B + {len(COLS_C)} Bloque C ranqueadas en `[-0,5, +0,5]` "
          f"+ {len(COLS_D)} Bloque D sin ranquear; cero `dropna` sobre `X`).")
    log.p("")

    # =========================================================================
    # 3. PASO 0 — CALIBRACION Y DESCRIPTIVO DE VALOR RELATIVO PURO (0 PLAZAS)
    # =========================================================================
    log.p("## Paso 0 — Calibración obligatoria y valor relativo puro a 1 sesión (0 plazas)")
    log.p("")

    rng0 = np.random.default_rng(0)
    s_rand = rng0.choice(np.array([-1.0, 1.0]), size=len(df))
    m_cal, t_cal, n_cal, n_ses_cal = media_t_agrupado(s_rand * df["A_y_d1"].to_numpy(), df["gid"].to_numpy())

    u_rand = np.random.default_rng(1).random(len(df))
    df_rls = evaluar_senial_ls_1d(df, u_rand)
    m_rls, t_rls, _, n_ses_rls = media_t_agrupado(df_rls["pago_sig"].to_numpy(), df_rls["gid"].to_numpy())

    pasa_cal = np.isfinite(t_cal) and abs(t_cal) < 2.0
    log.p("### 0.1 Puerta de calibración (umbral de aborto `|t| >= 2,00`)")
    log.p("")
    log.p("| prueba de calibración | n | sesiones | pago (`sigma_d`) | t agrupado por sesión | estado |")
    log.p("|---|---|---|---|---|---|")
    log.p(f"| signo aleatorio `{{-1, +1}}` (`rng(0)`) × `A_y_d1` (puerta obligatoria) | {n_cal:,} | {n_ses_cal} | {m_cal:+.5f} | {t_cal:.2f} | {'**PASA**' if pasa_cal else '**ABORTA**'} |")
    log.p(f"| cartera `D10 − D1` con orden aleatorio (`rng(1)`) | {n_ses_rls} días | {n_ses_rls} | {m_rls:+.5f} | {t_rls:.2f} | descriptivo |")
    log.p("")

    if not pasa_cal:
        log.p("**ABORTADO EN CALIBRACIÓN**: `|t| >= 2,00`. No se entrena LightGBM ni se apunta fila en `registro_pruebas.csv`.")
        log.save()
        sys.exit(2)

    log.p("### 0.2 Descriptivo de valor relativo puro a 1 sesión (`D10 − D1`, 0 modelos, 0 plazas)")
    log.p("")
    log.p("| señal pura (`D10` largo − `D1` corto) | periodo | sesiones | pago (`sigma_d`) | t (sesión) | bruto cubierto (pb) | t pb cub. |")
    log.p("|---|---|---|---|---|---|---|")
    for etq_s, col_s in [
        ("`-res1d_menos_sem` (1 sesión previa vs 10 semejantes)", "res1d_menos_sem"),
        ("`-dia1531_menos_sem` (día D hasta 15:31 vs 10 semejantes)", "dia1531_menos_sem"),
        ("`-res5d_menos_sem` (5 sesiones previas vs 10 semejantes)", "res5d_menos_sem"),
    ]:
        sc = (-df[col_s]).to_numpy(dtype=np.float64)
        ds = evaluar_senial_ls_1d(df, sc)
        for etq_p, mp in [
            ("2016-2021", ds["anio"] < 2022),
            ("**2022-2024**", ds["anio"] >= 2022),
            ("2016-2024", np.ones(len(ds), dtype=bool)),
        ]:
            s = ds[mp]
            ms, ts, _, nses = media_t_agrupado(s["pago_sig"].to_numpy(), s["gid"].to_numpy())
            mpb, tpb, _, _ = media_t_agrupado(s["pago_pb_cub"].to_numpy(), s["gid"].to_numpy())
            log.p(f"| {etq_s} | {etq_p} | {nses} | {ms:+.4f} | {ts:.2f} | {mpb:+.2f} | {tpb:.2f} |")
    log.p("")

    # =========================================================================
    # 4. PRUEBA N.º 11 — LIGHTGBM TRANSVERSAL A 1 SESION (WALK-FORWARD ANUAL)
    # =========================================================================
    log.p("---")
    log.p("")
    log.p(f"## Prueba n.º 11 — LightGBM transversal a 1 sesión (listón `|t| = {LISTON_CRITICO:.2f}`; `motor.listón({N_PRUEBA}) = {listón(N_PRUEBA):.2f}`)")
    log.p("")

    t_x = time.time()
    X_mat = transformar_X(df)
    print(f"[{time.time()-t0:.1f}s] Matriz X ({X_mat.shape}) normalizada en {time.time()-t_x:.1f}s", flush=True)

    y_all = df["A_y_d1"].to_numpy(dtype=np.float64)
    pred_lgbm = np.full(len(df), np.nan, dtype=np.float64)
    lgbm_gain = {}
    lgbm_split = {}

    log.p("### Entrenamiento walk-forward anual expansivo (embargo 5 sesiones)")
    log.p("")
    log.p("| año prueba | inicio train | fin train (tras embargo) | 5 sesiones embargadas | filas train | filas test | tiempo |")
    log.p("|---|---|---|---|---|---|---|")

    for Y in ANIOS_WF:
        tr_dates = sorted(df.loc[df["anio"] < Y, "sesion"].unique())
        te_dates = sorted(df.loc[df["anio"] == Y, "sesion"].unique())
        assert len(tr_dates) > EMBARGO_SESIONES, f"Pocas sesiones train antes de {Y}"
        emb_dates = tr_dates[-EMBARGO_SESIONES:]
        valid_tr_dates = set(tr_dates[:-EMBARGO_SESIONES])

        m_tr = df["sesion"].isin(valid_tr_dates).to_numpy()
        m_te = (df["anio"] == Y).to_numpy()

        max_tr = df.loc[m_tr, "sesion"].max()
        min_te = df.loc[m_te, "sesion"].min()
        # Verificar margen de >= 5 sesiones de calendario SPY entre fin de train e inicio de test
        gap_spy_ses = int(((spy_cal > max_tr) & (spy_cal < min_te)).sum())
        assert max_tr < emb_dates[0] < min_te and gap_spy_ses >= EMBARGO_SESIONES, (
            f"Fallo embargo en {Y}: max_tr={max_tr}, min_te={min_te}, gap={gap_spy_ses}"
        )

        tl0 = time.time()
        model = LGBMRegressor(
            num_leaves=31,
            learning_rate=0.05,
            n_estimators=300,
            min_child_samples=1000,
            subsample=0.5,
            subsample_freq=1,
            colsample_bytree=0.8,
            random_state=0,
            n_jobs=-1,
            verbose=-1,
        )
        model.fit(X_mat[m_tr], y_all[m_tr])
        pred_lgbm[m_te] = model.predict(X_mat[m_te])

        g_imp = model.booster_.feature_importance(importance_type="gain").astype(np.float64)
        s_imp = model.booster_.feature_importance(importance_type="split").astype(np.float64)
        lgbm_gain[Y] = (g_imp / g_imp.sum() * 100.0) if g_imp.sum() > 0 else np.zeros_like(g_imp)
        lgbm_split[Y] = (s_imp / s_imp.sum() * 100.0) if s_imp.sum() > 0 else np.zeros_like(s_imp)
        dt_l = time.time() - tl0

        log.p(
            f"| {Y} | {tr_dates[0].date()} | {max_tr.date()} | "
            f"{emb_dates[0].date()}..{emb_dates[-1].date()} | {int(m_tr.sum()):,} | {int(m_te.sum()):,} | {dt_l:.1f}s |"
        )

    df["y_hat"] = pred_lgbm
    oos = df[df["anio"].isin(ANIOS_WF)].copy()
    assert oos["y_hat"].notna().all(), "NaN en predicciones OOS!"
    oos["dec"] = asignar_deciles_sesion(oos["gid"].to_numpy(), oos["y_hat"].to_numpy(), min_n=20)
    oos["side"] = np.where(oos["dec"] == 10, 1.0, np.where(oos["dec"] == 1, -1.0, 0.0))

    # Serie diaria de cartera D10 - D1 (1 sesion)
    d10 = oos[oos["dec"] == 10].groupby("gid").agg(
        sesion=("sesion", "first"),
        anio=("anio", "first"),
        malo=("malo", "first"),
        a1=("A_y_d1", "mean"),
        rc1=("r_cub_d1", "mean"),
        rs1=("r_sim_d1", "mean"),
        yn=("y_noche", "mean"),
        rcn=("r_cub_noche", "mean"),
        ys=("y_ses_d1", "mean"),
        rcs=("r_cub_ses_d1", "mean"),
        a5=("A_y_d5", "mean"),
        rc5=("r_cub_d5", "mean"),
        a20=("A_y_d20", "mean"),
        rc20=("r_cub_d20", "mean"),
        n10=("y_d1", "size"),
    )
    d1 = oos[oos["dec"] == 1].groupby("gid").agg(
        a1=("A_y_d1", "mean"),
        rc1=("r_cub_d1", "mean"),
        rs1=("r_sim_d1", "mean"),
        yn=("y_noche", "mean"),
        rcn=("r_cub_noche", "mean"),
        ys=("y_ses_d1", "mean"),
        rcs=("r_cub_ses_d1", "mean"),
        a5=("A_y_d5", "mean"),
        rc5=("r_cub_d5", "mean"),
        a20=("A_y_d20", "mean"),
        rc20=("r_cub_d20", "mean"),
        n1=("y_d1", "size"),
    )
    com = d10.index.intersection(d1.index)
    dia = pd.DataFrame({
        "gid": com.to_numpy(dtype=np.int64),
        "sesion": d10.loc[com, "sesion"].to_numpy(),
        "anio": d10.loc[com, "anio"].to_numpy(),
        "malo": d10.loc[com, "malo"].to_numpy(),
        "pago_sig": 0.5 * (d10.loc[com, "a1"].to_numpy() - d1.loc[com, "a1"].to_numpy()),
        "pago_pb_cub": 0.5 * (d10.loc[com, "rc1"].to_numpy() - d1.loc[com, "rc1"].to_numpy()) * 1e4,
        "pago_pb_ls": 0.5 * (d10.loc[com, "rs1"].to_numpy() - d1.loc[com, "rs1"].to_numpy()) * 1e4,
        "eur_cub": CAPITAL_LADO * (d10.loc[com, "rc1"].to_numpy() - d1.loc[com, "rc1"].to_numpy()),
        "eur_ls": CAPITAL_LADO * (d10.loc[com, "rs1"].to_numpy() - d1.loc[com, "rs1"].to_numpy()),
        "noche_sig": 0.5 * (d10.loc[com, "yn"].to_numpy() - d1.loc[com, "yn"].to_numpy()),
        "noche_pb_cub": 0.5 * (d10.loc[com, "rcn"].to_numpy() - d1.loc[com, "rcn"].to_numpy()) * 1e4,
        "ses_sig": 0.5 * (d10.loc[com, "ys"].to_numpy() - d1.loc[com, "ys"].to_numpy()),
        "ses_pb_cub": 0.5 * (d10.loc[com, "rcs"].to_numpy() - d1.loc[com, "rcs"].to_numpy()) * 1e4,
        "sig_d5": 0.5 * (d10.loc[com, "a5"].to_numpy() - d1.loc[com, "a5"].to_numpy()),
        "pb_d5": 0.5 * (d10.loc[com, "rc5"].to_numpy() - d1.loc[com, "rc5"].to_numpy()) * 1e4,
        "sig_d20": 0.5 * (d10.loc[com, "a20"].to_numpy() - d1.loc[com, "a20"].to_numpy()),
        "pb_d20": 0.5 * (d10.loc[com, "rc20"].to_numpy() - d1.loc[com, "rc20"].to_numpy()) * 1e4,
        "n_plazas": d10.loc[com, "n10"].to_numpy() + d1.loc[com, "n1"].to_numpy(),
    })
    dia["sesion"] = pd.to_datetime(dia["sesion"])
    dia = dia.sort_values("sesion").reset_index(drop=True)

    # =========================================================================
    # 5.1 TABLA PRINCIPAL (1 SESION)
    # =========================================================================
    log.p("")
    log.p("### 1. Tabla principal — 1 sesión (`MOC D → MOC D+1`, `D10 − D1`, pago por apuesta)")
    log.p("")
    log.p("| tramo | sesiones | pago (`sigma_d`) | t (sesión) | bruto cubierto (pb) | t pb cub. | bruto L/S sin SPY (pb) | t pb L/S |")
    log.p("|---|---|---|---|---|---|---|---|")

    tramos = [
        ("**2022-2024 (lectura principal)**", dia["anio"] >= 2022),
        ("2018-2021", dia["anio"] < 2022),
        ("2018-2024 (todo OOS)", np.ones(len(dia), dtype=bool)),
        ("TRAMOS_MALOS (2018-2024)", dia["malo"]),
        ("resto (2018-2024)", ~dia["malo"]),
    ] + [(f"año {y}", dia["anio"] == y) for y in ANIOS_WF]

    res_tramos = {}
    for etq, m in tramos:
        s = dia[m]
        ms, ts, _, nses = media_t_agrupado(s["pago_sig"].to_numpy(), s["gid"].to_numpy())
        mpc, tpc, _, _ = media_t_agrupado(s["pago_pb_cub"].to_numpy(), s["gid"].to_numpy())
        mpl, tpl, _, _ = media_t_agrupado(s["pago_pb_ls"].to_numpy(), s["gid"].to_numpy())
        log.p(f"| {etq} | {nses} | {ms:+.4f} | {ts:.2f} | {mpc:+.2f} | {tpc:.2f} | {mpl:+.2f} | {tpl:.2f} |")
        res_tramos[etq] = {"sig": ms, "t": ts, "pb_cub": mpc, "t_pb_cub": tpc, "pb_ls": mpl, "nses": nses}

    # Verificacion de coincidencia con inferencia a nivel de apuesta D10 U D1
    ap22 = oos[(oos["anio"] >= 2022) & (oos["side"] != 0.0)]
    ap_all = oos[oos["side"] != 0.0]
    m_ap22, t_ap22, n_ap22, _ = media_t_agrupado((ap22["side"] * ap22["A_y_d1"]).to_numpy(), ap22["gid"].to_numpy())
    m_apall, t_apall, n_apall, _ = media_t_agrupado((ap_all["side"] * ap_all["A_y_d1"]).to_numpy(), ap_all["gid"].to_numpy())
    log.p("")
    log.p(f"*Verificación a nivel de apuesta (`D10 ∪ D1`, `ols_agrupado` por sesión)*: "
          f"2022-2024 (`n={n_ap22:,}`): `{m_ap22:+.4f} σ_d (t = {t_ap22:.2f})`; "
          f"2018-2024 (`n={n_apall:,}`): `{m_apall:+.4f} σ_d (t = {t_apall:.2f})`.")

    # =========================================================================
    # 5.2 DESCOMPOSICION NOCHE VS SESION DE D+1
    # =========================================================================
    log.p("")
    log.p("### 2. Descomposición Noche (`Close_D → Open_{D+1}`) vs Sesión de `D+1` (`Open_{D+1} → Close_{D+1}`)")
    log.p("")
    log.p("| tramo | componente | sesiones | pago (`sigma_d`) | t (sesión) | bruto cubierto (pb) | t pb cub. |")
    log.p("|---|---|---|---|---|---|---|")
    for etq_t, mask_t in [("2022-2024", dia["anio"] >= 2022), ("2018-2024", np.ones(len(dia), dtype=bool))]:
        s = dia[mask_t]
        for etq_c, cs, cp in [
            ("Noche (`Close_D → Open_{D+1}`)", "noche_sig", "noche_pb_cub"),
            ("Sesión `D+1` (`Open_{D+1} → Close_{D+1}`)", "ses_sig", "ses_pb_cub"),
            ("Total 1 sesión (`Close_D → Close_{D+1}`)", "pago_sig", "pago_pb_cub"),
        ]:
            ms, ts, _, nses = media_t_agrupado(s[cs].to_numpy(), s["gid"].to_numpy())
            mp, tp, _, _ = media_t_agrupado(s[cp].to_numpy(), s["gid"].to_numpy())
            log.p(f"| {etq_t} | {etq_c} | {nses} | {ms:+.4f} | {ts:.2f} | {mp:+.2f} | {tp:.2f} |")

    # =========================================================================
    # 5.3 CURVA DIARIA EN EUROS BRUTOS (150.000 EUR, 0 COMISIONES)
    # =========================================================================
    log.p("")
    log.p("### 3. Curva diaria en euros brutos (`150.000 €` = `75.000 €` largos D10 + `75.000 €` cortos D1, 0 comisiones)")
    log.p("")
    log.p("| tramo y cobertura | sesiones | media €/día | sd €/día | Sharpe anual | días < -1.000 € | días < -2.000 € | semanas < -4.000 € | peor día (€ y fecha) |")
    log.p("|---|---|---|---|---|---|---|---|---|")
    dia_idx = dia.set_index("sesion")
    for etq_t, mask_t in [
        ("2022-2024", dia_idx.index.year >= 2022),
        ("2018-2021", dia_idx.index.year < 2022),
        ("2018-2024", np.ones(len(dia_idx), dtype=bool)),
    ]:
        for etq_c, col_e in [("cubierto beta×SPY", "eur_cub"), ("sin SPY (L/S puro)", "eur_ls")]:
            st = stats_curva_diaria(dia_idx.loc[mask_t, col_e])
            log.p(
                f"| {etq_t} · {etq_c} | {st['n_dias']} | {st['media']:+.1f} | {st['sd']:.1f} | {st['sharpe']:+.2f} | "
                f"{st['n_m1']} ({st['pct_m1']:.2f}%) | {st['n_m2']} ({st['pct_m2']:.2f}%) | "
                f"{st['n_w4']}/{st['n_sem']} ({st['pct_w4']:.2f}%) | {st['peor']:+.0f} € ({st['peor_dt']}) |"
            )

    # =========================================================================
    # 5.4 HECHOS DE EJECUCION (CERO COMISIONES/HORQUILLA)
    # =========================================================================
    log.p("")
    log.p("### 4. Hechos de ejecución (cero comisiones ni horquilla restadas)")
    log.p("")
    net_22 = calcular_neteo_diario_1d(oos[oos["anio"] >= 2022], "dec")
    net_all = calcular_neteo_diario_1d(oos, "dec")
    log.p("| periodo | órdenes/día sin netear (media / mediana) | tamaño medio sin netear | órdenes/día neteadas (media / mediana) | reducción por neteo | tamaño medio neto | rotación diaria (un lado / bruto % capital) |")
    log.p("|---|---|---|---|---|---|---|")
    for etq_o, od in [("2022-2024", net_22), ("2018-2024", net_all)]:
        log.p(
            f"| {etq_o} | {od['ord_sin_media']:.1f} / {od['ord_sin_mediana']:.0f} | {od['tam_sin_eur']:.0f} € | "
            f"{od['ord_net_media']:.1f} / {od['ord_net_mediana']:.0f} | {od['reduccion_pct']:.1f}% | "
            f"{od['tam_net_eur']:.0f} € | {od['rot_un_lado_pct']:.1f}% / {od['rot_bruta_pct']:.1f}% |"
        )

    # =========================================================================
    # 5.5 CORTES DIAGNOSTICOS EN 2022-2024
    # =========================================================================
    log.p("")
    log.p("### 5. Cortes diagnósticos en `2022-2024`")
    oos22 = oos[oos["anio"] >= 2022].copy()

    # 5.5a Por tercil de liquidez (liquidez en D-1 dentro de cada sesion)
    log.p("")
    log.p("#### 5.1 Por tercil de liquidez (`liquidez` en `D-1`, dentro de cada sesión)")
    log.p("")
    log.p("| tercil de liquidez (2022-2024) | apuestas D10+D1 | pago apuesta `A_y_d1` (`t`) | pb cub. apuesta (`t`) | pago `D10 − D1` intra-tercil `sigma_d` (`t`) | pb cub. intra-tercil (`t`) |")
    log.p("|---|---|---|---|---|---|")
    rk_l = oos22.groupby("gid", sort=False)["liquidez"].rank(method="first", ascending=True).to_numpy()
    cnt_l = oos22.groupby("gid", sort=False)["liquidez"].transform("count").to_numpy()
    terc = np.zeros(len(oos22), dtype=np.int8)
    ok_l = np.isfinite(rk_l) & (cnt_l > 0)
    terc[ok_l] = np.clip(np.floor((rk_l[ok_l] - 1.0) * 3.0 / cnt_l[ok_l]).astype(np.int8) + 1, 1, 3)
    oos22["terc_liq"] = terc

    for tv, tname in [(1, "Bajo (T1)"), (2, "Medio (T2)"), (3, "Alto (T3)")]:
        sub_t = oos22[oos22["terc_liq"] == tv]
        ap_t = sub_t[sub_t["side"] != 0.0]
        m_ap, t_ap, n_ap, _ = media_t_agrupado((ap_t["side"] * ap_t["A_y_d1"]).to_numpy(), ap_t["gid"].to_numpy())
        p_ap, tp_ap, _, _ = media_t_agrupado((ap_t["side"] * ap_t["A_r_cub_pb"]).to_numpy(), ap_t["gid"].to_numpy())

        # D10 - D1 intra-tercil (deciles recalculados dentro del tercil cada dia, o bien D10∩T - D1∩T? Mostramos D10∩T - D1∩T y nota, igual que res_011)
        g10_t = sub_t[sub_t["dec"] == 10].groupby("gid").agg(y=("A_y_d1", "mean"), rc=("r_cub_d1", "mean"))
        g1_t = sub_t[sub_t["dec"] == 1].groupby("gid").agg(y=("A_y_d1", "mean"), rc=("r_cub_d1", "mean"))
        com_t = g10_t.index.intersection(g1_t.index)
        m_it, t_it, _, _ = media_t_agrupado(0.5 * (g10_t.loc[com_t, "y"] - g1_t.loc[com_t, "y"]).to_numpy(), com_t.to_numpy())
        p_it, tp_it, _, _ = media_t_agrupado(0.5 * (g10_t.loc[com_t, "rc"] - g1_t.loc[com_t, "rc"]).to_numpy() * 1e4, com_t.to_numpy())
        log.p(f"| {tname} | {n_ap:,} | {m_ap:+.4f} ({t_ap:.2f}) | {p_ap:+.2f} pb ({tp_ap:.2f}) | {m_it:+.4f} ({t_it:.2f}) | {p_it:+.2f} pb ({tp_it:.2f}) |")

    # 5.5b Por presencia de intradia (hora == 300 presente vs ausente) y fuente (AV vs Polygon)
    log.p("")
    log.p("#### 5.2 Por presencia de intradía (`hora == 300`) y por fuente (`AV` vs `Polygon`) en `2022-2024`")
    log.p("")
    log.p("| grupo (2022-2024) | filas totales | apuestas D10+D1 | pago apuesta `A_y_d1` (`t`) | pb cub. apuesta (`t`) | sesiones con D10 y D1 | `D10 − D1` intra-grupo `sigma_d` (`t`) |")
    log.p("|---|---|---|---|---|---|---|")
    grupos_intra = [
        ("Intradía presente (`hora == 300`)", oos22["tiene_intra"] == 1),
        ("Intradía ausente (solo diario)", oos22["tiene_intra"] == 0),
        ("  ↳ Fuente Alpha Vantage (`fuente=0`)", (oos22["tiene_intra"] == 1) & (oos22["fuente"] == 0)),
        ("  ↳ Fuente Polygon (`fuente=1`)", (oos22["tiene_intra"] == 1) & (oos22["fuente"] == 1)),
    ]
    for gname, gmask in grupos_intra:
        sub_g = oos22[gmask]
        ap_g = sub_g[sub_g["side"] != 0.0]
        m_ap, t_ap, n_ap, _ = media_t_agrupado((ap_g["side"] * ap_g["A_y_d1"]).to_numpy(), ap_g["gid"].to_numpy())
        p_ap, tp_ap, _, _ = media_t_agrupado((ap_g["side"] * ap_g["A_r_cub_pb"]).to_numpy(), ap_g["gid"].to_numpy())
        g10_g = sub_g[sub_g["dec"] == 10].groupby("gid")["A_y_d1"].mean()
        g1_g = sub_g[sub_g["dec"] == 1].groupby("gid")["A_y_d1"].mean()
        com_g = g10_g.index.intersection(g1_g.index)
        m_ig, t_ig, _, n_sg = media_t_agrupado(0.5 * (g10_g.loc[com_g] - g1_g.loc[com_g]).to_numpy(), com_g.to_numpy())
        fmt_ig = f"{m_ig:+.4f} ({t_ig:.2f})" if np.isfinite(m_ig) else "—"
        log.p(f"| {gname} | {len(sub_g):,} | {n_ap:,} | {m_ap:+.4f} ({t_ap:.2f}) | {p_ap:+.2f} pb ({tp_ap:.2f}) | {n_sg} | {fmt_ig} |")

    # 5.5c Tabla de los 10 deciles (D1..D10) + correlacion de Spearman
    log.p("")
    log.p("#### 5.3 Tabla de los 10 deciles (`D1..D10`) y correlación de Spearman")
    log.p("")
    log.p("| decil | 2022-2024 `A_y_d1` (`t`) | 2022-2024 pb cub. centrado | 2018-2024 `A_y_d1` (`t`) | 2018-2024 pb cub. centrado |")
    log.p("|---|---|---|---|---|")
    dec_means_22 = np.zeros(10, dtype=np.float64)
    dec_means_all = np.zeros(10, dtype=np.float64)
    for dk in range(1, 11):
        g22 = oos22[oos22["dec"] == dk].groupby("gid").agg(a=("A_y_d1", "mean"), pb=("A_r_cub_pb", "mean"))
        gall = oos[oos["dec"] == dk].groupby("gid").agg(a=("A_y_d1", "mean"), pb=("A_r_cub_pb", "mean"))
        m22, t22, _, _ = media_t_agrupado(g22["a"].to_numpy(), g22.index.to_numpy())
        p22, _, _, _ = media_t_agrupado(g22["pb"].to_numpy(), g22.index.to_numpy())
        ma, ta, _, _ = media_t_agrupado(gall["a"].to_numpy(), gall.index.to_numpy())
        pa, _, _, _ = media_t_agrupado(gall["pb"].to_numpy(), gall.index.to_numpy())
        dec_means_22[dk - 1] = m22
        dec_means_all[dk - 1] = ma
        log.p(f"| D{dk} | {m22:+.4f} ({t22:.2f}) | {p22:+.2f} pb | {ma:+.4f} ({ta:.2f}) | {pa:+.2f} pb |")

    rho_22 = spearman_10(dec_means_22)
    rho_all = spearman_10(dec_means_all)
    log.p("")
    log.p(f"- Correlación de Spearman de los 10 deciles (`D1..D10`): "
          f"**2022-2024: `{rho_22:+.3f}`** (`D10 = {dec_means_22[9]:+.4f}` vs `D1 = {dec_means_22[0]:+.4f}`); "
          f"**2018-2024: `{rho_all:+.3f}`** (`D10 = {dec_means_all[9]:+.4f}` vs `D1 = {dec_means_all[0]:+.4f}`).")

    # 5.5d Importancia top-15 de variables
    lg_mat = np.vstack([lgbm_gain[y] for y in ANIOS_WF])
    ls_mat = np.vstack([lgbm_split[y] for y in ANIOS_WF])
    bloque_map = {}
    for c in COLS_A:
        bloque_map[c] = "A (diaria)"
    for c in COLS_B:
        bloque_map[c] = "B (intradía)"
    for c in COLS_C:
        bloque_map[c] = "C (semejantes)"
    for c in COLS_D:
        bloque_map[c] = "D (régimen)"

    imp_df = pd.DataFrame({
        "var": COLS_X_ALL,
        "bloque": [bloque_map[c] for c in COLS_X_ALL],
        "gain_pct": lg_mat.mean(axis=0),
        "split_pct": ls_mat.mean(axis=0),
        "gain_2024_pct": lgbm_gain[2024],
        "split_2024_pct": lgbm_split[2024],
    }).sort_values("gain_pct", ascending=False).reset_index(drop=True)

    log.p("")
    log.p("#### 5.4 Importancia top-15 de variables (ganancia % y splits % medios 2018-2024 y en 2024)")
    log.p("")
    log.p("| # | variable | bloque | ganancia media 18-24 (%) | splits medios 18-24 (%) | ganancia 2024 (%) | splits 2024 (%) |")
    log.p("|---|---|---|---|---|---|---|")
    for idx_i, row in imp_df.head(15).iterrows():
        log.p(
            f"| {idx_i+1} | `{row['var']}` | {row['bloque']} | {row['gain_pct']:.2f}% | "
            f"{row['split_pct']:.2f}% | {row['gain_2024_pct']:.2f}% | {row['split_2024_pct']:.2f}% |"
        )
    # Resumen de ganancia por bloque
    bl_sum = imp_df.groupby("bloque")[["gain_pct", "gain_2024_pct"]].sum()
    log.p("")
    log.p("Ganancia acumulada por bloque (media 18-24 / 2024): " + " · ".join(
        f"**{b}**: {bl_sum.loc[b, 'gain_pct']:.1f}% / {bl_sum.loc[b, 'gain_2024_pct']:.1f}%"
        for b in ["A (diaria)", "B (intradía)", "C (semejantes)", "D (régimen)"]
    ) + ".")

    # =========================================================================
    # 5.6 LECTURA DESCRIPTIVA A 5 Y 20 SESIONES (0 MODELOS NUEVOS, 0 PLAZAS)
    # =========================================================================
    log.p("")
    log.p("### 6. Lectura descriptiva a 5 y 20 sesiones (mismas predicciones OOS de LightGBM, 0 modelos nuevos, 0 plazas)")
    log.p("")
    log.p("#### 6.1 Pago `D10 − D1` sobre `A_y_d5` y `A_y_d20` con `t` agrupado sin solape (semanal para 5d, mensual para 20d)")
    log.p("")
    log.p("| horizonte y agrupación | periodo | sesiones válidas | grupos (sem/mes) | pago (`sigma_h`) | t (sin solape) | bruto cubierto (pb) | t pb cub. (sin solape) |")
    log.p("|---|---|---|---|---|---|---|---|")

    dia["semana_id"] = dia["sesion"].dt.to_period("W").astype("int64")
    dia["mes_id"] = dia["sesion"].dt.to_period("M").astype("int64")

    for h_label, cs, cp, gcol in [
        ("5 sesiones (`MOC D → MOC D+5`, agrupado por semana natural)", "sig_d5", "pb_d5", "semana_id"),
        ("20 sesiones (`MOC D → MOC D+20`, agrupado por mes natural)", "sig_d20", "pb_d20", "mes_id"),
    ]:
        for etq_p, mask_p in [("2022-2024", dia["anio"] >= 2022), ("2018-2024", np.ones(len(dia), dtype=bool))]:
            s = dia[mask_p]
            ms, ts, n_ok, n_grp = media_t_agrupado(s[cs].to_numpy(), s[gcol].to_numpy())
            mp, tp, _, _ = media_t_agrupado(s[cp].to_numpy(), s[gcol].to_numpy())
            log.p(f"| {h_label} | {etq_p} | {n_ok} | {n_grp} | {ms:+.4f} | {ts:.2f} | {mp:+.2f} | {tp:.2f} |")

    # 6.2 Libro escalonado real sin solape (1/5 y 1/20 del capital rotado cada dia, 150.000 EUR totales)
    log.p("")
    log.p("#### 6.2 Libro escalonado real sin solape (`150.000 €` totales, cubierto `beta × SPY`, 0 comisiones)")
    log.p("")
    log.p("| libro escalonado | periodo | sesiones | media €/día | sd €/día | Sharpe anual | t diario (sin solape) | días < -2.000 € | peor día (€ y fecha) | órdenes/día neteadas |")
    log.p("|---|---|---|---|---|---|---|---|---|---|")

    C_df = pd.DataFrame(c_dict, index=spy_cal)
    B_df = pd.DataFrame(b_dict, index=spy_cal)

    for H in (5, 20):
        s_cub, s_ls, s_ord = simular_libro_escalonado(oos, "dec", H, spy_cal, C_df, B_df, spy_c)
        # Evaluar tras H dias de arranque en 2018 para que el libro tenga 100% del capital invertido
        s_cub_full = s_cub.iloc[H:]
        s_ord_full = s_ord.iloc[H:]
        for etq_p, mask_p in [
            ("2022-2024", s_cub_full.index.year >= 2022),
            ("2018-2024 (tras arranque)", np.ones(len(s_cub_full), dtype=bool)),
        ]:
            sc_p = s_cub_full.loc[mask_p]
            so_p = s_ord_full.loc[mask_p]
            st = stats_curva_diaria(sc_p)
            gids_p = np.arange(len(sc_p), dtype=np.int64)
            _, t_d, _, _ = media_t_agrupado(sc_p.to_numpy(), gids_p)
            log.p(
                f"| 1/{H} diario mantenido {H} sesiones | {etq_p} | {st['n_dias']} | "
                f"{st['media']:+.1f} | {st['sd']:.1f} | {st['sharpe']:+.2f} | {t_d:.2f} | "
                f"{st['n_m2']} ({st['pct_m2']:.2f}%) | {st['peor']:+.0f} € ({st['peor_dt']}) | {so_p.mean():.1f} |"
            )

    # =========================================================================
    # 6. REGLA DE DECISION PREREGISTRADA (§6)
    # =========================================================================
    princ = res_tramos["**2022-2024 (lectura principal)**"]
    pay_22 = princ["sig"]
    t_22 = princ["t"]
    pb_22 = princ["pb_cub"]
    pay_23 = res_tramos["año 2023"]["sig"]
    pay_24 = res_tramos["año 2024"]["sig"]
    monot = bool(np.isfinite(rho_22) and (dec_means_22[9] > dec_means_22[0]) and (rho_22 > 0.0))

    muere_mag = not (np.isfinite(pay_22) and pay_22 >= 0.0400)
    muere_t = not (np.isfinite(t_22) and t_22 >= LISTON_CRITICO)
    muere = muere_mag or muere_t

    pasa_c1 = bool(np.isfinite(pay_22) and pay_22 >= 0.0750)
    pasa_c2 = bool(np.isfinite(t_22) and t_22 >= LISTON_CRITICO)
    pasa_c3 = bool(np.isfinite(pay_23) and pay_23 > 0.0 and np.isfinite(pay_24) and pay_24 > 0.0)
    pasa_c4 = monot

    if muere:
        veredicto = "MUERE"
        motivo = []
        if muere_mag:
            motivo.append(f"magnitud {pay_22:+.4f} < +0.0400 sigma_d")
        if muere_t:
            motivo.append(f"t {t_22:.2f} < {LISTON_CRITICO:.2f}")
        veredicto_det = f"MUERE ({'; '.join(motivo)})"
    elif pasa_c1 and pasa_c2 and pasa_c3 and pasa_c4:
        veredicto = "PASA"
        veredicto_det = "PASA (entra a falsación y al libro (b))"
    else:
        veredicto = "ZONA GRIS"
        razones = []
        if not pasa_c1:
            razones.append(f"magnitud en [+0.0400, +0.0750): {pay_22:+.4f}")
        if not pasa_c3:
            razones.append(f"2023={pay_23:+.4f}, 2024={pay_24:+.4f}")
        if not pasa_c4:
            razones.append(f"monotonía Spearman={rho_22:+.3f}")
        veredicto_det = f"ZONA GRIS ({'; '.join(razones)}; decide el crítico)"

    log.p("")
    log.p("---")
    log.p("")
    log.p(f"## Veredicto de la Prueba n.º 11 (regla preregistrada §6; listón `|t| = {LISTON_CRITICO:.2f}`, `motor.listón(11) = {listón(N_PRUEBA):.2f}`)")
    log.p("")
    log.p("| condición (lectura principal 2022-2024, 1 sesión) | resultado | estado |")
    log.p("|---|---|---|")
    log.p(f"| Muerte 1: `pago_sig < +0,0400 σ_d` | `{pay_22:+.4f} σ_d` (`{pb_22:+.2f} pb` cub.) | {'**MUERE**' if muere_mag else 'no muere'} |")
    log.p(f"| Muerte 2: `t < {LISTON_CRITICO:.2f}` | `t = {t_22:.2f}` | {'**MUERE**' if muere_t else 'no muere'} |")
    log.p(f"| Pase 1: `pago_sig >= +0,0750 σ_d` | `{pay_22:+.4f} σ_d` | {'sí' if pasa_c1 else 'no'} |")
    log.p(f"| Pase 2: `t >= {LISTON_CRITICO:.2f}` | `t = {t_22:.2f}` | {'sí' if pasa_c2 else 'no'} |")
    log.p(f"| Pase 3: positivo en `2023` y `2024` por separado | `2023: {pay_23:+.4f} σ_d`; `2024: {pay_24:+.4f} σ_d` | {'sí' if pasa_c3 else 'no'} |")
    log.p(f"| Pase 4: perfil monótono (`D10 > D1` y Spearman `> 0`) | `D10={dec_means_22[9]:+.4f}`, `D1={dec_means_22[0]:+.4f}`, Spearman=`{rho_22:+.3f}` | {'sí' if pasa_c4 else 'no'} |")
    log.p("")
    log.p(f"**Veredicto final Prueba n.º 11: {veredicto_det}**")
    log.p("")
    log.p(f"Tiempo total de ejecución: **{time.time() - t0:.1f} s**")
    log.save()
    print(f"Salida literal guardada en {SALIDA_MD}", flush=True)


if __name__ == "__main__":
    main()
