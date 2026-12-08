"""028 — Control de linea base (§0) + Cuatro piezas OHLCV (Bloques 1-4, Pruebas n.º 11-14).

Implementa al pie de la letra `ENCARGO — Lo que hay que agotar ANTES de pedir un euro`:
  - §0.1 Control de linea base sobre `026_tabla_intradia_v2.parquet` (sin tocar el fichero en disco)
         con `hueco_noche` arreglado desde `daily.parquet` limpio.
  - §0.2 Puerta de calibracion sobre `028_tabla_intradia_ampliada.parquet` (semilla 0, aborta si |t| >= 2,00).
  - Bloque 1 (Prueba n.º 11, liston |t| = 2,19): universo ampliado + 5 quintiles causales de liquidez
         (Q1..Q5) + corte top-400 vs #401+, con/sin Close_{D-1} >= 5$, 2022 vs 2023-2024 vs 2024,
         AV vs Polygon, latencia +1 min, Abdi-Ranaldo y ordenes neteadas.
  - Bloque 2 (Prueba n.º 12, liston |t| = 2,23): LightGBM por grupo en 3 cortes causales:
         (1) quintiles de liquidez Q1..Q5, (2) clusters jerarquicos de correlacion K=5 por fold
         (min 40 tickers, 250 sesiones pre-embargo), (3) hora de decision (10:30..14:30).
         min_child_samples escalado proporcionalmente (piso 500, fallback < 50k filas).
         Comparacion pareada dia a dia contra el modelo unico (crudo y estandarizado en grupo,
         universo ampliado y top-400).
  - Bloque 4 (Prueba n.º 14, liston |t| = 2,30): mismo pronostico `pred_lgbm` (hora==300 y media del dia)
         aguantado 1, 5 y 20 sesiones integramente en `daily.parquet` ajustado (MOC D -> MOC D+h),
         desglose Noche vs Dia en h=1, libro diario de tramos solapados (sin solape diario, 150k EUR)
         y retorno por apuesta con t Newey-West HAC (L=h) + control semanal/mensual.
  - Bloque 3 (Prueba n.º 13, liston |t| = 2,26): cartera combinada bajo tope estricto de 150.000 EUR.
         Seleccion estrictamente causal de patas positivas en 2018-2021 entre 7 candidatas
         (pred_lgbm, pred_ridge, -z_menos_sem, mv_1+mv_2_5, -res_ayer_menos_sem, mejor Bloque 2,
         mejor Bloque 4). Matriz de correlaciones dia a dia, pesos 1/K e inverso-volatilidad causal
         (60 sesiones .shift(1), piso 20), en (A) cartera con neteo real de posiciones y (B) meta-ranking.

NO modifica `criba/motor.py`, `criba/correr.py` ni `026_tabla_intradia_v2.parquet`.
NO abre ninguna fecha > 2024-05-31.

Uso:
    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/028_cuatro_piezas.py
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial.distance import squareform
from sklearn.linear_model import Ridge

warnings.filterwarnings("ignore", category=UserWarning)

sys.path.insert(0, "/opt/lab")
from criba.motor import TRAMOS_MALOS, listón, ols_agrupado  # noqa: E402

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
TABLA_026 = "/opt/lab/bitacora/contrastes/026_tabla_intradia_v2.parquet"
TABLA_028 = "/opt/lab/bitacora/contrastes/028_tabla_intradia_ampliada.parquet"
AUD_028 = "/opt/lab/bitacora/contrastes/028_auditoria_tabla.json"
SALIDA_MD = "/opt/lab/bitacora/contrastes/028_cuatro_piezas.salida.md"
SALIDA_JSON = "/opt/lab/bitacora/contrastes/028_resultados.json"

DESDE = pd.Timestamp("2016-06-01")
HASTA = pd.Timestamp("2024-05-31")
AAPL_SPLIT = pd.Timestamp("2020-08-31")
KDP_DIV = pd.Timestamp("2018-07-10")
KDP_FAC = 1.0 - 103.75 / 123.66

CAPITAL_TOTAL = 150000.0
CAPITAL_LADO = 75000.0
ANIOS_WF = (2018, 2019, 2020, 2021, 2022, 2023, 2024)
EMBARGO_SESIONES = 5
HORAS = (60, 120, 180, 240, 300)

LISTON_11 = float(round(listón(11), 2))  # 2.19
LISTON_12 = float(round(listón(12), 2))  # 2.23
LISTON_13 = float(round(listón(13), 2))  # 2.26
LISTON_14 = float(round(listón(14), 2))  # 2.30

FUERA_17 = {
    "TIE", "BMC", "CBE", "CFC", "GLK", "PTV", "RX", "COL", "MHS",
    "EP", "MI", "SLE", "STI", "LIFE", "GRN", "BBBY", "BNY",
}
FUERA_EXTRA = {"USL", "HAR", "TEG", "EMC"}
FUERA = FUERA_17 | FUERA_EXTRA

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


class Log:
    def __init__(self, path: str):
        self.path = path
        self.lines: list[str] = []

    def p(self, s: str = ""):
        print(s, flush=True)
        self.lines.append(s)

    def save(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("
".join(self.lines) + "
")


# =============================================================================
# UTILIDADES ESTADISTICAS Y DE CARTERA
# =============================================================================

def leer_diario_limpio(t: str) -> pd.DataFrame:
    d = pd.read_parquet(f"{R}/{t}/daily.parquet")
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    d.index = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
    d = d[d.index <= HASTA].copy()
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
    if len(y) < 10:
        return np.nan, np.nan, int(len(y)), int(len(np.unique(g))) if len(y) else 0
    X = np.ones((len(y), 1), dtype=np.float64)
    b, se = ols_agrupado(X, y, g)
    m = float(b[0])
    s = float(se[0])
    t = m / s if (np.isfinite(s) and s > 0) else np.nan
    return m, t, int(len(y)), int(len(np.unique(g)))


def t_diario_simple(vals: np.ndarray):
    ok = np.isfinite(vals)
    v = vals[ok].astype(np.float64)
    n = len(v)
    if n < 5:
        return np.nan, np.nan, n
    m = float(v.mean())
    sd = float(v.std(ddof=1))
    t = m / (sd / np.sqrt(n)) if (np.isfinite(sd) and sd > 0) else np.nan
    return m, t, n


def newey_west_t(vals: np.ndarray, lag: int):
    """Media y t Newey-West (HAC, nucleo Bartlett, retardo L=lag) con ajuste muestral T/(T-1)."""
    ok = np.isfinite(vals)
    x = vals[ok].astype(np.float64)
    T = len(x)
    if T < max(10, lag + 2):
        return np.nan, np.nan, T
    mu = float(x.mean())
    e = x - mu
    g0 = float(np.dot(e, e)) / T
    lrv = g0
    for k in range(1, lag + 1):
        w = 1.0 - k / (lag + 1.0)
        gk = float(np.dot(e[k:], e[:-k])) / T
        lrv += 2.0 * w * gk
    if not np.isfinite(lrv) or lrv <= 0:
        return mu, np.nan, T
    se = np.sqrt(lrv / (T - 1.0))
    return mu, float(mu / se), T


def asignar_deciles_grupo(grupo: np.ndarray, score: np.ndarray, min_n: int = 20) -> np.ndarray:
    """Asigna deciles 1..10 dentro de cada grupo; 0 si NaN o grupo < min_n."""
    out = np.zeros(len(score), dtype=np.int8)
    ok = np.isfinite(score)
    if not ok.any():
        return out
    sub = pd.DataFrame({"g": grupo[ok], "s": score[ok], "i": np.flatnonzero(ok)})
    rk = sub.groupby("g")["s"].rank(method="first", ascending=True).to_numpy()
    cnt = sub.groupby("g")["s"].transform("count").to_numpy()
    m = cnt >= min_n
    dec = np.floor((rk[m] - 1.0) * 10.0 / cnt[m]).astype(np.int8) + 1
    dec = np.clip(dec, 1, 10)
    out[sub["i"].to_numpy()[m]] = dec
    return out


def asignar_quintiles_liq(gsh: np.ndarray, liq: np.ndarray) -> np.ndarray:
    """Quintiles 1 (menos liquido) .. 5 (mas liquido) dentro de cada (sesion, hora)."""
    out = np.zeros(len(liq), dtype=np.int8)
    ok = np.isfinite(liq)
    if not ok.any():
        return out
    sub = pd.DataFrame({"g": gsh[ok], "l": liq[ok], "i": np.flatnonzero(ok)})
    rk = sub.groupby("g")["l"].rank(method="first", ascending=True).to_numpy()
    cnt = sub.groupby("g")["l"].transform("count").to_numpy()
    q = np.clip(np.floor((rk - 1.0) * 5.0 / cnt).astype(np.int8) + 1, 1, 5)
    out[sub["i"].to_numpy()] = q
    return out


def transformar_rangos_sh(df: pd.DataFrame, cols: list[str]) -> np.ndarray:
    """Dentro de cada (sesion, hora), rango percentil centrado en [-0.5, +0.5], NaN -> 0.0."""
    X = np.empty((len(df), len(cols)), dtype=np.float64)
    gsh = df["gsh"]
    for j, c in enumerate(cols):
        s = df[c]
        rk = s.groupby(gsh).rank(method="average", na_option="keep")
        cnt = s.groupby(gsh).transform("count")
        X[:, j] = ((rk - 0.5) / cnt - 0.5).fillna(0.0).to_numpy(dtype=np.float64)
    return X


def estandarizar_rango_grupo(gsh: np.ndarray, grp: np.ndarray, score: np.ndarray) -> np.ndarray:
    """Rango percentil centrado en [-0.5, +0.5] dentro de cada (gsh, grp)."""
    out = np.full(len(score), np.nan, dtype=np.float64)
    ok = np.isfinite(score) & (grp >= 0)
    if not ok.any():
        return out
    key = gsh[ok].astype(np.int64) * 100 + grp[ok].astype(np.int64)
    sub = pd.DataFrame({"k": key, "s": score[ok], "i": np.flatnonzero(ok)})
    rk = sub.groupby("k")["s"].rank(method="average").to_numpy()
    cnt = sub.groupby("k")["s"].transform("count").to_numpy()
    out[sub["i"].to_numpy()] = (rk - 0.5) / cnt - 0.5
    return out


def preparar_df_intradia(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["sesion"] = pd.to_datetime(df["sesion"])
    assert df["sesion"].max() <= HASTA, f"Fuga de fecha > {HASTA.date()}!"
    df = df.sort_values(["sesion", "hora", "ticker"], kind="mergesort").reset_index(drop=True)
    df["gid"] = df["sesion"].values.astype("datetime64[D]").astype(np.int64)
    df["gsh"] = df["gid"] * 1000 + df["hora"].astype(np.int64)
    df["anio"] = df["sesion"].dt.year
    malo = np.zeros(len(df), dtype=bool)
    for a, b in TRAMOS_MALOS:
        malo |= (df["sesion"] >= a).to_numpy() & (df["sesion"] <= b).to_numpy()
    df["malo"] = malo

    df["A_y_s60"] = df["y_s60"] - df.groupby("gsh")["y_s60"].transform("mean")
    r_acc_60 = np.expm1(df["yb_s60"].to_numpy() * df["sig_h"].to_numpy())
    r_spy_60 = np.expm1(df["rs_s60"].to_numpy())
    df["r_acc_pb_s60"] = r_acc_60 * 1e4
    df["r_res_pb_s60"] = (r_acc_60 - df["beta"].to_numpy() * r_spy_60) * 1e4
    df["A_r_res_pb"] = df["r_res_pb_s60"] - df.groupby("gsh")["r_res_pb_s60"].transform("mean")
    df["r_res_pb_y2"] = df["y2_s60"] * df["sig_h"] * 1e4
    return df


def evaluar_sh_desde_deciles(df: pd.DataFrame, dec: np.ndarray) -> pd.DataFrame:
    """Construye tabla por sesion-hora (gsh) de D10 - D1 en sigmas, pb y EUR (150k EUR/hora)."""
    sub = df[["gsh", "gid", "sesion", "hora", "anio", "malo",
              "y_s60", "y2_s60", "r_res_pb_s60", "r_acc_pb_s60", "r_res_pb_y2"]].copy()
    sub["dec"] = dec
    d10 = sub[sub["dec"] == 10].groupby("gsh").agg(
        y60=("y_s60", "mean"), y2=("y2_s60", "mean"),
        pb_res=("r_res_pb_s60", "mean"), pb_ls=("r_acc_pb_s60", "mean"),
        pb_y2=("r_res_pb_y2", "mean"),
        gid=("gid", "first"), sesion=("sesion", "first"), hora=("hora", "first"),
        anio=("anio", "first"), malo=("malo", "first"), n10=("y_s60", "size"),
    )
    d1 = sub[sub["dec"] == 1].groupby("gsh").agg(
        y60=("y_s60", "mean"), y2=("y2_s60", "mean"),
        pb_res=("r_res_pb_s60", "mean"), pb_ls=("r_acc_pb_s60", "mean"),
        pb_y2=("r_res_pb_y2", "mean"), n1=("y_s60", "size"),
    )
    com = d10.index.intersection(d1.index)
    sh = pd.DataFrame({
        "gid": d10.loc[com, "gid"],
        "sesion": d10.loc[com, "sesion"],
        "hora": d10.loc[com, "hora"],
        "anio": d10.loc[com, "anio"],
        "malo": d10.loc[com, "malo"],
        "sig60": (d10.loc[com, "y60"] - d1.loc[com, "y60"]) / 2.0,
        "sig_y2": (d10.loc[com, "y2"] - d1.loc[com, "y2"]) / 2.0,
        "pb_res": (d10.loc[com, "pb_res"] - d1.loc[com, "pb_res"]) / 2.0,
        "pb_ls": (d10.loc[com, "pb_ls"] - d1.loc[com, "pb_ls"]) / 2.0,
        "pb_y2": (d10.loc[com, "pb_y2"] - d1.loc[com, "pb_y2"]) / 2.0,
        "n_plazas": d10.loc[com, "n10"] + d1.loc[com, "n1"],
    })
    sh["eur_res"] = CAPITAL_TOTAL * (sh["pb_res"] / 1e4)
    sh["eur_ls"] = CAPITAL_TOTAL * (sh["pb_ls"] / 1e4)
    return sh


def calcular_ordenes_neteadas(sub_df: pd.DataFrame, dec: np.ndarray, capital_hora: float = CAPITAL_TOTAL):
    """Calcula ordenes/dia sin netear y neteadas entre horas consecutivas para un D10-D1."""
    m = (dec == 1) | (dec == 10)
    if not m.any():
        return {"ord_sin": np.nan, "tam_sin": np.nan, "ord_net": np.nan, "tam_net": np.nan, "red_pct": np.nan}
    sub = sub_df.loc[m, ["gid", "hora", "ticker"]].copy()
    sub["side"] = np.where(dec[m] == 10, 1.0, -1.0)
    n_lado = sub.groupby(["gid", "hora", "side"]).size().to_dict()
    cap_lado = capital_hora / 2.0

    ord_sin, ord_net, eur_sin, eur_net = [], [], [], []
    for gid, dg in sub.groupby("gid", sort=True):
        horas = sorted(dg["hora"].unique())
        pos_h = {}
        r_ord, r_eur = 0, 0.0
        for h in horas:
            dh = dg[dg["hora"] == h]
            pos = {}
            for tk, sd in zip(dh["ticker"].to_numpy(), dh["side"].to_numpy()):
                ns = n_lado[(gid, h, float(sd))]
                pos[tk] = float(sd) * (cap_lado / ns)
            pos_h[h] = pos
            r_ord += 2 * len(pos)
            r_eur += 2.0 * sum(abs(v) for v in pos.values())

        n_ord, n_eur = 0, 0.0
        prev_h = None
        prev_pos: dict[str, float] = {}
        for h in horas:
            curr = pos_h[h]
            if prev_h is None:
                n_ord += len(curr)
                n_eur += sum(abs(v) for v in curr.values())
            elif h == prev_h + 60:
                for tk in set(prev_pos.keys()) | set(curr.keys()):
                    diff = curr.get(tk, 0.0) - prev_pos.get(tk, 0.0)
                    if abs(diff) > 1e-4:
                        n_ord += 1
                        n_eur += abs(diff)
            else:
                n_ord += len(prev_pos) + len(curr)
                n_eur += sum(abs(v) for v in prev_pos.values()) + sum(abs(v) for v in curr.values())
            prev_h, prev_pos = h, curr
        n_ord += len(prev_pos)
        n_eur += sum(abs(v) for v in prev_pos.values())

        ord_sin.append(r_ord)
        ord_net.append(n_ord)
        eur_sin.append(r_eur)
        eur_net.append(n_eur)

    os_a = np.array(ord_sin, dtype=np.float64)
    on_a = np.array(ord_net, dtype=np.float64)
    es_a = np.array(eur_sin, dtype=np.float64)
    en_a = np.array(eur_net, dtype=np.float64)
    return {
        "ord_sin": float(os_a.mean()),
        "tam_sin": float(es_a.sum() / os_a.sum()) if os_a.sum() > 0 else np.nan,
        "ord_net": float(on_a.mean()),
        "tam_net": float(en_a.sum() / on_a.sum()) if on_a.sum() > 0 else np.nan,
        "red_pct": float((1.0 - on_a.sum() / os_a.sum()) * 100.0) if os_a.sum() > 0 else np.nan,
    }


def curva_stats_completa(ser_dia: pd.Series) -> dict:
    s = ser_dia.dropna().copy()
    s.index = pd.DatetimeIndex(s.index)
    q = s.to_numpy(dtype=np.float64)
    n = len(q)
    if n < 5:
        return {"n_dias": n, "media": np.nan, "sd": np.nan, "sharpe": np.nan, "t": np.nan,
                "n_m1": 0, "pct_m1": np.nan, "n_m2": 0, "peor": np.nan, "peor_dt": "—",
                "n_sem": 0, "n_sem_m4": 0, "pct_sem_m4": np.nan, "peor_sem": np.nan, "peor_sem_dt": "—"}
    mean = float(q.mean())
    sd = float(q.std(ddof=1))
    sharpe = (mean / sd * np.sqrt(252.0)) if sd > 0 else np.nan
    tval = (mean / (sd / np.sqrt(n))) if sd > 0 else np.nan
    n_m1 = int((q < -1000.0).sum())
    n_m2 = int((q < -2000.0).sum())
    imin = int(np.argmin(q))
    sem = s.resample("W-FRI").sum()
    sem = sem[s.resample("W-FRI").count() > 0]
    sq = sem.to_numpy(dtype=np.float64)
    n_sm4 = int((sq < -4000.0).sum())
    ismin = int(np.argmin(sq))
    return {
        "n_dias": n,
        "media": mean,
        "sd": sd,
        "sharpe": sharpe,
        "t": tval,
        "n_m1": n_m1,
        "pct_m1": n_m1 / n * 100.0,
        "n_m2": n_m2,
        "peor": float(q[imin]),
        "peor_dt": str(s.index[imin].date()),
        "n_sem": len(sq),
        "n_sem_m4": n_sm4,
        "pct_sem_m4": n_sm4 / len(sq) * 100.0 if len(sq) else np.nan,
        "peor_sem": float(sq[ismin]),
        "peor_sem_dt": str(sem.index[ismin].date()),
    }


def make_lgbm(min_child_samples: int = 5000) -> LGBMRegressor:
    return LGBMRegressor(
        num_leaves=31,
        learning_rate=0.05,
        n_estimators=300,
        min_child_samples=int(min_child_samples),
        subsample=0.5,
        subsample_freq=1,
        colsample_bytree=0.8,
        random_state=0,
        n_jobs=-1,
        verbose=-1,
    )


# =============================================================================
# §0.1 CONTROL DE LINEA BASE SOBRE 026 CON HUECO_NOCHE ARREGLADO
# =============================================================================

def correr_control_026(log: Log) -> dict:
    t0 = time.time()
    log.p("## §0.1 Control de línea base sobre `026_tabla_intradia_v2.parquet` (con `hueco_noche` arreglado)")
    log.p("")
    df26 = pd.read_parquet(TABLA_026)
    df26 = preparar_df_intradia(df26)

    # Construir hueco_noche limpio desde daily.parquet sin modificar 026 en disco
    tickers26 = sorted(df26["ticker"].unique())
    hueco_map = {}
    for tk in tickers26:
        d = leer_diario_limpio(tk)
        o_d = d["Open"].astype(float)
        c_p = d["Close"].astype(float).shift(1)
        with np.errstate(divide="ignore", invalid="ignore"):
            h = np.where((o_d > 0) & (c_p > 0), np.log(o_d / c_p), np.nan)
        for dt, val in zip(d.index, h):
            if np.isfinite(val):
                hueco_map[(tk, dt)] = float(val)

    old_h = df26["hueco_noche"].to_numpy(dtype=np.float64)
    new_h = np.array(
        [hueco_map.get((tk, dt), np.nan) for tk, dt in zip(df26["ticker"], df26["sesion"])],
        dtype=np.float64,
    )
    diff = np.abs(old_h - new_h)
    corrupt = np.isfinite(old_h) & np.isfinite(new_h) & (diff > 0.05)
    m22 = (df26["anio"] >= 2022).to_numpy()
    n_corr_tot = int(corrupt.sum())
    n_corr_22 = int((corrupt & m22).sum())
    tk_corr = int(df26.loc[corrupt, "ticker"].nunique())
    max_diff = float(np.nanmax(diff))

    log.p(f"- Filas en `026` con `|hueco_viejo − hueco_limpio| > 0,05`: **{n_corr_tot:,}** ({n_corr_tot/len(df26)*100:.2f}%) en **{tk_corr}** acciones; en 2022-2024: **{n_corr_22:,}** ({n_corr_22/m22.sum()*100:.2f}%); máx `|Δ|`: `{max_diff:.3f}`.")

    df26["hueco_noche"] = new_h
    X_mat = transformar_rangos_sh(df26, COLS_30)
    y_all = df26["A_y_s60"].to_numpy(dtype=np.float64)
    pred = np.full(len(df26), np.nan, dtype=np.float64)
    gain_h = []

    for Y in ANIOS_WF:
        tr_dates = sorted(df26.loc[df26["anio"] < Y, "sesion"].unique())
        valid_tr = set(tr_dates[:-EMBARGO_SESIONES])
        m_tr = df26["sesion"].isin(valid_tr).to_numpy()
        m_te = (df26["anio"] == Y).to_numpy()
        mdl = make_lgbm(5000)
        mdl.fit(X_mat[m_tr], y_all[m_tr])
        pred[m_te] = mdl.predict(X_mat[m_te])
        g = mdl.booster_.feature_importance(importance_type="gain").astype(np.float64)
        gain_h.append(float(g[COLS_30.index("hueco_noche")] / g.sum() * 100.0) if g.sum() > 0 else 0.0)

    df26["pred"] = pred
    oos = df26[df26["anio"].isin(ANIOS_WF)].copy()
    dec = asignar_deciles_grupo(oos["gsh"].to_numpy(), oos["pred"].to_numpy(), min_n=20)
    oos["dec"] = dec
    oos["side"] = np.where(dec == 10, 1.0, np.where(dec == 1, -1.0, 0.0))
    sh = evaluar_sh_desde_deciles(oos, dec)
    sh22 = sh[sh["anio"] >= 2022]

    ms22, ts22, _, nses22 = media_t_agrupado(sh22["sig60"].to_numpy(), sh22["gid"].to_numpy())
    mp22, tp22, _, _ = media_t_agrupado(sh22["pb_res"].to_numpy(), sh22["gid"].to_numpy())
    dia22 = sh22.groupby("sesion")["eur_res"].sum().reindex(sorted(oos.loc[oos["anio"] >= 2022, "sesion"].unique()), fill_value=0.0)
    eur22 = float(dia22.mean())

    # Tercil bajo T1 de 2022-2024 exacto como en 026_paso0_y_modelos.py
    oos22 = oos[oos["anio"] >= 2022].copy()
    rk_l = oos22.groupby("gsh")["liq"].rank(method="first", ascending=True).to_numpy()
    cnt_l = oos22.groupby("gsh")["liq"].transform("count").to_numpy()
    terc = np.zeros(len(oos22), dtype=np.int8)
    ok_l = np.isfinite(rk_l) & (cnt_l > 0)
    terc[ok_l] = np.clip(np.floor((rk_l[ok_l] - 1.0) * 3.0 / cnt_l[ok_l]).astype(np.int8) + 1, 1, 3)
    oos22["terc"] = terc

    sub_t1 = oos22[oos22["terc"] == 1]
    ap_t1 = sub_t1[sub_t1["side"] != 0.0]
    t1_sig_ap, t1_t_ap, n_t1_ap, _ = media_t_agrupado((ap_t1["side"] * ap_t1["A_y_s60"]).to_numpy(), ap_t1["gid"].to_numpy())
    t1_pb_ap, t1_tpb_ap, _, _ = media_t_agrupado((ap_t1["side"] * ap_t1["A_r_res_pb"]).to_numpy(), ap_t1["gid"].to_numpy())

    # Tambien D10-D1 formado DENTRO de T1
    dec_t1_in = asignar_deciles_grupo(sub_t1["gsh"].to_numpy(), sub_t1["pred"].to_numpy(), min_n=20)
    sh_t1_in = evaluar_sh_desde_deciles(sub_t1, dec_t1_in)
    t1_sig_in, t1_t_in, _, _ = media_t_agrupado(sh_t1_in["sig60"].to_numpy(), sh_t1_in["gid"].to_numpy())
    t1_pb_in, t1_tpb_in, _, _ = media_t_agrupado(sh_t1_in["pb_res"].to_numpy(), sh_t1_in["gid"].to_numpy())

    log.p("")
    log.p("| versión sobre `026` (2022-2024) | global σ_h (t) | global pb cub. | €/día (150k) | T1 apuestas σ_h (t) | T1 apuestas pb | T1 D10−D1 dentro pb (t) | ganancia `hueco_noche` |")
    log.p("|---|---|---|---|---|---|---|---|")
    log.p("| `res_011` original (con fuga splits en `hueco_noche`) | +0.0113 (3.83) | +0.36 pb | +27.0 € | +0.0183 (4.20) | +0.59 pb | — | 6.67% |")
    log.p(f"| `026` con `hueco_noche` arreglado (control §0) | {ms22:+.4f} ({ts22:.2f}) | {mp22:+.2f} pb | {eur22:+.1f} € | {t1_sig_ap:+.4f} ({t1_t_ap:.2f}) | {t1_pb_ap:+.2f} pb | {t1_pb_in:+.2f} pb ({t1_tpb_in:.2f}) | {np.mean(gain_h):.2f}% |")
    log.p("")
    log.p(f"- `pb_T1_ref` (tercil bajo del top-400 tras arreglar `hueco_noche`): **{t1_pb_ap:+.2f} pb** (apuestas globales caídas en T1; dentro de T1: **{t1_pb_in:+.2f} pb**). Umbral efectivo de muerte del Bloque 1: `max(pb_T1_ref, +0,59 pb)` = **{max(t1_pb_ap, 0.59):+.2f} pb**.")
    log.p(f"- Tiempo control `026`: {time.time() - t0:.1f} s")
    log.p("")
    return {
        "n_corrupt_tot": n_corr_tot,
        "n_corrupt_22": n_corr_22,
        "tk_corrupt": tk_corr,
        "max_diff": max_diff,
        "sig22": ms22, "t22": ts22, "pb22": mp22, "eur22": eur22,
        "t1_sig_ap": t1_sig_ap, "t1_t_ap": t1_t_ap, "t1_pb_ap": t1_pb_ap,
        "t1_sig_in": t1_sig_in, "t1_t_in": t1_t_in, "t1_pb_in": t1_pb_in,
        "gain_hueco_pct": float(np.mean(gain_h)),
        "umbral_pb_b1": float(max(t1_pb_ap, 0.59)),
    }


# =============================================================================
# BLOQUE 1 — UNIVERSO AMPLIADO + QUINTILES DE LIQUIDEZ (PRUEBA N.º 11)
# =============================================================================

def entrenar_base_ampliada(df: pd.DataFrame, X_mat: np.ndarray, log: Log):
    """Walk-forward anual expansivo (2018..2024, embargo 5 sesiones) para LGBM unico y Ridge."""
    y_all = df["A_y_s60"].to_numpy(dtype=np.float64)
    pred_lgbm = np.full(len(df), np.nan, dtype=np.float64)
    pred_ridge = np.full(len(df), np.nan, dtype=np.float64)
    lgbm_gain = {}

    log.p("### Entrenamiento walk-forward anual expansivo sobre tabla ampliada (`COLS_30`, embargo 5 sesiones)")
    log.p("")
    log.p("| año prueba | inicio train | fin train | filas train | filas test | t Ridge | t LGBM |")
    log.p("|---|---|---|---|---|---|---|")

    for Y in ANIOS_WF:
        tr_dates = sorted(df.loc[df["anio"] < Y, "sesion"].unique())
        valid_tr = set(tr_dates[:-EMBARGO_SESIONES])
        m_tr = df["sesion"].isin(valid_tr).to_numpy()
        m_te = (df["anio"] == Y).to_numpy()
        assert df.loc[m_tr, "sesion"].max() < tr_dates[-EMBARGO_SESIONES] < df.loc[m_te, "sesion"].min()

        t_r0 = time.time()
        mr = Ridge(alpha=1000.0)
        mr.fit(X_mat[m_tr], y_all[m_tr])
        pred_ridge[m_te] = mr.predict(X_mat[m_te])
        dt_r = time.time() - t_r0

        t_l0 = time.time()
        ml = make_lgbm(5000)
        ml.fit(X_mat[m_tr], y_all[m_tr])
        pred_lgbm[m_te] = ml.predict(X_mat[m_te])
        g = ml.booster_.feature_importance(importance_type="gain").astype(np.float64)
        lgbm_gain[Y] = (g / g.sum() * 100.0) if g.sum() > 0 else np.zeros_like(g)
        dt_l = time.time() - t_l0

        log.p(f"| {Y} | {tr_dates[0].date()} | {tr_dates[-EMBARGO_SESIONES-1].date()} | "
              f"{int(m_tr.sum()):,} | {int(m_te.sum()):,} | {dt_r:.2f}s | {dt_l:.1f}s |")

    df["pred_lgbm"] = pred_lgbm
    df["pred_ridge"] = pred_ridge
    imp_df = pd.DataFrame({
        "var": COLS_30,
        "gain_pct": np.vstack([lgbm_gain[y] for y in ANIOS_WF]).mean(axis=0),
        "gain_2024_pct": lgbm_gain[2024],
    }).sort_values("gain_pct", ascending=False)
    return df, imp_df


def analizar_bloque1(oos: pd.DataFrame, ctrl026: dict, log: Log) -> dict:
    log.p("")
    log.p("---")
    log.p("")
    log.p(f"## Bloque 1 (Prueba n.º 11, listón |t| = {LISTON_11:.2f}; motor.listón(11) = {listón(11):.2f}) — Universo ampliado y escalera de liquidez (Q1..Q5)")
    log.p("")

    def _evaluar_subuniverso(df_u: pd.DataFrame, etiqueta: str, detalle_q1: bool = False) -> dict:
        u = df_u.copy()
        u["dec_g"] = asignar_deciles_grupo(u["gsh"].to_numpy(), u["pred_lgbm"].to_numpy(), min_n=20)
        u["side_g"] = np.where(u["dec_g"] == 10, 1.0, np.where(u["dec_g"] == 1, -1.0, 0.0))
        u["quint"] = asignar_quintiles_liq(u["gsh"].to_numpy(), u["liq"].to_numpy())
        # Re-centrar A_y_s60 y A_r_res_pb en este subuniverso
        u["A_y_u"] = u["y_s60"] - u.groupby("gsh")["y_s60"].transform("mean")
        u["A_pb_u"] = u["r_res_pb_s60"] - u.groupby("gsh")["r_res_pb_s60"].transform("mean")

        u22 = u[u["anio"] >= 2022].copy()
        sh_all = evaluar_sh_desde_deciles(u, u["dec_g"].to_numpy())
        sh22 = sh_all[sh_all["anio"] >= 2022]
        ms_g, ts_g, _, nses_g = media_t_agrupado(sh22["sig60"].to_numpy(), sh22["gid"].to_numpy())
        mp_g, tp_g, _, _ = media_t_agrupado(sh22["pb_res"].to_numpy(), sh22["gid"].to_numpy())
        ml_g, tl_g, _, _ = media_t_agrupado(sh22["pb_ls"].to_numpy(), sh22["gid"].to_numpy())
        ord_g = calcular_ordenes_neteadas(u22, u22["dec_g"].to_numpy())
        dia_g = sh22.groupby("sesion")["eur_res"].sum().reindex(sorted(u22["sesion"].unique()), fill_value=0.0)
        st_g = curva_stats_completa(dia_g)

        log.p(f"### {etiqueta} — Resumen 2022-2024 ({len(u22):,} filas, {u22['ticker'].nunique()} acciones, {nses_g} sesiones)")
        log.p("")
        log.p(f"- Global D10−D1 (2022-2024): **{ms_g:+.4f} σ_h** (`t = {ts_g:.2f}`), **{mp_g:+.2f} pb** cubiertos (`t = {tp_g:.2f}`), "
              f"**{ml_g:+.2f} pb** L/S sin SPY (`t = {tl_g:.2f}`), **{st_g['media']:+.1f} €/día** (Sharpe {st_g['sharpe']:+.2f}, peor día {st_g['peor']:+.0f} € el {st_g['peor_dt']}), "
              f"órdenes/día sin netear {ord_g['ord_sin']:.1f} / neteadas **{ord_g['ord_net']:.1f}** (tamaño medio neto {ord_g['tam_net']:.0f} €).")
        log.p("")

        # Tabla por quintiles Q1..Q5 + top-400 vs #401+
        log.p("| tramo (2022-2024) | acc/hora med | ADV med (M$) | Abdi-Ranaldo ½-horq (pb) | (a) ap. global σ_h (t) | (a) ap. global pb cub. (t) | (b) D10−D1 dentro σ_h (t) | (b) D10−D1 dentro pb cub. (t) | (b) pb L/S (t) | (b) €/día (150k) | (b) órd/día sin / net (tam. neto) |")
        log.p("|---|---|---|---|---|---|---|---|---|---|---|")

        res_tramos = {}
        grupos_eval = [
            ("Q1 (menos líquido)", u22["quint"] == 1),
            ("Q2", u22["quint"] == 2),
            ("Q3", u22["quint"] == 3),
            ("Q4", u22["quint"] == 4),
            ("Q5 (más líquido)", u22["quint"] == 5),
            ("top-400 (`rk_liq <= 400`)", u22["rk_liq"] <= 400),
            ("#401+ (`rk_liq > 400`)", u22["rk_liq"] > 400),
        ]
        for gname, mask in grupos_eval:
            sub = u22[mask].copy()
            acc_h = float(sub.groupby("gsh").size().median()) if len(sub) else 0.0
            adv_med = float(sub["adv_m"].median()) if len(sub) else np.nan
            ar_med = float(sub["ar_half_pb"].median()) if len(sub) else np.nan

            # (a) Apuestas globales D10/D1 caidas en este tramo
            ap = sub[sub["side_g"] != 0.0]
            a_sig, a_tsig, n_ap, _ = media_t_agrupado((ap["side_g"] * ap["A_y_u"]).to_numpy(), ap["gid"].to_numpy())
            a_pb, a_tpb, _, _ = media_t_agrupado((ap["side_g"] * ap["A_pb_u"]).to_numpy(), ap["gid"].to_numpy())

            # (b) Cartera D10-D1 formada DENTRO del tramo
            dec_in = asignar_deciles_grupo(sub["gsh"].to_numpy(), sub["pred_lgbm"].to_numpy(), min_n=20)
            sh_in = evaluar_sh_desde_deciles(sub, dec_in)
            b_sig, b_tsig, _, _ = media_t_agrupado(sh_in["sig60"].to_numpy(), sh_in["gid"].to_numpy())
            b_pb, b_tpb, _, _ = media_t_agrupado(sh_in["pb_res"].to_numpy(), sh_in["gid"].to_numpy())
            b_ls, b_tls, _, _ = media_t_agrupado(sh_in["pb_ls"].to_numpy(), sh_in["gid"].to_numpy())
            dia_in = sh_in.groupby("sesion")["eur_res"].sum().reindex(sorted(u22["sesion"].unique()), fill_value=0.0)
            st_in = curva_stats_completa(dia_in)
            ord_in = calcular_ordenes_neteadas(sub, dec_in)

            log.p(
                f"| {gname} | {acc_h:.0f} | {adv_med:.1f} | {ar_med:.2f} | "
                f"{a_sig:+.4f} ({a_tsig:.2f}) | {a_pb:+.2f} ({a_tpb:.2f}) | "
                f"{b_sig:+.4f} ({b_tsig:.2f}) | {b_pb:+.2f} ({b_tpb:.2f}) | "
                f"{b_ls:+.2f} ({b_tls:.2f}) | {st_in['media']:+.1f} € | "
                f"{ord_in['ord_sin']:.0f} / {ord_in['ord_net']:.0f} ({ord_in['tam_net']:.0f} €) |"
            )
            res_tramos[gname] = {
                "acc_h": acc_h, "adv_med": adv_med, "ar_med": ar_med,
                "a_sig": a_sig, "a_tsig": a_tsig, "a_pb": a_pb, "a_tpb": a_tpb, "n_ap": n_ap,
                "b_sig": b_sig, "b_tsig": b_tsig, "b_pb": b_pb, "b_tpb": b_tpb,
                "b_ls": b_ls, "b_tls": b_tls, "b_eur": st_in["media"], "b_peor": st_in["peor"],
                "b_ord_net": ord_in["ord_net"], "b_tam_net": ord_in["tam_net"],
            }

        # Cortes obligatorios para Q1 y #401+ si detalle_q1
        q1_cortes = {}
        if detalle_q1:
            log.p("")
            log.p(f"#### Cortes obligatorios en Q1 y #401+ ({etiqueta})")
            log.p("")
            log.p("| subcorte | acc/h med | ADV med (M$) | (a) ap. global σ_h (t) | (a) ap. global pb (t) | (b) D10−D1 dentro σ_h (t) | (b) D10−D1 dentro pb (t) | (b) €/día |")
            log.p("|---|---|---|---|---|---|---|---|")

            q1_all = u[u["quint"] == 1].copy()
            q1_all["dec_in"] = asignar_deciles_grupo(q1_all["gsh"].to_numpy(), q1_all["pred_lgbm"].to_numpy(), min_n=20)
            sh_q1_all = evaluar_sh_desde_deciles(q1_all, q1_all["dec_in"].to_numpy())

            cortes_def = [
                ("Q1 · 2018-2021", q1_all["anio"] < 2022, sh_q1_all["anio"] < 2022),
                ("Q1 · 2018-2024", np.ones(len(q1_all), dtype=bool), np.ones(len(sh_q1_all), dtype=bool)),
                ("Q1 · **2022-2024**", q1_all["anio"] >= 2022, sh_q1_all["anio"] >= 2022),
                ("Q1 · 2022 solo (440 activos)", q1_all["anio"] == 2022, sh_q1_all["anio"] == 2022),
                ("Q1 · 2023-2024 (575 activos)", q1_all["anio"] >= 2023, sh_q1_all["anio"] >= 2023),
                ("Q1 · 2024 solo", q1_all["anio"] == 2024, sh_q1_all["anio"] == 2024),
            ]
            for cname, m_u, m_sh in cortes_def:
                sq = q1_all[m_u]
                ss = sh_q1_all[m_sh]
                ap = sq[sq["side_g"] != 0.0]
                asg, ats, _, _ = media_t_agrupado((ap["side_g"] * ap["A_y_u"]).to_numpy(), ap["gid"].to_numpy())
                apb, atp, _, _ = media_t_agrupado((ap["side_g"] * ap["A_pb_u"]).to_numpy(), ap["gid"].to_numpy())
                bsg, bts, _, _ = media_t_agrupado(ss["sig60"].to_numpy(), ss["gid"].to_numpy())
                bpb, btp, _, _ = media_t_agrupado(ss["pb_res"].to_numpy(), ss["gid"].to_numpy())
                sdia = ss.groupby("sesion")["eur_res"].sum().reindex(sorted(sq["sesion"].unique()), fill_value=0.0)
                log.p(
                    f"| {cname} | {sq.groupby('gsh').size().median():.0f} | {sq['adv_m'].median():.1f} | "
                    f"{asg:+.4f} ({ats:.2f}) | {apb:+.2f} ({atp:.2f}) | "
                    f"{bsg:+.4f} ({bts:.2f}) | {bpb:+.2f} ({btp:.2f}) | {sdia.mean():+.1f} € |"
                )
                q1_cortes[cname] = {"a_sig": asg, "a_t": ats, "a_pb": apb, "a_tpb": atp,
                                    "b_sig": bsg, "b_t": bts, "b_pb": bpb, "b_tpb": btp, "b_eur": float(sdia.mean())}

            # Tambien #401+ en 2022 vs 2023-2024 vs 2024
            p401 = u[u["rk_liq"] > 400].copy()
            p401["dec_in"] = asignar_deciles_grupo(p401["gsh"].to_numpy(), p401["pred_lgbm"].to_numpy(), min_n=20)
            sh_401 = evaluar_sh_desde_deciles(p401, p401["dec_in"].to_numpy())
            for cname, m_u, m_sh in [
                ("#401+ · 2022 solo", p401["anio"] == 2022, sh_401["anio"] == 2022),
                ("#401+ · 2023-2024", p401["anio"] >= 2023, sh_401["anio"] >= 2023),
                ("#401+ · 2024 solo", p401["anio"] == 2024, sh_401["anio"] == 2024),
            ]:
                sq = p401[m_u]
                ss = sh_401[m_sh]
                ap = sq[sq["side_g"] != 0.0]
                asg, ats, _, _ = media_t_agrupado((ap["side_g"] * ap["A_y_u"]).to_numpy(), ap["gid"].to_numpy())
                apb, atp, _, _ = media_t_agrupado((ap["side_g"] * ap["A_pb_u"]).to_numpy(), ap["gid"].to_numpy())
                bsg, bts, _, _ = media_t_agrupado(ss["sig60"].to_numpy(), ss["gid"].to_numpy())
                bpb, btp, _, _ = media_t_agrupado(ss["pb_res"].to_numpy(), ss["gid"].to_numpy())
                sdia = ss.groupby("sesion")["eur_res"].sum().reindex(sorted(sq["sesion"].unique()), fill_value=0.0) if len(sq) else pd.Series(dtype=float)
                med_h = sq.groupby("gsh").size().median() if len(sq) else 0.0
                adv_m = sq["adv_m"].median() if len(sq) else np.nan
                log.p(
                    f"| {cname} | {med_h:.0f} | {adv_m:.1f} | "
                    f"{asg:+.4f} ({ats:.2f}) | {apb:+.2f} ({atp:.2f}) | "
                    f"{bsg:+.4f} ({bts:.2f}) | {bpb:+.2f} ({btp:.2f}) | "
                    f"{(sdia.mean() if len(sdia) else np.nan):+.1f} € |"
                )

            # Fuente AV vs Polygon y latencia +1 min (y2_s60) en Q1 (2022-2024)
            log.p("")
            log.p(f"#### Fuente AV vs Polygon y latencia +1 min (`y2_s60`) en Q1 (2022-2024, {etiqueta})")
            log.p("")
            log.p("| prueba en Q1 (2022-2024) | n apuestas / sh | pago σ_h (t) | pb cubierto (t) |")
            log.p("|---|---|---|---|")
            q1_22 = q1_all[q1_all["anio"] >= 2022].copy()
            sh_q1_22 = sh_q1_all[sh_q1_all["anio"] >= 2022]

            # Latencia +1 min
            ly_sig, ly_t, n_ly, _ = media_t_agrupado(sh_q1_22["sig_y2"].to_numpy(), sh_q1_22["gid"].to_numpy())
            ly_pb, ly_tpb, _, _ = media_t_agrupado(sh_q1_22["pb_y2"].to_numpy(), sh_q1_22["gid"].to_numpy())
            log.p(f"| Q1 D10−D1 dentro · entrada H+2 (+1 min latencia) | {n_ly} sh | {ly_sig:+.4f} ({ly_t:.2f}) | {ly_pb:+.2f} pb ({ly_tpb:.2f}) |")
            q1_cortes["latencia_y2"] = {"sig": ly_sig, "t": ly_t, "pb": ly_pb, "tpb": ly_tpb}

            # AV vs Polygon en Q1 tanto para (a) apuestas globales en Q1 como (b) apuestas de D10-D1 dentro de Q1
            q1_22["side_in"] = np.where(q1_22["dec_in"] == 10, 1.0, np.where(q1_22["dec_in"] == 1, -1.0, 0.0))
            q1_22["A_y_q1"] = q1_22["y_s60"] - q1_22.groupby("gsh")["y_s60"].transform("mean")
            q1_22["A_pb_q1"] = q1_22["r_res_pb_s60"] - q1_22.groupby("gsh")["r_res_pb_s60"].transform("mean")
            for fval, fname in [(0, "AV (fuente=0)"), (1, "Polygon (fuente=1)")]:
                sf = q1_22[q1_22["fuente"] == fval]
                ap_a = sf[sf["side_g"] != 0.0]
                asg, ats, na, _ = media_t_agrupado((ap_a["side_g"] * ap_a["A_y_u"]).to_numpy(), ap_a["gid"].to_numpy())
                apb, atp, _, _ = media_t_agrupado((ap_a["side_g"] * ap_a["A_pb_u"]).to_numpy(), ap_a["gid"].to_numpy())
                log.p(f"| Q1 (a) apuestas globales · {fname} | {na:,} ap | {asg:+.4f} ({ats:.2f}) | {apb:+.2f} pb ({atp:.2f}) |")

                ap_b = sf[sf["side_in"] != 0.0]
                bsg, bts, nb, _ = media_t_agrupado((ap_b["side_in"] * ap_b["A_y_q1"]).to_numpy(), ap_b["gid"].to_numpy())
                bpb, btp, _, _ = media_t_agrupado((ap_b["side_in"] * ap_b["A_pb_q1"]).to_numpy(), ap_b["gid"].to_numpy())
                log.p(f"| Q1 (b) D10−D1 dentro de Q1 · {fname} | {nb:,} ap | {bsg:+.4f} ({bts:.2f}) | {bpb:+.2f} pb ({btp:.2f}) |")
                q1_cortes[f"fuente_{fval}"] = {
                    "a_sig": asg, "a_t": ats, "a_pb": apb, "a_tpb": atp,
                    "b_sig": bsg, "b_t": bts, "b_pb": bpb, "b_tpb": btp,
                }
        log.p("")
        return {"global": {"sig": ms_g, "t": ts_g, "pb": mp_g, "eur": st_g["media"], "peor": st_g["peor"],
                           "ord_net": ord_g["ord_net"], "tam_net": ord_g["tam_net"]},
                "tramos": res_tramos, "q1_cortes": q1_cortes}

    res_all = _evaluar_subuniverso(oos, "Universo ampliado COMPLETO (incluye < 5 $)", detalle_q1=False)
    oos_ge5 = oos[oos["close_prev"] >= 5.0].copy()
    res_ge5 = _evaluar_subuniverso(oos_ge5, "Universo ampliado con `Close_{D-1} >= 5 $` (base de la regla de muerte)", detalle_q1=True)

    # Regla de muerte preregistrada Bloque 1
    umbral_pb = ctrl026["umbral_pb_b1"]  # max(pb_T1_ref, 0.59)
    q1 = res_ge5["tramos"]["Q1 (menos líquido)"]
    qc = res_ge5["q1_cortes"]

    # Comprobar AMBAS evaluaciones de Q1: (b) D10-D1 dentro de Q1 y (a) apuestas globales caidas en Q1
    c1_b = not (np.isfinite(q1["b_pb"]) and q1["b_pb"] > umbral_pb)
    c1_a = not (np.isfinite(q1["a_pb"]) and q1["a_pb"] > umbral_pb)
    c1_muere = c1_b or c1_a

    # t agrupado por sesion (verificamos sobre sigma_h y pb cubiertos)
    c2_b = not (np.isfinite(q1["b_tsig"]) and q1["b_tsig"] >= LISTON_11)
    c2_a = not (np.isfinite(q1["a_tsig"]) and q1["a_tsig"] >= LISTON_11)
    c2_muere = c2_b or c2_a

    # Fuentes AV y Polygon > 0 (en pb y sigma_h)
    f0 = qc["fuente_0"]
    f1 = qc["fuente_1"]
    c3_muere = (
        (not np.isfinite(f0["b_pb"]) or f0["b_pb"] <= 0 or not np.isfinite(f1["b_pb"]) or f1["b_pb"] <= 0)
        or (not np.isfinite(f0["a_pb"]) or f0["a_pb"] <= 0 or not np.isfinite(f1["a_pb"]) or f1["a_pb"] <= 0)
    )
    muere = c1_muere or c2_muere or c3_muere

    log.p("### Veredicto Bloque 1 — Prueba n.º 11 (regla de muerte preregistrada, `Close_{D-1} >= 5 $`, 2022-2024)")
    log.p("")
    log.p("| condición de muerte (2022-2024, `Close_{D-1} >= 5 $`) | resultado | ¿muere por esta? |")
    log.p("|---|---|---|")
    log.p(f"| Q1 paga `<= max(pb_T1_ref, +0,59 pb)` = `{umbral_pb:+.2f} pb` (dentro de Q1 **y** globales en Q1) | dentro Q1: **{q1['b_pb']:+.2f} pb**; globales en Q1: **{q1['a_pb']:+.2f} pb** | {'**SÍ**' if c1_muere else 'no'} |")
    log.p(f"| `t` agrupado por sesión en Q1 `< {LISTON_11:.2f}` | dentro Q1: `t(σ)={q1['b_tsig']:.2f}`, `t(pb)={q1['b_tpb']:.2f}`; globales en Q1: `t(σ)={q1['a_tsig']:.2f}`, `t(pb)={q1['a_tpb']:.2f}` | {'**SÍ**' if c2_muere else 'no'} |")
    log.p(f"| `<= 0` en AV o en Polygon en Q1 | dentro Q1: AV `{f0['b_pb']:+.2f} pb` (`σ {f0['b_sig']:+.4f}`), Poly `{f1['b_pb']:+.2f} pb` (`σ {f1['b_sig']:+.4f}`); globales: AV `{f0['a_pb']:+.2f} pb`, Poly `{f1['a_pb']:+.2f} pb` | {'**SÍ**' if c3_muere else 'no'} |")
    log.p("")
    log.p(f"**Veredicto Bloque 1 (Prueba n.º 11): {'MUERE' if muere else 'PASA'}**")
    log.p("")
    return {"all": res_all, "ge5": res_ge5, "muere": muere, "c1": c1_muere, "c2": c2_muere, "c3": c3_muere, "umbral_pb": umbral_pb}


# =============================================================================
# BLOQUE 2 — MODELOS POR GRUPO (PRUEBA N.º 12)
# =============================================================================

def construir_clusters_fold(res_diario: pd.DataFrame, emb_first: pd.Timestamp, k_target: int = 5, min_size: int = 40) -> tuple[dict[str, int], list[int]]:
    """Clustering jerarquico Ward sobre distancia sqrt(2*(1-rho)) con 250 sesiones < emb_first."""
    prev_dates = res_diario.index[res_diario.index < emb_first]
    win = res_diario.loc[prev_dates[-250:]]
    valid_cnt = win.notna().sum(axis=0)
    cols = sorted([c for c in win.columns if valid_cnt[c] >= 150])
    corr = win[cols].corr(min_periods=150).fillna(0.0).clip(-1.0, 1.0).to_numpy(dtype=np.float64)
    np.fill_diagonal(corr, 1.0)
    dist = np.sqrt(np.clip(2.0 * (1.0 - corr), 0.0, 4.0))
    np.fill_diagonal(dist, 0.0)
    Z = linkage(squareform(dist, checks=False), method="ward")
    labels = fcluster(Z, t=k_target, criterion="maxclust")  # 1..k_target

    # Fusionar clusters con < min_size tickers con el cluster mas cercano por distancia media
    while True:
        uniq, cnts = np.unique(labels, return_counts=True)
        if len(uniq) <= 1 or cnts.min() >= min_size:
            break
        small_c = uniq[int(np.argmin(cnts))]
        idx_s = np.flatnonzero(labels == small_c)
        best_other, best_d = None, np.inf
        for oc in uniq:
            if oc == small_c:
                continue
            idx_o = np.flatnonzero(labels == oc)
            d_so = float(dist[np.ix_(idx_s, idx_o)].mean())
            if d_so < best_d:
                best_d = d_so
                best_other = oc
        labels[labels == small_c] = best_other

    # Renumerar consecutivamente 0..K-1
    uniq = sorted(np.unique(labels))
    remap = {old: new for new, old in enumerate(uniq)}
    lbl_map = {tk: remap[int(lb)] for tk, lb in zip(cols, labels)}
    sizes = [int((labels == u).sum()) for u in uniq]
    return lbl_map, sizes


def entrenar_y_analizar_bloque2(df: pd.DataFrame, X_mat: np.ndarray, res_diario: pd.DataFrame, log: Log) -> tuple[pd.DataFrame, dict]:
    t0 = time.time()
    log.p("")
    log.p("---")
    log.p("")
    log.p(f"## Bloque 2 (Prueba n.º 12, listón |t| = {LISTON_12:.2f}; motor.listón(12) = {listón(12):.2f}) — Un modelo por grupo en vez de uno para todas")
    log.p("")

    y_all = df["A_y_s60"].to_numpy(dtype=np.float64)
    quint_all = asignar_quintiles_liq(df["gsh"].to_numpy(), df["liq"].to_numpy())  # 1..5
    hora_idx = df["hora"].map({60: 0, 120: 1, 180: 2, 240: 3, 300: 4}).to_numpy(dtype=np.int8)

    pred_q = np.full(len(df), np.nan, dtype=np.float64)
    pred_c = np.full(len(df), np.nan, dtype=np.float64)
    pred_h = np.full(len(df), np.nan, dtype=np.float64)
    clust_id_oos = np.full(len(df), -1, dtype=np.int8)

    diag_folds = []
    for Y in ANIOS_WF:
        tr_dates = sorted(df.loc[df["anio"] < Y, "sesion"].unique())
        emb_first = tr_dates[-EMBARGO_SESIONES]
        valid_tr = set(tr_dates[:-EMBARGO_SESIONES])
        m_tr = df["sesion"].isin(valid_tr).to_numpy()
        m_te = (df["anio"] == Y).to_numpy()
        n_tr_tot = int(m_tr.sum())

        # Fallback global del fold (= pred_lgbm ya entrenado exactamente en las mismas filas!)
        global_te = df["pred_lgbm"].to_numpy()[m_te]

        # 1. Corte por quintil de liquidez (Q1..Q5)
        min_tr_q = n_tr_tot
        fb_q = 0
        for qv in (1, 2, 3, 4, 5):
            mtr_g = m_tr & (quint_all == qv)
            mte_g = m_te & (quint_all == qv)
            n_g = int(mtr_g.sum())
            min_tr_q = min(min_tr_q, n_g)
            if n_g < 50000:
                pred_q[mte_g] = df["pred_lgbm"].to_numpy()[mte_g]
                fb_q += int(mte_g.sum())
            else:
                mcs = max(500, int(round(5000.0 * n_g / n_tr_tot)))
                mdl = make_lgbm(mcs)
                mdl.fit(X_mat[mtr_g], y_all[mtr_g])
                pred_q[mte_g] = mdl.predict(X_mat[mte_g])

        # 2. Corte por cluster causal de correlacion (K=5, min 40 tickers, 250 sesiones < emb_first)
        cl_map, cl_sizes = construir_clusters_fold(res_diario, emb_first, k_target=5, min_size=40)
        cl_arr = df["ticker"].map(cl_map).fillna(-1).to_numpy(dtype=np.int8)
        clust_id_oos[m_te] = cl_arr[m_te]
        # Tickers sin 150 sesiones previas -> modelo global
        mte_noc = m_te & (cl_arr < 0)
        pred_c[mte_noc] = df["pred_lgbm"].to_numpy()[mte_noc]
        n_noc = int(mte_noc.sum())
        min_tr_c = n_tr_tot
        fb_c = n_noc
        for cv in range(len(cl_sizes)):
            mtr_g = m_tr & (cl_arr == cv)
            mte_g = m_te & (cl_arr == cv)
            n_g = int(mtr_g.sum())
            min_tr_c = min(min_tr_c, n_g)
            if n_g < 50000:
                pred_c[mte_g] = df["pred_lgbm"].to_numpy()[mte_g]
                fb_c += int(mte_g.sum())
            else:
                mcs = max(500, int(round(5000.0 * n_g / n_tr_tot)))
                mdl = make_lgbm(mcs)
                mdl.fit(X_mat[mtr_g], y_all[mtr_g])
                pred_c[mte_g] = mdl.predict(X_mat[mte_g])

        # 3. Corte por hora de decision (10:30..14:30)
        min_tr_h = n_tr_tot
        fb_h = 0
        for hv in range(5):
            mtr_g = m_tr & (hora_idx == hv)
            mte_g = m_te & (hora_idx == hv)
            n_g = int(mtr_g.sum())
            min_tr_h = min(min_tr_h, n_g)
            if n_g < 50000:
                pred_h[mte_g] = df["pred_lgbm"].to_numpy()[mte_g]
                fb_h += int(mte_g.sum())
            else:
                mcs = max(500, int(round(5000.0 * n_g / n_tr_tot)))
                mdl = make_lgbm(mcs)
                mdl.fit(X_mat[mtr_g], y_all[mtr_g])
                pred_h[mte_g] = mdl.predict(X_mat[mte_g])

        diag_folds.append({
            "anio": Y, "n_tr": n_tr_tot, "n_te": int(m_te.sum()),
            "min_tr_q": min_tr_q, "fb_q_pct": fb_q / m_te.sum() * 100.0,
            "k_cl": len(cl_sizes), "cl_sizes": cl_sizes, "min_tr_c": min_tr_c,
            "noc_pct": n_noc / m_te.sum() * 100.0, "fb_c_pct": fb_c / m_te.sum() * 100.0,
            "min_tr_h": min_tr_h, "fb_h_pct": fb_h / m_te.sum() * 100.0,
        })

    df["pred_grp_q"] = pred_q
    df["pred_grp_c"] = pred_c
    df["pred_grp_h"] = pred_h
    df["quint_liq"] = quint_all
    df["clust_fold"] = clust_id_oos

    # Estandarizacion dentro de grupo (rango percentil [-0.5, +0.5] dentro de (gsh, grupo))
    df["pred_grp_q_std"] = estandarizar_rango_grupo(df["gsh"].to_numpy(), df["quint_liq"].to_numpy(), pred_q)
    # Para cluster, tickers sin cluster (-1) entran en su propio grupo o se imputan por rango global
    c_grp_eval = np.where(clust_id_oos >= 0, clust_id_oos, 9)
    df["pred_grp_c_std"] = estandarizar_rango_grupo(df["gsh"].to_numpy(), c_grp_eval, pred_c)

    log.p("### Diagnóstico de tamaños de grupo y fallback por fold anual")
    log.p("")
    log.p("| año | train total | min train Q1..Q5 (fb%) | K clusters (tamaños) | min train cluster (sin-cl% / fb%) | min train hora (fb%) |")
    log.p("|---|---|---|---|---|---|")
    for d in diag_folds:
        log.p(f"| {d['anio']} | {d['n_tr']:,} | {d['min_tr_q']:,} ({d['fb_q_pct']:.1f}%) | "
              f"{d['k_cl']} {d['cl_sizes']} | {d['min_tr_c']:,} ({d['noc_pct']:.1f}% / {d['fb_c_pct']:.1f}%) | "
              f"{d['min_tr_h']:,} ({d['fb_h_pct']:.1f}%) |")
    log.p("")

    oos = df[df["anio"].isin(ANIOS_WF)].copy()
    variantes = [
        ("Modelo único global (referencia)", "pred_lgbm"),
        ("1a. Quintiles liquidez Q1..Q5 (crudo)", "pred_grp_q"),
        ("1b. Quintiles liquidez Q1..Q5 (estandarizado en grupo)", "pred_grp_q_std"),
        ("2a. Clusters correlación K=5 (crudo)", "pred_grp_c"),
        ("2b. Clusters correlación K=5 (estandarizado en grupo)", "pred_grp_c_std"),
        ("3. Hora de decisión 10:30..14:30 (crudo = estand.)", "pred_grp_h"),
    ]

    res_b2 = {"diag_folds": diag_folds, "ampliado": {}, "top400": {}, "oos_18_21": {}}

    for sub_key, sub_name, mask_u in [
        ("ampliado", "Universo ampliado (exactamente las mismas filas)", np.ones(len(oos), dtype=bool)),
        ("top400", "Restringido a `top-400` (`rk_liq <= 400`, separa Bloque 2 de Bloque 1)", (oos["rk_liq"] <= 400).to_numpy()),
    ]:
        u = oos[mask_u].copy()
        # Referencia modelo unico
        dec_ref = asignar_deciles_grupo(u["gsh"].to_numpy(), u["pred_lgbm"].to_numpy(), min_n=20)
        sh_ref = evaluar_sh_desde_deciles(u, dec_ref)
        sh_ref22 = sh_ref[sh_ref["anio"] >= 2022]
        dia_ref22 = sh_ref22.groupby("sesion")[["sig60", "pb_res", "eur_res"]].agg({"sig60": "mean", "pb_res": "mean", "eur_res": "sum"})

        log.p(f"### Comparación justa en 2022-2024 — {sub_name}")
        log.p("")
        log.p("| modelo / corte (2022-2024) | σ_h (t) | pb cub. (t) | €/día (150k) | Δσ_h vs único (t pareado) | Δpb vs único (t pareado) | Δ€/día (t pareado) | órd/día net |")
        log.p("|---|---|---|---|---|---|---|---|")

        for vname, vcol in variantes:
            dec_v = asignar_deciles_grupo(u["gsh"].to_numpy(), u[vcol].to_numpy(), min_n=20)
            sh_v = evaluar_sh_desde_deciles(u, dec_v)
            sh_v22 = sh_v[sh_v["anio"] >= 2022]
            ms, ts, _, _ = media_t_agrupado(sh_v22["sig60"].to_numpy(), sh_v22["gid"].to_numpy())
            mp, tp, _, _ = media_t_agrupado(sh_v22["pb_res"].to_numpy(), sh_v22["gid"].to_numpy())
            dia_v22 = sh_v22.groupby("sesion")[["sig60", "pb_res", "eur_res"]].agg({"sig60": "mean", "pb_res": "mean", "eur_res": "sum"})
            # Alinear dias exactos para diferencia pareada
            idx_c = dia_ref22.index.intersection(dia_v22.index)
            # Tambien parear por (sesion, hora) y agrupar por sesion para sig60 y pb_res exactos
            sh_c = sh_ref22.index.intersection(sh_v22.index)
            d_sig_sh = (sh_v22.loc[sh_c, "sig60"] - sh_ref22.loc[sh_c, "sig60"]).to_numpy()
            d_pb_sh = (sh_v22.loc[sh_c, "pb_res"] - sh_ref22.loc[sh_c, "pb_res"]).to_numpy()
            gid_c = sh_v22.loc[sh_c, "gid"].to_numpy()
            if vcol == "pred_lgbm":
                dsig, tdsig, dpb, tdpb, deur, tdeur = 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
            else:
                dsig, tdsig, _, _ = media_t_agrupado(d_sig_sh, gid_c)
                dpb, tdpb, _, _ = media_t_agrupado(d_pb_sh, gid_c)
                d_eur_dia = (dia_v22.loc[idx_c, "eur_res"] - dia_ref22.loc[idx_c, "eur_res"]).to_numpy()
                deur, tdeur, _ = t_diario_simple(d_eur_dia)

            st_v = curva_stats_completa(dia_v22["eur_res"])
            ord_v = calcular_ordenes_neteadas(u[u["anio"] >= 2022], dec_v[(u["anio"] >= 2022).to_numpy()])

            log.p(
                f"| {vname} | {ms:+.4f} ({ts:.2f}) | {mp:+.2f} ({tp:.2f}) | {st_v['media']:+.1f} € | "
                f"{dsig:+.4f} ({tdsig:.2f}) | {dpb:+.2f} ({tdpb:.2f}) | {deur:+.1f} € ({tdeur:.2f}) | "
                f"{ord_v['ord_net']:.0f} |"
            )
            res_b2[sub_key][vcol] = {
                "name": vname, "sig": ms, "tsig": ts, "pb": mp, "tpb": tp,
                "eur": st_v["media"], "peor": st_v["peor"],
                "dsig": dsig, "tdsig": tdsig, "dpb": dpb, "tdpb": tdpb,
                "deur": deur, "tdeur": tdeur,
                "ord_net": ord_v["ord_net"], "tam_net": ord_v["tam_net"],
            }

            # Guardar tambien 2018-2021 del universo ampliado para seleccion causal del Bloque 3
            if sub_key == "ampliado":
                sh_v18 = sh_v[sh_v["anio"] < 2022]
                m18s, t18s, _, _ = media_t_agrupado(sh_v18["sig60"].to_numpy(), sh_v18["gid"].to_numpy())
                m18p, t18p, _, _ = media_t_agrupado(sh_v18["pb_res"].to_numpy(), sh_v18["gid"].to_numpy())
                e18 = float(sh_v18.groupby("sesion")["eur_res"].sum().mean())
                res_b2["oos_18_21"][vcol] = {"name": vname, "sig": m18s, "tsig": t18s, "pb": m18p, "eur": e18}
        log.p("")

    # Regla de muerte preregistrada Bloque 2 (sobre universo ampliado 2022-2024)
    ref_amp = res_b2["ampliado"]["pred_lgbm"]
    ganadores = []
    for vcol in ("pred_grp_q", "pred_grp_q_std", "pred_grp_c", "pred_grp_c_std", "pred_grp_h"):
        r = res_b2["ampliado"][vcol]
        pasa_v = (
            np.isfinite(r["sig"]) and np.isfinite(r["pb"]) and np.isfinite(r["tsig"])
            and (r["sig"] > ref_amp["sig"])
            and (r["pb"] > ref_amp["pb"])
            and (r["tsig"] >= LISTON_12)
            and (r["dsig"] > 0) and (r["dpb"] > 0)
        )
        if pasa_v:
            ganadores.append(vcol)
    muere = len(ganadores) == 0

    log.p("### Veredicto Bloque 2 — Prueba n.º 12 (regla de muerte preregistrada, 2022-2024)")
    log.p("")
    log.p(f"- Referencia modelo único (universo ampliado, 2022-2024): `{ref_amp['sig']:+.4f} σ_h` (`t={ref_amp['tsig']:.2f}`), `{ref_amp['pb']:+.2f} pb` (`t={ref_amp['tpb']:.2f}`).")
    log.p(f"- Listón Prueba n.º 12: `|t| >= {LISTON_12:.2f}`. Cortes que superan al único en **ambas** métricas (`σ_h` y `pb`) con `t >= {LISTON_12:.2f}` y diferencia pareada `> 0`: **{ganadores if ganadores else 'NINGUNO'}**.")
    log.p(f"- **Veredicto Bloque 2 (Prueba n.º 12): {'MUERE' if muere else 'PASA'}**")
    log.p(f"- Tiempo Bloque 2: {time.time() - t0:.1f} s")
    log.p("")
    res_b2["muere"] = muere
    res_b2["ganadores"] = ganadores
    return df, res_b2


# =============================================================================
# BLOQUE 4 — MISMO PRONOSTICO AGUANTADO 1, 5 Y 20 SESIONES (PRUEBA N.º 14)
# =============================================================================

def correr_bloque4(oos: pd.DataFrame, log: Log) -> dict:
    t0 = time.time()
    log.p("")
    log.p("---")
    log.p("")
    log.p(f"## Bloque 4 (Prueba n.º 14, listón |t| = {LISTON_14:.2f}; motor.listón(14) = {listón(14):.2f}) — El mismo pronóstico `pred_lgbm` aguantado 1, 5 y 20 sesiones")
    log.p("")

    # Cargar matriz diaria limpia y reindexada al calendario exacto de SPY <= 2024-05-31
    spy_d = leer_diario_limpio("SPY")
    spy_idx = spy_d.index[spy_d.index >= DESDE]
    spy_c = spy_d["Close"].reindex(spy_idx).astype(np.float64)
    spy_o = spy_d["Open"].reindex(spy_idx).astype(np.float64)
    r_spy_1d = spy_c.pct_change()
    r_spy_noche = spy_o / spy_c.shift(1) - 1.0
    r_spy_dia = spy_c / spy_o - 1.0

    tickers = sorted(oos["ticker"].unique())
    t2i = {t: i for i, t in enumerate(tickers)}
    n_t = len(tickers)
    n_d = len(spy_idx)
    d2i = {d: i for i, d in enumerate(spy_idx)}

    C_mat = np.full((n_d, n_t), np.nan, dtype=np.float64)
    O_mat = np.full((n_d, n_t), np.nan, dtype=np.float64)
    BETA_mat = np.full((n_d, n_t), np.nan, dtype=np.float64)
    SIGD_mat = np.full((n_d, n_t), np.nan, dtype=np.float64)
    rspy_log = np.log(spy_c).diff()

    for tk in tickers:
        j = t2i[tk]
        d = leer_diario_limpio(tk).reindex(spy_idx)
        c = d["Close"].astype(np.float64)
        o = d["Open"].astype(np.float64)
        C_mat[:, j] = c.to_numpy()
        O_mat[:, j] = o.to_numpy()
        rd = np.log(c).diff()
        beta = (rd.rolling(60).cov(rspy_log) / rspy_log.rolling(60).var()).shift(1).clip(-1.0, 4.0)
        res_d = rd - beta * rspy_log
        sig_d = res_d.rolling(20, min_periods=15).std().shift(1)
        BETA_mat[:, j] = beta.to_numpy()
        SIGD_mat[:, j] = sig_d.to_numpy()

    # Retornos simples diarios Close_{t-1}->Close_t, noche Close_{t-1}->Open_t, dia Open_t->Close_t
    R1D = np.full((n_d, n_t), np.nan, dtype=np.float64)
    RNOCHE = np.full((n_d, n_t), np.nan, dtype=np.float64)
    RDIA = np.full((n_d, n_t), np.nan, dtype=np.float64)
    with np.errstate(divide="ignore", invalid="ignore"):
        R1D[1:] = C_mat[1:] / C_mat[:-1] - 1.0
        RNOCHE[1:] = O_mat[1:] / C_mat[:-1] - 1.0
        RDIA[:] = C_mat / O_mat - 1.0
    r_spy_1d_a = r_spy_1d.to_numpy(dtype=np.float64)
    r_spy_no_a = r_spy_noche.to_numpy(dtype=np.float64)
    r_spy_di_a = r_spy_dia.to_numpy(dtype=np.float64)

    # Preparar las dos senales diarias conocidas a las 14:30 NY (con filtro Close_{D-1} >= 5$)
    oos_ge5 = oos[oos["close_prev"] >= 5.0].copy()
    oos_ge5["quint"] = asignar_quintiles_liq(oos_ge5["gsh"].to_numpy(), oos_ge5["liq"].to_numpy())

    # Senal 1: hora == 300 (14:30 NY, lectura principal)
    sig_h300 = oos_ge5[oos_ge5["hora"] == 300][["sesion", "ticker", "pred_lgbm", "rk_liq", "quint"]].copy()
    # Senal 2: media del dia D de las 5 predicciones (10:30..14:30)
    sig_mean = oos_ge5.groupby(["sesion", "ticker"], as_index=False).agg(
        pred_lgbm=("pred_lgbm", "mean"),
        rk_liq=("rk_liq", "first"),
        quint=("quint", "last"),
    )

    def _evaluar_horizonte(sig_df: pd.DataFrame, h: int, nombre_sig: str, nombre_univ: str) -> dict:
        # Mapear por dia de SPY: en el dia idx_d (Close_D), D10 largo y D1 corto
        sdf = sig_df.copy()
        sdf["d_i"] = sdf["sesion"].map(d2i)
        sdf = sdf[sdf["d_i"].notna()].copy()
        sdf["d_i"] = sdf["d_i"].astype(np.int64)
        sdf["t_i"] = sdf["ticker"].map(t2i).astype(np.int64)
        # Requerir beta valida, Close_D valido y sig_d > 0
        di_a = sdf["d_i"].to_numpy()
        ti_a = sdf["t_i"].to_numpy()
        ok_b = np.isfinite(BETA_mat[di_a, ti_a]) & np.isfinite(C_mat[di_a, ti_a]) & (C_mat[di_a, ti_a] > 0) & np.isfinite(SIGD_mat[di_a, ti_a]) & (SIGD_mat[di_a, ti_a] > 0)
        sdf = sdf[ok_b].copy()
        sdf["dec"] = asignar_deciles_grupo(sdf["d_i"].to_numpy(), sdf["pred_lgbm"].to_numpy(), min_n=20)
        sdf = sdf[sdf["dec"].isin([1, 10])].copy()

        # Almacenar carteras por dia d_i: lista de (ti, peso_eur_en_1tramo, beta_entry)
        tramos_por_dia: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
        # Tambien retorno por apuesta D -> D+h (pb cubiertos y sigma_d)
        bet_rows = []
        cap_tramo_lado = CAPITAL_LADO / float(h)

        for di, dg in sdf.groupby("d_i", sort=True):
            ti = dg["t_i"].to_numpy()
            dec = dg["dec"].to_numpy()
            i10 = ti[dec == 10]
            i1 = ti[dec == 1]
            if len(i10) == 0 or len(i1) == 0:
                continue
            tis = np.concatenate([i10, i1])
            wts = np.concatenate([
                np.full(len(i10), cap_tramo_lado / len(i10)),
                np.full(len(i1), -cap_tramo_lado / len(i1)),
            ])
            betas = BETA_mat[di, tis]
            tramos_por_dia[int(di)] = (tis, wts, betas)

            # Retorno por apuesta D -> D+h (solo si di+h < n_d)
            if di + h < n_d:
                c_in = C_mat[di, tis]
                c_out = C_mat[di + h, tis]
                r_acc_h = c_out / c_in - 1.0
                r_spy_h = float(spy_c.iloc[di + h] / spy_c.iloc[di] - 1.0)
                r_res_h = r_acc_h - betas * r_spy_h
                sig_h_est = SIGD_mat[di, tis] * np.sqrt(float(h))
                ok_h = np.isfinite(r_res_h) & np.isfinite(sig_h_est) & (sig_h_est > 0)
                if ok_h[:len(i10)].any() and ok_h[len(i10):].any():
                    pb_10 = float(np.nanmean(r_res_h[:len(i10)]) * 1e4)
                    pb_1 = float(np.nanmean(r_res_h[len(i10):]) * 1e4)
                    sg_10 = float(np.nanmean(r_res_h[:len(i10)] / sig_h_est[:len(i10)]))
                    sg_1 = float(np.nanmean(r_res_h[len(i10):] / sig_h_est[len(i10):]))
                    row_b = {
                        "sesion": spy_idx[di], "anio": spy_idx[di].year,
                        "pb_bet": (pb_10 - pb_1) / 2.0,
                        "sig_bet": (sg_10 - sg_1) / 2.0,
                    }
                    # Corte gratis Noche vs Dia para h == 1
                    if h == 1:
                        r_n = RNOCHE[di + 1, tis] - betas * r_spy_no_a[di + 1]
                        r_d = RDIA[di + 1, tis] - betas * r_spy_di_a[di + 1]
                        row_b["pb_noche"] = float((np.nanmean(r_n[:len(i10)]) - np.nanmean(r_n[len(i10):])) * 1e4 / 2.0)
                        row_b["pb_dia"] = float((np.nanmean(r_d[:len(i10)]) - np.nanmean(r_d[len(i10):])) * 1e4 / 2.0)
                    bet_rows.append(row_b)

        bet_df = pd.DataFrame(bet_rows)

        # Libro diario de tramos solapados marcado a mercado dia a dia (t = Close_{t-1} -> Close_t)
        # Los tramos activos en la sesion t son los entrados en s = t-h .. t-1
        oos_start_i = d2i[pd.Timestamp("2018-01-02")]
        pnl_days = []
        pnl_dates = []
        ord_days = []
        eur_ord_days = []
        prev_pos = np.zeros(n_t, dtype=np.float64)

        for t in range(oos_start_i, n_d):
            # Posicion neta vigente de Close_{t-1} a Close_t (suma de tramos s in [t-h, t-1])
            pos_t = np.zeros(n_t, dtype=np.float64)
            pnl_t = 0.0
            for s in range(max(0, t - h), t):
                tr = tramos_por_dia.get(s)
                if tr is None:
                    continue
                tis, wts, betas = tr
                pos_t[tis] += wts
                r1 = R1D[t, tis] - betas * r_spy_1d_a[t]
                r1 = np.where(np.isfinite(r1), r1, 0.0)
                pnl_t += float(np.dot(wts, r1))
            # Ordenes ejecutadas al cierre t-1 para pasar de prev_pos a pos_t
            diff_pos = np.abs(pos_t - prev_pos)
            moved = diff_pos > 1e-4
            ord_days.append(int(moved.sum()))
            eur_ord_days.append(float(diff_pos[moved].sum()))
            prev_pos = pos_t

            pnl_days.append(pnl_t)
            pnl_dates.append(spy_idx[t])

        pnl_ser = pd.Series(pnl_days, index=pd.DatetimeIndex(pnl_dates))
        ord_ser = pd.Series(ord_days, index=pd.DatetimeIndex(pnl_dates))
        eur_ord_ser = pd.Series(eur_ord_days, index=pd.DatetimeIndex(pnl_dates))

        # Estadisticos en 2022-2024 y subperiodos
        m22_p = pnl_ser.index.year >= 2022
        m18_21_p = pnl_ser.index.year < 2022
        st22 = curva_stats_completa(pnl_ser[m22_p])
        st18_21 = curva_stats_completa(pnl_ser[m18_21_p])
        st_all = curva_stats_completa(pnl_ser)
        ord22_mean = float(ord_ser[m22_p].mean())
        tam22_mean = float(eur_ord_ser[m22_p].sum() / ord_ser[m22_p].sum()) if ord_ser[m22_p].sum() > 0 else np.nan

        # Estadisticos de retorno por apuesta (Newey-West L=h y agrupado semana/mes)
        b22 = bet_df[bet_df["anio"] >= 2022]
        pb_m22, pb_tnw22, n_b22 = newey_west_t(b22["pb_bet"].to_numpy(), lag=h)
        sg_m22, sg_tnw22, _ = newey_west_t(b22["sig_bet"].to_numpy(), lag=h)

        # Control agrupado por semana (h=5) o mes (h=20)
        if h == 5:
            grp_ctrl = b22["sesion"].dt.to_period("W").astype(str).to_numpy()
            ctrl_lbl = "sem"
        elif h == 20:
            grp_ctrl = b22["sesion"].dt.to_period("M").astype(str).to_numpy()
            ctrl_lbl = "mes"
        else:
            grp_ctrl = b22["sesion"].values.astype("datetime64[D]").astype(np.int64)
            ctrl_lbl = "día"
        _, t_ctrl22, _, _ = media_t_agrupado(b22["pb_bet"].to_numpy(), grp_ctrl)

        # Por anio 2022, 2023, 2024
        por_anio = {}
        for yr in (2022, 2023, 2024):
            sy = pnl_ser[pnl_ser.index.year == yr]
            por_anio[yr] = curva_stats_completa(sy)

        noche_dia = {}
        if h == 1 and "pb_noche" in b22.columns:
            mn, tn, _ = newey_west_t(b22["pb_noche"].to_numpy(), lag=1)
            md, td, _ = newey_west_t(b22["pb_dia"].to_numpy(), lag=1)
            noche_dia = {"noche_pb": mn, "noche_t": tn, "dia_pb": md, "dia_t": td}

        return {
            "sig_name": nombre_sig, "univ_name": nombre_univ, "h": h,
            "st22": st22, "st18_21": st18_21, "st_all": st_all, "por_anio": por_anio,
            "ord22_net": ord22_mean, "tam22_net": tam22_mean,
            "pb_bet22": pb_m22, "pb_tnw22": pb_tnw22, "sig_bet22": sg_m22, "sig_tnw22": sg_tnw22,
            "ctrl_lbl": ctrl_lbl, "t_ctrl22": t_ctrl22, "n_b22": n_b22,
            "noche_dia": noche_dia,
            "pnl_ser": pnl_ser, "ord_ser": ord_ser, "eur_ord_ser": eur_ord_ser,
        }

    resultados = []
    # Evaluar lectura principal (hora==300) y media diaria en ampliado, Q1 y top-400
    configs = [
        ("hora=14:30", "Ampliado", sig_h300),
        ("media día", "Ampliado", sig_mean),
        ("hora=14:30", "Q1 liquidez", sig_h300[sig_h300["quint"] == 1]),
        ("hora=14:30", "top-400", sig_h300[sig_h300["rk_liq"] <= 400]),
    ]

    log.p("### Libro diario de tramos solapados (150.000 €, 0 comisiones) y retorno por apuesta `D -> D+h` (2022-2024)")
    log.p("")
    log.p("| señal · universo | h | libro €/día | t diario libro | Sharpe | peor día | órd/día net (tam.) | apuesta pb (t NW L=h) | apuesta σ_d (t NW) | t ctrl (sem/mes) | 2022 / 2023 / 2024 (€/día) | 2018-2021 €/día |")
    log.p("|---|---|---|---|---|---|---|---|---|---|---|---|")

    for sname, uname, sdf in configs:
        for h in (1, 5, 20):
            r = _evaluar_horizonte(sdf, h, sname, uname)
            resultados.append(r)
            s22 = r["st22"]
            pa = r["por_anio"]
            log.p(
                f"| {sname} · {uname} | {h}d | {s22['media']:+.1f} € | {s22['t']:.2f} | {s22['sharpe']:+.2f} | "
                f"{s22['peor']:+.0f} € ({s22['peor_dt']}) | {r['ord22_net']:.1f} ({r['tam22_net']:.0f} €) | "
                f"{r['pb_bet22']:+.2f} ({r['pb_tnw22']:.2f}) | {r['sig_bet22']:+.4f} ({r['sig_tnw22']:.2f}) | "
                f"{r['t_ctrl22']:.2f} ({r['ctrl_lbl']}) | "
                f"{pa[2022]['media']:+.0f} / {pa[2023]['media']:+.0f} / {pa[2024]['media']:+.0f} | "
                f"{r['st18_21']['media']:+.1f} € |"
            )

    # Desglose gratis Noche vs Dia en h = 1
    log.p("")
    log.p("### Corte gratis en `h = 1` sesión: Noche (`Close_D -> Open_{D+1}`) vs Día (`Open_{D+1} -> Close_{D+1}`), 2022-2024")
    log.p("")
    log.p("| señal · universo | total 1d pb (t NW) | Noche `Close_D -> Open_{D+1}` pb (t NW) | Día `Open_{D+1} -> Close_{D+1}` pb (t NW) |")
    log.p("|---|---|---|---|")
    for r in resultados:
        if r["h"] == 1 and r["noche_dia"]:
            nd = r["noche_dia"]
            log.p(f"| {r['sig_name']} · {r['univ_name']} | {r['pb_bet22']:+.2f} pb ({r['pb_tnw22']:.2f}) | "
                  f"{nd['noche_pb']:+.2f} pb ({nd['noche_t']:.2f}) | {nd['dia_pb']:+.2f} pb ({nd['dia_t']:.2f}) |")

    # Tambien 2018-2024 completo para lectura principal (hora=14:30, Ampliado)
    log.p("")
    log.p("### Serie completa 2018-2024 (`hora=14:30` · Ampliado)")
    log.p("")
    log.p("| h | sesiones | media €/día | sd €/día | t diario | Sharpe | días < -1.000 € | días < -2.000 € | peor día |")
    log.p("|---|---|---|---|---|---|---|---|---|")
    for r in resultados:
        if r["sig_name"] == "hora=14:30" and r["univ_name"] == "Ampliado":
            sa = r["st_all"]
            log.p(f"| {r['h']}d | {sa['n_dias']} | {sa['media']:+.1f} € | {sa['sd']:.1f} € | {sa['t']:.2f} | "
                  f"{sa['sharpe']:+.2f} | {sa['n_m1']} ({sa['pct_m1']:.2f}%) | {sa['n_m2']} | {sa['peor']:+.0f} € ({sa['peor_dt']}) |")

    # Regla de muerte preregistrada Bloque 4
    # Comprobar si algun horizonte (1, 5, 20) en lectura principal (hora=14:30 o media dia, Ampliado / Q1 / top-400) cumple:
    # libro > +35 EUR/dia Y t diario libro >= 2.30 Y t Newey-West HAC (L=h) >= 2.30
    cumplen = []
    for r in resultados:
        s22 = r["st22"]
        ok_r = (
            np.isfinite(s22["media"]) and s22["media"] > 35.0
            and np.isfinite(s22["t"]) and s22["t"] >= LISTON_14
            and np.isfinite(r["pb_tnw22"]) and r["pb_tnw22"] >= LISTON_14
        )
        if ok_r:
            cumplen.append(f"{r['sig_name']}·{r['univ_name']}·{r['h']}d")
    muere = len(cumplen) == 0

    log.p("")
    log.p("### Veredicto Bloque 4 — Prueba n.º 14 (regla de muerte preregistrada, 2022-2024)")
    log.p("")
    log.p(f"- Criterio: en 2022-2024, algún horizonte (`1, 5, 20` sesiones) debe cumplir a la vez: libro diario `> +35,0 €/día`, `t` diario libro `>= {LISTON_14:.2f}` y `t` Newey-West HAC (`L=h`) `>= {LISTON_14:.2f}`.")
    log.p(f"- Horizontes que cumplen: **{cumplen if cumplen else 'NINGUNO'}**.")
    log.p(f"- **Veredicto Bloque 4 (Prueba n.º 14): {'MUERE' if muere else 'PASA'}**")
    log.p(f"- Tiempo Bloque 4: {time.time() - t0:.1f} s")
    log.p("")

    # Elegir mejor horizonte en 2018-2021 (estrictamente causal!) en lectura principal Ampliado para Bloque 3
    amp_h300 = [r for r in resultados if r["sig_name"] == "hora=14:30" and r["univ_name"] == "Ampliado"]
    best_b4_18_21 = max(amp_h300, key=lambda r: r["st18_21"]["media"] if np.isfinite(r["st18_21"]["media"]) else -1e9)

    return {
        "resultados": [
            {k: v for k, v in r.items() if k not in ("pnl_ser", "ord_ser", "eur_ord_ser")}
            for r in resultados
        ],
        "muere": muere,
        "cumplen": cumplen,
        "best_b4_18_21_obj": best_b4_18_21,
    }


# =============================================================================
# BLOQUE 3 — CARTERA COMBINADA BAJO TOPE ESTRICTO DE 150.000 EUR (PRUEBA N.º 13)
# =============================================================================

def correr_bloque3(oos: pd.DataFrame, res_b2: dict, res_b4: dict, log: Log) -> dict:
    t0 = time.time()
    log.p("")
    log.p("---")
    log.p("")
    log.p(f"## Bloque 3 (Prueba n.º 13, listón |t| = {LISTON_13:.2f}; motor.listón(13) = {listón(13):.2f}) — Cartera combinada bajo tope estricto de 150.000 €")
    log.p("")

    u = oos.copy()
    u["sc_lgbm"] = u["pred_lgbm"]
    u["sc_ridge"] = u["pred_ridge"]
    u["sc_zsem"] = -u["z_menos_sem"]
    u["sc_mv"] = u["mv_1"] + u["mv_2_5"]
    u["sc_ra_sem"] = -u["res_ayer_menos_sem"]

    # Pata 6: mejor corte por grupo del Bloque 2 elegido ESTRICTAMENTE en 2018-2021
    ref_18_21 = res_b2["oos_18_21"]["pred_lgbm"]
    cand_b2 = [
        (k, v) for k, v in res_b2["oos_18_21"].items()
        if k != "pred_lgbm" and np.isfinite(v["eur"])
    ]
    best_b2_col, best_b2_18 = max(cand_b2, key=lambda kv: kv[1]["eur"])
    b2_supera_18_21 = (best_b2_18["eur"] > ref_18_21["eur"]) and (best_b2_18["eur"] > 0.0)
    u["sc_b2"] = u[best_b2_col]

    # Pata 7: mejor horizonte largo del Bloque 4 elegido ESTRICTAMENTE en 2018-2021
    best_b4_obj = res_b4["best_b4_18_21_obj"]
    b4_pos_18_21 = np.isfinite(best_b4_obj["st18_21"]["media"]) and (best_b4_obj["st18_21"]["media"] > 0.0)

    todas_ses = pd.DatetimeIndex(sorted(u["sesion"].unique()))
    intra_legs_def = [
        ("1. pred_lgbm (60m)", "sc_lgbm", True),
        ("2. pred_ridge (60m)", "sc_ridge", True),
        ("3. -z_menos_sem (60m)", "sc_zsem", True),
        ("4. mv_1+mv_2_5 (60m)", "sc_mv", True),
        ("5. -res_ayer_menos_sem (diaria)", "sc_ra_sem", True),
        (f"6. mejor Bloque 2 ({best_b2_col})", "sc_b2", b2_supera_18_21),
    ]

    leg_decs = {}
    leg_daily = {}
    leg_info = {}

    log.p("### 1. Patas candidatas por separado (referencia 150.000 €/hora o libro, 0 comisiones) y selección causal (2018-2021)")
    log.p("")
    log.p("| pata candidata | 2018-2021 €/día (t) | ¿entra (regla causal)? | 2022-2024 €/día (t) | 2022-2024 Sharpe | 2022-2024 peor día | 2022 / 2023 / 2024 (€/día) |")
    log.p("|---|---|---|---|---|---|---|")

    selected_intra = []
    for lname, scol, extra_cond in intra_legs_def:
        dec = asignar_deciles_grupo(u["gsh"].to_numpy(), u[scol].to_numpy(), min_n=20)
        sh = evaluar_sh_desde_deciles(u, dec)
        dia = sh.groupby("sesion")["eur_res"].sum().reindex(todas_ses, fill_value=0.0)
        st18 = curva_stats_completa(dia[dia.index.year < 2022])
        st22 = curva_stats_completa(dia[dia.index.year >= 2022])
        entra = bool(extra_cond and np.isfinite(st18["media"]) and st18["media"] > 0.0)
        if entra:
            selected_intra.append((lname, scol))
        leg_decs[scol] = dec
        leg_daily[lname] = dia
        y22 = float(dia[dia.index.year == 2022].mean())
        y23 = float(dia[dia.index.year == 2023].mean())
        y24 = float(dia[dia.index.year == 2024].mean())
        motivo = "**SÍ**" if entra else ("no (no superó único en 18-21)" if not extra_cond else "no (<=0 en 18-21)")
        log.p(f"| {lname} | {st18['media']:+.1f} € ({st18['t']:.2f}) | {motivo} | "
              f"{st22['media']:+.1f} € ({st22['t']:.2f}) | {st22['sharpe']:+.2f} | "
              f"{st22['peor']:+.0f} € ({st22['peor_dt']}) | {y22:+.0f} / {y23:+.0f} / {y24:+.0f} |")
        leg_info[lname] = {"entra": entra, "st18": st18, "st22": st22}

    # Pata 7 (Bloque 4)
    b4_name = f"7. mejor Bloque 4 (h={best_b4_obj['h']}d)"
    dia_b4 = best_b4_obj["pnl_ser"].reindex(todas_ses, fill_value=0.0)
    st18_b4 = curva_stats_completa(dia_b4[dia_b4.index.year < 2022])
    st22_b4 = curva_stats_completa(dia_b4[dia_b4.index.year >= 2022])
    leg_daily[b4_name] = dia_b4
    y22_4 = float(dia_b4[dia_b4.index.year == 2022].mean())
    y23_4 = float(dia_b4[dia_b4.index.year == 2023].mean())
    y24_4 = float(dia_b4[dia_b4.index.year == 2024].mean())
    log.p(f"| {b4_name} | {st18_b4['media']:+.1f} € ({st18_b4['t']:.2f}) | {'**SÍ**' if b4_pos_18_21 else 'no (<=0 en 18-21)'} | "
          f"{st22_b4['media']:+.1f} € ({st22_b4['t']:.2f}) | {st22_b4['sharpe']:+.2f} | "
          f"{st22_b4['peor']:+.0f} € ({st22_b4['peor_dt']}) | {y22_4:+.0f} / {y23_4:+.0f} / {y24_4:+.0f} |")
    leg_info[b4_name] = {"entra": bool(b4_pos_18_21), "st18": st18_b4, "st22": st22_b4}

    # 2. Matriz completa de correlaciones dia a dia (2022-2024 y 2018-2024)
    pnl_df = pd.DataFrame(leg_daily)
    short_names = [f"P{i+1}" for i in range(len(pnl_df.columns))]
    corr22 = pnl_df[pnl_df.index.year >= 2022].corr()
    corr_all = pnl_df.corr()

    log.p("")
    log.p("### 2. Matriz de correlaciones día a día entre todas las patas candidatas (2022-2024)")
    log.p("")
    log.p("Clave: " + "; ".join(f"**{sn}** = {ln}" for sn, ln in zip(short_names, pnl_df.columns)))
    log.p("")
    log.p("| pata | " + " | ".join(short_names) + " |")
    log.p("|---|" + "|".join(["---"] * len(short_names)) + "|")
    for sn, ln in zip(short_names, pnl_df.columns):
        vals = " | ".join(f"{corr22.loc[ln, c]:+.2f}" for c in pnl_df.columns)
        log.p(f"| **{sn}** | {vals} |")

    # 3. Combinacion bajo tope estricto de 150.000 EUR
    #    Esquema (A) Cartera combinada con neteo real de posiciones (1/K e inverso-vol causal)
    #    Esquema (B) Meta-ranking de patas intradia (1/K e inverso-vol causal)
    sel_all_names = [ln for ln, _ in selected_intra] + ([b4_name] if b4_pos_18_21 else [])
    sel_intra_names = [ln for ln, _ in selected_intra]
    sel_intra_cols = [sc for _, sc in selected_intra]

    def _pesos_causales(cols_names: list[str], inv_vol: bool) -> pd.DataFrame:
        K = len(cols_names)
        if not inv_vol or K == 1:
            return pd.DataFrame(1.0 / K, index=todas_ses, columns=cols_names)
        sd60 = pnl_df[cols_names].rolling(60, min_periods=20).std().shift(1)
        inv = 1.0 / sd60.replace(0.0, np.nan)
        ok_row = inv.notna().all(axis=1) & (inv.sum(axis=1) > 0)
        W = pd.DataFrame(1.0 / K, index=todas_ses, columns=cols_names)
        W.loc[ok_row] = inv.loc[ok_row].div(inv.loc[ok_row].sum(axis=1), axis=0)
        return W

    def _ordenes_neteadas_esquema_A(intra_cols: list[str], intra_names: list[str], W_df: pd.DataFrame, mask_ses: pd.Series) -> dict:
        """Neteo real de posiciones simultaneas entre patas intradia y entre horas consecutivas."""
        sub_ses = set(todas_ses[mask_ses])
        sub = u[u["sesion"].isin(sub_ses)][["sesion", "gid", "hora", "ticker"]].copy()
        idx_sub = sub.index.to_numpy()
        # Construir posicion neta en EUR por fila sumando todas las patas intradia seleccionadas
        pos_eur = np.zeros(len(sub), dtype=np.float64)
        w_map_dict = {nm: W_df[nm].to_dict() for nm in intra_names}
        ses_arr = sub["sesion"].to_numpy()

        for sc, nm in zip(intra_cols, intra_names):
            dec_s = leg_decs[sc][idx_sub]
            m10 = dec_s == 10
            m1 = dec_s == 1
            if not (m10.any() or m1.any()):
                continue
            tmp = pd.DataFrame({"gid": sub["gid"].to_numpy(), "h": sub["hora"].to_numpy(), "d": dec_s})
            n10 = tmp.groupby(["gid", "h"])["d"].transform(lambda x: (x == 10).sum()).to_numpy()
            n1 = tmp.groupby(["gid", "h"])["d"].transform(lambda x: (x == 1).sum()).to_numpy()
            w_arr = np.array([w_map_dict[nm][pd.Timestamp(s)] for s in ses_arr], dtype=np.float64)
            pos_eur[m10] += w_arr[m10] * CAPITAL_LADO / np.maximum(n10[m10], 1)
            pos_eur[m1] -= w_arr[m1] * CAPITAL_LADO / np.maximum(n1[m1], 1)

        sub["pos"] = pos_eur
        sub = sub[sub["pos"].abs() > 1e-4]
        ord_net, eur_net = [], []
        for ses, dg in sub.groupby("sesion", sort=True):
            horas = sorted(dg["hora"].unique())
            prev_h = None
            prev_p: dict[str, float] = {}
            no, ne = 0, 0.0
            for h in horas:
                dh = dg[dg["hora"] == h]
                curr = dict(zip(dh["ticker"].to_numpy(), dh["pos"].to_numpy()))
                if prev_h is None:
                    no += len(curr)
                    ne += sum(abs(v) for v in curr.values())
                elif h == prev_h + 60:
                    for tk in set(prev_p.keys()) | set(curr.keys()):
                        dfv = curr.get(tk, 0.0) - prev_p.get(tk, 0.0)
                        if abs(dfv) > 1e-4:
                            no += 1
                            ne += abs(dfv)
                else:
                    no += len(prev_p) + len(curr)
                    ne += sum(abs(v) for v in prev_p.values()) + sum(abs(v) for v in curr.values())
                prev_h, prev_p = h, curr
            no += len(prev_p)
            ne += sum(abs(v) for v in prev_p.values())
            ord_net.append(no)
            eur_net.append(ne)
        on = np.array(ord_net, dtype=np.float64)
        en = np.array(eur_net, dtype=np.float64)
        return {
            "ord_net": float(on.mean()) if len(on) else 0.0,
            "tam_net": float(en.sum() / on.sum()) if on.sum() > 0 else np.nan,
            "eur_net_dia": float(en.mean()) if len(en) else 0.0,
        }

    # Precomputar rangos [-0.5, +0.5] de las patas intradia seleccionadas para Esquema (B)
    rk_intra = {}
    for sc in sel_intra_cols:
        s = u[sc]
        rk = s.groupby(u["gsh"]).rank(method="average", na_option="keep")
        cnt = s.groupby(u["gsh"]).transform("count")
        rk_intra[sc] = ((rk - 0.5) / cnt - 0.5).fillna(0.0).to_numpy(dtype=np.float64)

    combos = []

    # Esquema (A) sobre todas las patas seleccionadas (incluye B4 si entro)
    for inv_v, w_lbl in [(False, "1/K"), (True, "inv-vol causal")]:
        W = _pesos_causales(sel_all_names, inv_v)
        pnl_c = (W * pnl_df[sel_all_names]).sum(axis=1)
        m22_s = todas_ses.year >= 2022
        ord_i = _ordenes_neteadas_esquema_A(sel_intra_cols, sel_intra_names, W, m22_s)
        ord_tot = ord_i["ord_net"]
        eur_tot = ord_i["eur_net_dia"]
        if b4_pos_18_21:
            b4_o = best_b4_obj["ord_ser"].reindex(todas_ses, fill_value=0.0)[m22_s]
            b4_e = (best_b4_obj["eur_ord_ser"].reindex(todas_ses, fill_value=0.0) * W[b4_name])[m22_s]
            ord_tot += float(b4_o.mean())
            eur_tot += float(b4_e.mean())
        tam_tot = eur_tot / ord_tot if ord_tot > 0 else np.nan
        combos.append({
            "nombre": f"A ({w_lbl}) · {len(sel_all_names)} patas (con neteo)",
            "esquema": "A", "pesos": w_lbl, "pnl": pnl_c,
            "ord_net": ord_tot, "tam_net": tam_tot, "n_patas": len(sel_all_names),
        })

    # Si B4 entro, reportar tambien A solo intradia para transparencia
    if b4_pos_18_21 and len(sel_intra_names) >= 2:
        for inv_v, w_lbl in [(False, "1/K"), (True, "inv-vol causal")]:
            W = _pesos_causales(sel_intra_names, inv_v)
            pnl_c = (W * pnl_df[sel_intra_names]).sum(axis=1)
            m22_s = todas_ses.year >= 2022
            ord_i = _ordenes_neteadas_esquema_A(sel_intra_cols, sel_intra_names, W, m22_s)
            combos.append({
                "nombre": f"A solo intradía ({w_lbl}) · {len(sel_intra_names)} patas",
                "esquema": "A_intra", "pesos": w_lbl, "pnl": pnl_c,
                "ord_net": ord_i["ord_net"], "tam_net": ord_i["tam_net"], "n_patas": len(sel_intra_names),
            })

    # Esquema (B) Meta-ranking de las patas intradia seleccionadas (1/K e inv-vol causal)
    for inv_v, w_lbl in [(False, "1/K"), (True, "inv-vol causal")]:
        W_in = _pesos_causales(sel_intra_names, inv_v)
        sc_meta = np.zeros(len(u), dtype=np.float64)
        ses_u = u["sesion"].to_numpy()
        for nm, sc in zip(sel_intra_names, sel_intra_cols):
            wm = W_in[nm].to_dict()
            wa = np.array([wm[pd.Timestamp(s)] for s in ses_u], dtype=np.float64)
            sc_meta += wa * rk_intra[sc]
        dec_m = asignar_deciles_grupo(u["gsh"].to_numpy(), sc_meta, min_n=20)
        sh_m = evaluar_sh_desde_deciles(u, dec_m)
        pnl_m = sh_m.groupby("sesion")["eur_res"].sum().reindex(todas_ses, fill_value=0.0)
        m22_u = (u["anio"] >= 2022).to_numpy()
        ord_m = calcular_ordenes_neteadas(u[m22_u], dec_m[m22_u])
        combos.append({
            "nombre": f"B meta-ranking ({w_lbl}) · {len(sel_intra_names)} patas intradía",
            "esquema": "B", "pesos": w_lbl, "pnl": pnl_m,
            "ord_net": ord_m["ord_net"], "tam_net": ord_m["tam_net"], "n_patas": len(sel_intra_names),
        })

    log.p("")
    log.p(f"### 3. Cartera combinada bajo tope estricto de 150.000 € (patas seleccionadas en 2018-2021: `{sel_all_names}`)")
    log.p("")
    log.p("| combinación (2022-2024) | €/día | sd €/día | t diario | Sharpe | días < -1.000 € (%) | días < -2.000 € | peor día | sem < -4.000 € (%) | peor semana | órd/día net (tam.) | 2022 / 2023 / 2024 (€/día) | 2018-2024 €/día (t) |")
    log.p("|---|---|---|---|---|---|---|---|---|---|---|---|---|")

    res_combos = []
    for cb in combos:
        p = cb["pnl"]
        s22 = curva_stats_completa(p[p.index.year >= 2022])
        sall = curva_stats_completa(p)
        y22 = float(p[p.index.year == 2022].mean())
        y23 = float(p[p.index.year == 2023].mean())
        y24 = float(p[p.index.year == 2024].mean())

        log.p(
            f"| {cb['nombre']} | {s22['media']:+.1f} € | {s22['sd']:.1f} € | {s22['t']:.2f} | {s22['sharpe']:+.2f} | "
            f"{s22['n_m1']} ({s22['pct_m1']:.2f}%) | {s22['n_m2']} | {s22['peor']:+.0f} € ({s22['peor_dt']}) | "
            f"{s22['n_sem_m4']} ({s22['pct_sem_m4']:.2f}%) | {s22['peor_sem']:+.0f} € ({s22['peor_sem_dt']}) | "
            f"{cb['ord_net']:.0f} ({cb['tam_net']:.0f} €) | {y22:+.0f} / {y23:+.0f} / {y24:+.0f} | "
            f"{sall['media']:+.1f} € ({sall['t']:.2f}) |"
        )
        # Regla de muerte preregistrada por combinacion
        c_eur = s22["media"] < 100.0
        c_t = s22["t"] < LISTON_13
        c_24 = y24 <= 0.0
        c_cola = (s22["pct_m1"] > 1.0) or (s22["n_m2"] > 2)
        pasa_c = not (c_eur or c_t or c_24 or c_cola)
        res_combos.append({
            "nombre": cb["nombre"], "esquema": cb["esquema"], "pesos": cb["pesos"],
            "s22": s22, "sall": sall, "y22": y22, "y23": y23, "y24": y24,
            "ord_net": cb["ord_net"], "tam_net": cb["tam_net"],
            "c_eur": c_eur, "c_t": c_t, "c_24": c_24, "c_cola": c_cola, "pasa": pasa_c,
        })

    mejor = max(res_combos, key=lambda x: x["s22"]["media"] if np.isfinite(x["s22"]["media"]) else -1e9)
    pasa_alguna = any(x["pasa"] for x in res_combos)
    muere = not pasa_alguna

    log.p("")
    log.p("### Veredicto Bloque 3 — Prueba n.º 13 (regla de muerte preregistrada, 2022-2024)")
    log.p("")
    log.p(f"- Mejor combinación por €/día en 2022-2024: **{mejor['nombre']}** (`{mejor['s22']['media']:+.1f} €/día`, `t = {mejor['s22']['t']:.2f}`, `2024 = {mejor['y24']:+.1f} €/día`, días < -1.000 €: `{mejor['s22']['pct_m1']:.2f}%`, días < -2.000 €: `{mejor['s22']['n_m2']}`).")
    log.p("| condición de muerte sobre la mejor combinación (2022-2024) | resultado | ¿muere por esta? |")
    log.p("|---|---|---|")
    log.p(f"| `< +100,0 €/día` brutos | `{mejor['s22']['media']:+.1f} €/día` | {'**SÍ**' if mejor['c_eur'] else 'no'} |")
    log.p(f"| `t` diario `< {LISTON_13:.2f}` | `t = {mejor['s22']['t']:.2f}` | {'**SÍ**' if mejor['c_t'] else 'no'} |")
    log.p(f"| `<= 0 €/día` en 2024 | `{mejor['y24']:+.1f} €/día` | {'**SÍ**' if mejor['c_24'] else 'no'} |")
    log.p(f"| cola rota (`> 1,0%` días < -1.000 € o `> 2` días < -2.000 €) | `{mejor['s22']['pct_m1']:.2f}%` y `{mejor['s22']['n_m2']}` días | {'**SÍ**' if mejor['c_cola'] else 'no'} |")
    log.p("")
    log.p(f"**Veredicto Bloque 3 (Prueba n.º 13): {'MUERE' if muere else 'PASA'}**")
    log.p(f"- Tiempo Bloque 3: {time.time() - t0:.1f} s")
    log.p("")

    return {
        "patas_seleccionadas": sel_all_names,
        "best_b2_18_21": best_b2_col,
        "b2_supera_18_21": b2_supera_18_21,
        "best_b4_h": best_b4_obj["h"],
        "b4_pos_18_21": b4_pos_18_21,
        "corr22": corr22.to_dict(),
        "combos": res_combos,
        "mejor": mejor,
        "muere": muere,
    }


# =============================================================================
# MAIN
# =============================================================================

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tabla", type=str, default=TABLA_028)
    ap.add_argument("--salida", type=str, default=SALIDA_MD)
    ap.add_argument("--json", type=str, default=SALIDA_JSON)
    args = ap.parse_args()

    t_ini = time.time()
    log = Log(args.salida)
    log.p("# 028 — Control §0 + Cuatro piezas OHLCV (Pruebas n.º 11, 12, 13 y 14)")
    log.p("")

    # §0.1 Control de linea base sobre 026 con hueco_noche arreglado
    ctrl026 = correr_control_026(log)

    # Cargar tabla ampliada limpia 028
    log.p("## §0.2 Tabla ampliada limpia `028_tabla_intradia_ampliada.parquet` y Puerta de calibración")
    log.p("")
    df = pd.read_parquet(args.tabla)
    df = preparar_df_intradia(df)
    m22 = df["anio"] >= 2022
    log.p(f"- Tabla cargada: `{args.tabla}`")
    log.p(f"- Filas elegibles: **{len(df):,}** | Acciones: **{df['ticker'].nunique()}** | Sesiones: **{df['sesion'].nunique()}** (2022-2024: {df.loc[m22, 'sesion'].nunique()})")
    log.p(f"- Rango de fechas: `{df['sesion'].min().date()}` a `{df['sesion'].max().date()}`")
    log.p(f"- Mediana `sig_h`: {df['sig_h'].median()*100:.3f}% (1 σ_h ≈ {df['sig_h'].median()*1e4:.1f} pb)")
    log.p("")

    # Puerta de calibracion obligatoria (semilla 0, aborta si |t| >= 2.00)
    rng = np.random.default_rng(0)
    s_rand = rng.choice(np.array([-1.0, 1.0]), size=len(df))
    m_cal, t_cal, n_cal, n_ses_cal = media_t_agrupado(s_rand * df["A_y_s60"].to_numpy(), df["gid"].to_numpy())
    u_rand = np.random.default_rng(0).random(len(df))
    dec_rand = asignar_deciles_grupo(df["gsh"].to_numpy(), u_rand, min_n=20)
    sh_rand = evaluar_sh_desde_deciles(df, dec_rand)
    m_rls, t_rls, n_sh_rls, _ = media_t_agrupado(sh_rand["sig60"].to_numpy(), sh_rand["gid"].to_numpy())

    pasa_cal = bool(np.isfinite(t_cal) and abs(t_cal) < 2.0)
    log.p("| prueba de calibración sobre `028` (semilla 0) | n | sesiones | pago (σ_h) | t agrupado por sesión | estado |")
    log.p("|---|---|---|---|---|---|")
    log.p(f"| signo aleatorio {{-1, +1}} × `A_y_s60` (puerta obligatoria, aborta si `|t| >= 2,00`) | {n_cal:,} | {n_ses_cal} | {m_cal:+.5f} | {t_cal:.2f} | {'**PASA**' if pasa_cal else '**ABORTA**'} |")
    log.p(f"| cartera D10 − D1 con orden aleatorio (complementario) | {n_sh_rls:,} sh | {n_ses_cal} | {m_rls:+.5f} | {t_rls:.2f} | descriptivo |")
    log.p("")

    if not pasa_cal:
        log.p("**ABORTADO EN CALIBRACIÓN**: `|t| >= 2,00`. No se entrenan los bloques 1-4.")
        log.save()
        sys.exit(2)

    # Preparar matriz X (30 rangos causales por sesion-hora)
    t_f0 = time.time()
    X_mat = transformar_rangos_sh(df, COLS_30)
    assert X_mat.shape == (len(df), 30) and np.isfinite(X_mat).all()
    print(f"[{time.time()-t_ini:.1f}s] Matriz X (30 rangos) lista en {time.time()-t_f0:.1f}s", flush=True)

    # Entrenar LightGBM unico y Ridge sobre tabla ampliada
    df, imp_lgbm = entrenar_base_ampliada(df, X_mat, log)

    # Construir matriz de residuos diarios causales para clustering del Bloque 2
    spy_d = leer_diario_limpio("SPY")
    rspy_d = np.log(spy_d["Close"].astype(float)).diff()
    res_dict = {}
    for tk in sorted(df["ticker"].unique()):
        d = leer_diario_limpio(tk)
        c = d["Close"].astype(float)
        r_d = np.log(c).diff()
        rs_al = rspy_d.reindex(c.index)
        beta_d = (r_d.rolling(60).cov(rs_al) / rs_al.rolling(60).var()).shift(1)
        res_dict[tk] = r_d - beta_d * rs_al
    res_diario = pd.DataFrame(res_dict).sort_index()

    # Bloque 1 (Prueba n.º 11)
    oos = df[df["anio"].isin(ANIOS_WF)].copy()
    res_b1 = analizar_bloque1(oos, ctrl026, log)

    # Bloque 2 (Prueba n.º 12)
    df, res_b2 = entrenar_y_analizar_bloque2(df, X_mat, res_diario, log)
    oos = df[df["anio"].isin(ANIOS_WF)].copy()

    # Bloque 4 (Prueba n.º 14) — se calcula antes del Bloque 3 para alimentar su pata #7 si pasa 2018-2021
    res_b4 = correr_bloque4(oos, log)

    # Bloque 3 (Prueba n.º 13)
    res_b3 = correr_bloque3(oos, res_b2, res_b4, log)

    # Tabla resumen final de una linea por pieza
    log.p("")
    log.p("---")
    log.p("")
    log.p("## Resumen final — Una línea por pieza (2022-2024, bruto 0 comisiones, capital 150.000 €)")
    log.p("")
    log.p("| pieza (n.º prueba, listón) | tramo / horizonte ganador | pago bruto (pb y σ) | t (método SE) | órd/día neteadas | tamaño medio orden | €/día brutos (150k) | peor día | veredicto |")
    log.p("|---|---|---|---|---|---|---|---|---|")

    # Fila Bloque 1
    q1 = res_b1["ge5"]["tramos"]["Q1 (menos líquido)"]
    log.p(f"| 1. Escalera de liquidez (n.º 11, {LISTON_11:.2f}) | Q1 dentro (`Close>=5$`) | {q1['b_pb']:+.2f} pb / {q1['b_sig']:+.4f} σ_h | {q1['b_tsig']:.2f} (sesión; pb {q1['b_tpb']:.2f}) | {q1['b_ord_net']:.0f} | {q1['b_tam_net']:.0f} € | {q1['b_eur']:+.1f} € | {q1['b_peor']:+.0f} € | **{'MUERE' if res_b1['muere'] else 'PASA'}** |")

    # Fila Bloque 2 (mejor corte por pb)
    b2_cands = [res_b2["ampliado"][k] for k in ("pred_grp_q", "pred_grp_q_std", "pred_grp_c", "pred_grp_c_std", "pred_grp_h")]
    b2_best = max(b2_cands, key=lambda x: x["pb"] if np.isfinite(x["pb"]) else -1e9)
    log.p(f"| 2. Modelos por grupo (n.º 12, {LISTON_12:.2f}) | {b2_best['name']} | {b2_best['pb']:+.2f} pb / {b2_best['sig']:+.4f} σ_h | {b2_best['tsig']:.2f} (sesión; Δt {b2_best['tdpb']:.2f}) | {b2_best['ord_net']:.0f} | {b2_best['tam_net']:.0f} € | {b2_best['eur']:+.1f} € | {b2_best['peor']:+.0f} € | **{'MUERE' if res_b2['muere'] else 'PASA'}** |")

    # Fila Bloque 3
    m3 = res_b3["mejor"]
    pb_m3 = m3["s22"]["media"] / CAPITAL_TOTAL * 1e4
    log.p(f"| 3. Cartera combinada (n.º 13, {LISTON_13:.2f}) | {m3['nombre']} | {pb_m3:+.2f} pb/día | {m3['s22']['t']:.2f} (diario) | {m3['ord_net']:.0f} | {m3['tam_net']:.0f} € | {m3['s22']['media']:+.1f} € | {m3['s22']['peor']:+.0f} € | **{'MUERE' if res_b3['muere'] else 'PASA'}** |")

    # Fila Bloque 4 (mejor configuracion por EUR/dia)
    b4_best = max(res_b4["resultados"], key=lambda r: r["st22"]["media"] if np.isfinite(r["st22"]["media"]) else -1e9)
    log.p(f"| 4. Horizontes 1/5/20d (n.º 14, {LISTON_14:.2f}) | {b4_best['sig_name']}·{b4_best['univ_name']}·{b4_best['h']}d | {b4_best['pb_bet22']:+.2f} pb / {b4_best['sig_bet22']:+.4f} σ_d | {b4_best['st22']['t']:.2f} (libro) / {b4_best['pb_tnw22']:.2f} (NW L={b4_best['h']}) | {b4_best['ord22_net']:.1f} | {b4_best['tam22_net']:.0f} € | {b4_best['st22']['media']:+.1f} € | {b4_best['st22']['peor']:+.0f} € | **{'MUERE' if res_b4['muere'] else 'PASA'}** |")

    log.p("")
    log.p(f"Tiempo total de `028_cuatro_piezas.py`: **{time.time() - t_ini:.1f} s**")
    log.save()

    out_json = {
        "ctrl026": ctrl026,
        "calibracion": {"m": m_cal, "t": t_cal, "n": n_cal, "n_ses": n_ses_cal, "pasa": pasa_cal, "m_rls": m_rls, "t_rls": t_rls},
        "imp_lgbm_top10": imp_lgbm.head(10).to_dict(orient="records"),
        "bloque1": res_b1,
        "bloque2": res_b2,
        "bloque3": res_b3,
        "bloque4": {k: v for k, v in res_b4.items() if k != "best_b4_18_21_obj"},
        "tiempo_s": round(time.time() - t_ini, 1),
    }
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out_json, f, indent=2, ensure_ascii=False, default=str)
    print(f"Salida guardada en {args.salida} y {args.json}", flush=True)


if __name__ == "__main__":
    main()
