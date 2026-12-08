"""027 — Seccion 0: Auditoria y correccion de `hueco_noche` en `026_tabla_intradia_v2.parquet`
y control de cuanto sobrevive de `res_011` (top-400) sin la fuga de splits 2024-2026.

- Corta todos los `daily.parquet` en <= 2024-05-31 al leerlos.
- Calcula `hueco_noche_limpio = log(Open_daily(D) / Close_daily(D-1))` integramente dentro
  de `daily.parquet` limpio (ajustes AAPL < 2020-08-31, KDP < 2018-07-10, MBI < 2023-12-26).
- Sobreescribe `hueco_noche` en `bitacora/contrastes/026_tabla_intradia_v2.parquet`.
- Re-evalua el LightGBM walk-forward anual (2018..2024, embargo 5 sesiones) sobre top-400
  con exactamente los hiperparametros de `026_paso0_y_modelos.py` (`res_011`: n_est=300,
  subsample=0.5, reg_lambda=0, random_state=0) y tambien con los especificados en la
  version afilada del encargo (n_est=200, subsample=0.8, reg_lambda=10.0, random_state=42),
  mas Ridge(alpha=1000.0) como referencia rapida.

Guarda salida literal en: `bitacora/contrastes/027_pieza0_control_hueco.salida.md`
"""
from __future__ import annotations

import glob
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.linear_model import Ridge

sys.path.insert(0, "/opt/lab")
from criba.motor import TRAMOS_MALOS, ols_agrupado  # noqa: E402

R = "/opt/lopez_prado/src/machine_learning/data/raw_stocks"
TABLA_026 = "/opt/lab/bitacora/contrastes/026_tabla_intradia_v2.parquet"
SALIDA_MD = "/opt/lab/bitacora/contrastes/027_pieza0_control_hueco.salida.md"
HASTA = pd.Timestamp("2024-05-31")
CAPITAL_HORA = 150000.0
ANIOS_WF = (2018, 2019, 2020, 2021, 2022, 2023, 2024)
EMBARGO_SESIONES = 5

AAPL_SPLIT = pd.Timestamp("2020-08-31")
KDP_DIV = pd.Timestamp("2018-07-10")
KDP_FAC = 1.0 - 103.75 / 123.66
MBI_DIV = pd.Timestamp("2023-12-26")
MBI_FAC = 1.0 - 8.00 / 14.19

COLS_30 = [
    "z", "vrel", "sig_h", "beta", "r_spy_win",
    "z30", "z15", "z5", "acel",
    "z_desde_apertura", "r_spy_desde_apertura",
    "dist_vwap", "pos_rango_dia", "vrel_5m",
    "vol_realizada_15_60", "rango_ventana",
    "liq", "res_ayer", "hueco_noche",
    "mv_1", "mv_2_5", "mv_6_20", "mv_vrel_1",
    "mv_bvc_1", "mv_bvc_5", "bvc_d1", "bvc_d5",
    "z_sem", "z_menos_sem", "vrel_sem",
]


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
    elif t == "MBI":
        m = d.index < MBI_DIV
        if m.any():
            d.loc[m, ["Open", "High", "Low", "Close"]] = d.loc[m, ["Open", "High", "Low", "Close"]] * MBI_FAC
    return d


def media_t_agrupado(y: np.ndarray, grupos: np.ndarray):
    ok = np.isfinite(y)
    y = y[ok].astype(np.float64)
    g = grupos[ok]
    if len(y) < 10:
        return np.nan, np.nan, int(len(y)), int(len(np.unique(g)))
    b, t = ols_agrupado(y, np.ones((len(y), 1), dtype=np.float64), g)
    return float(b[0]), float(t[0]), int(len(y)), int(len(np.unique(g)))


def asignar_deciles_sh(gsh: np.ndarray, score: np.ndarray, min_n: int = 20) -> np.ndarray:
    dec = np.zeros(len(score), dtype=np.int8)
    ok = np.isfinite(score)
    if not ok.any():
        return dec
    sub = pd.DataFrame({"gsh": gsh[ok], "sc": score[ok], "idx": np.flatnonzero(ok)})
    cnt = sub.groupby("gsh")["sc"].transform("size").to_numpy()
    rk = sub.groupby("gsh")["sc"].rank(method="first", ascending=True).to_numpy()
    d = np.floor((rk - 1.0) * 10.0 / cnt).astype(np.int8) + 1
    d = np.clip(d, 1, 10)
    d = np.where(cnt >= min_n, d, 0)
    dec[sub["idx"].to_numpy()] = d
    return dec


def transformar_rangos_sh(df: pd.DataFrame, cols: list[str]) -> np.ndarray:
    X = np.empty((len(df), len(cols)), dtype=np.float64)
    gsh = df["gsh"]
    for j, c in enumerate(cols):
        s = df[c].replace([np.inf, -np.inf], np.nan)
        rk = s.groupby(gsh).rank(method="average", na_option="keep")
        cnt = s.groupby(gsh).transform("count")
        X[:, j] = ((rk - 0.5) / cnt - 0.5).fillna(0.0).to_numpy(dtype=np.float64)
    return X


def eval_oos(oos: pd.DataFrame, pred: np.ndarray) -> dict:
    dec = asignar_deciles_sh(oos["gsh"].to_numpy(), pred, min_n=20)
    tmp = oos[["gsh", "gid", "sesion", "anio", "y_s60", "r_res_pb_s60", "r_acc_pb_s60", "liq", "fuente", "A_y_s60"]].copy()
    tmp["dec"] = dec
    tmp["side"] = np.where(dec == 10, 1.0, np.where(dec == 1, -1.0, 0.0))

    d10 = tmp[tmp["dec"] == 10].groupby("gsh").agg(
        y60=("y_s60", "mean"), pb_res=("r_res_pb_s60", "mean"), pb_ls=("r_acc_pb_s60", "mean"),
        gid=("gid", "first"), sesion=("sesion", "first"), anio=("anio", "first"),
    )
    d1 = tmp[tmp["dec"] == 1].groupby("gsh").agg(
        y60=("y_s60", "mean"), pb_res=("r_res_pb_s60", "mean"), pb_ls=("r_acc_pb_s60", "mean"),
    )
    com = d10.index.intersection(d1.index)
    sh = pd.DataFrame({
        "gid": d10.loc[com, "gid"],
        "sesion": d10.loc[com, "sesion"],
        "anio": d10.loc[com, "anio"],
        "sig60": (d10.loc[com, "y60"] - d1.loc[com, "y60"]) / 2.0,
        "pb_res": (d10.loc[com, "pb_res"] - d1.loc[com, "pb_res"]) / 2.0,
        "pb_ls": (d10.loc[com, "pb_ls"] - d1.loc[com, "pb_ls"]) / 2.0,
    })
    sh["eur_res"] = CAPITAL_HORA * (sh["pb_res"] / 1e4)

    out = {}
    for key, m in [
        ("2022-2024", sh["anio"] >= 2022),
        ("2018-2021", sh["anio"] < 2022),
        ("2018-2024", np.ones(len(sh), dtype=bool)),
        ("2022", sh["anio"] == 2022),
        ("2023", sh["anio"] == 2023),
        ("2024", sh["anio"] == 2024),
    ]:
        s = sh[m]
        ms, ts, nsh, nses = media_t_agrupado(s["sig60"].to_numpy(), s["gid"].to_numpy())
        mp, tp, _, _ = media_t_agrupado(s["pb_res"].to_numpy(), s["gid"].to_numpy())
        ml, tl, _, _ = media_t_agrupado(s["pb_ls"].to_numpy(), s["gid"].to_numpy())
        eur_d = s.groupby("sesion")["eur_res"].sum()
        out[key] = {
            "sig": ms, "t": ts, "pb": mp, "t_pb": tp, "pb_ls": ml,
            "eur_d": float(eur_d.mean()) if len(eur_d) else np.nan,
            "nses": nses,
        }

    # Terciles de liquidez en 2022-2024 (D10-D1 dentro de cada tercil + pago apuesta)
    t22 = tmp[tmp["anio"] >= 2022].copy()
    t22["A_pb"] = t22["r_res_pb_s60"] - t22.groupby("gsh")["r_res_pb_s60"].transform("mean")
    rk = t22.groupby("gsh")["liq"].rank(method="first", ascending=True).to_numpy()
    cnt = t22.groupby("gsh")["liq"].transform("count").to_numpy()
    terc = np.clip(np.floor((rk - 1.0) * 3.0 / cnt).astype(np.int8) + 1, 1, 3)
    t22["terc"] = terc
    out["terc_22"] = {}
    for tv in (1, 2, 3):
        sub_t = t22[t22["terc"] == tv]
        ap = sub_t[sub_t["side"] != 0.0]
        ma, ta, _, _ = media_t_agrupado((ap["side"] * ap["A_y_s60"]).to_numpy(), ap["gid"].to_numpy())
        pa, tpa, _, _ = media_t_agrupado((ap["side"] * ap["A_pb"]).to_numpy(), ap["gid"].to_numpy())
        # D10-D1 recalculado dentro del tercil
        dec_it = asignar_deciles_sh(sub_t["gsh"].to_numpy(), pred[oos["anio"].to_numpy() >= 2022][t22["terc"].to_numpy() == tv], min_n=10)
        sub_it = sub_t.copy()
        sub_it["dec_it"] = dec_it
        g10 = sub_it[sub_it["dec_it"] == 10].groupby("gsh").agg(y=("y_s60", "mean"), pb=("r_res_pb_s60", "mean"), gid=("gid", "first"))
        g1 = sub_it[sub_it["dec_it"] == 1].groupby("gsh").agg(y=("y_s60", "mean"), pb=("r_res_pb_s60", "mean"))
        cc = g10.index.intersection(g1.index)
        mit, tit, _, _ = media_t_agrupado(((g10.loc[cc, "y"] - g1.loc[cc, "y"]) / 2.0).to_numpy(), g10.loc[cc, "gid"].to_numpy())
        pit, tpit, _, _ = media_t_agrupado(((g10.loc[cc, "pb"] - g1.loc[cc, "pb"]) / 2.0).to_numpy(), g10.loc[cc, "gid"].to_numpy())
        out["terc_22"][tv] = {"ap_sig": ma, "ap_t": ta, "ap_pb": pa, "it_sig": mit, "it_t": tit, "it_pb": pit, "it_tpb": tpit}

    return out


def main():
    t0 = time.time()
    log = Log(SALIDA_MD)
    log.p("# 027 — Sección 0: Auditoría y corrección del bug de `hueco_noche` + control de `res_011`")
    log.p("")

    df = pd.read_parquet(TABLA_026)
    df["sesion"] = pd.to_datetime(df["sesion"]).dt.normalize()
    assert df["sesion"].max() <= HASTA, "Fuga de fecha > 2024-05-31 en 026!"
    df["anio"] = df["sesion"].dt.year

    # 1. Auditar estado ANTES de corregir
    hn_old = df["hueco_noche"].to_numpy(dtype=np.float64)
    m22 = (df["anio"] >= 2022).to_numpy()
    bad_all = np.abs(hn_old) > 0.25
    bad_22 = bad_all & m22
    bad_tickers = sorted(df.loc[bad_all, "ticker"].unique())

    log.p("## 1. Diagnóstico del bug de `hueco_noche` en `026_tabla_intradia_v2.parquet`")
    log.p("")
    log.p(f"- Filas totales: **{len(df):,}** ({df['ticker'].nunique()} tickers)")
    log.p(f"- ANTES de corregir: `|hueco_noche| > 0,25` en **{int(bad_all.sum()):,}** filas "
          f"(**{bad_all.mean()*100:.2f}%** del total; **{int(bad_22.sum()):,}** filas = **{bad_22.sum()/m22.sum()*100:.2f}%** en 2022-2024), "
          f"afectando a **{len(bad_tickers)}** tickers; rango `[{np.nanmin(hn_old):+.3f}, {np.nanmax(hn_old):+.3f}]`.")

    # 2. Calcular hueco_noche limpio integramente dentro de daily.parquet (<= 2024-05-31)
    t_fix = time.time()
    tickers_026 = sorted(df["ticker"].unique())
    gap_frames = []
    for tk in tickers_026:
        d = arreglar_diario(tk, leer_diario(f"{R}/{tk}/daily.parquet"))
        o = d["Open"].astype(float)
        c_prev = d["Close"].astype(float).shift(1)
        ok = (o > 0) & (c_prev > 0)
        gap = pd.Series(np.nan, index=d.index, dtype=np.float64)
        gap.loc[ok] = np.log(o.loc[ok] / c_prev.loc[ok])
        gap_frames.append(pd.DataFrame({"ticker": tk, "sesion": d.index, "hueco_limpio": gap.to_numpy()}))
    gap_df = pd.concat(gap_frames, ignore_index=True)

    df = df.merge(gap_df, on=["ticker", "sesion"], how="left")
    assert df["hueco_limpio"].notna().mean() > 0.999, "Demasiados NaN en hueco_limpio!"

    hn_new = df["hueco_limpio"].to_numpy(dtype=np.float64)
    bad_new_all = np.abs(hn_new) > 0.25
    bad_new_22 = bad_new_all & m22
    log.p(f"- DESPUÉS de corregir con `log(Open_daily / Close_daily.shift(1))` ({time.time()-t_fix:.1f}s): "
          f"`|hueco_noche| > 0,25` en **{int(bad_new_all.sum()):,}** filas "
          f"(**{bad_new_all.mean()*100:.4f}%** del total; **{int(bad_new_22.sum()):,}** filas = **{bad_new_22.sum()/m22.sum()*100:.4f}%** en 2022-2024); "
          f"rango `[{np.nanmin(hn_new):+.3f}, {np.nanmax(hn_new):+.3f}]`, NaN = {int(np.isnan(hn_new).sum())}.")

    # Sobreescribir en 026_tabla_intradia_v2.parquet
    df["hueco_noche"] = df["hueco_limpio"]
    df_save = df.drop(columns=["hueco_limpio", "anio"])
    df_save.to_parquet(TABLA_026, index=False)
    log.p(f"- Sobreescrito `hueco_noche` limpio en `{TABLA_026}`.")
    log.p("")

    # 3. Preparar control sobre top-400 con hueco_noche corregido
    df = df.sort_values(["sesion", "hora", "ticker"], kind="mergesort").reset_index(drop=True)
    df["gid"] = df["sesion"].values.astype("datetime64[D]").astype(np.int64)
    df["gsh"] = df["gid"] * 1000 + df["hora"].astype(np.int64)
    df["A_y_s60"] = df["y_s60"] - df.groupby("gsh")["y_s60"].transform("mean")
    r_acc_60 = np.expm1(df["yb_s60"].to_numpy() * df["sig_h"].to_numpy())
    r_spy_60 = np.expm1(df["rs_s60"].to_numpy())
    df["r_acc_pb_s60"] = r_acc_60 * 1e4
    df["r_res_pb_s60"] = (r_acc_60 - df["beta"].to_numpy() * r_spy_60) * 1e4

    X_mat = transformar_rangos_sh(df, COLS_30)
    y_all = df["A_y_s60"].to_numpy(dtype=np.float64)

    pred_lgbm_r11 = np.full(len(df), np.nan, dtype=np.float64)
    pred_lgbm_enc = np.full(len(df), np.nan, dtype=np.float64)
    pred_ridge = np.full(len(df), np.nan, dtype=np.float64)

    for Y in ANIOS_WF:
        tr_dates = sorted(df.loc[df["anio"] < Y, "sesion"].unique())
        valid_tr = set(tr_dates[:-EMBARGO_SESIONES])
        m_tr = df["sesion"].isin(valid_tr).to_numpy()
        m_te = (df["anio"] == Y).to_numpy()
        X_tr, y_tr, X_te = X_mat[m_tr], y_all[m_tr], X_mat[m_te]

        # A) Exactamente los hiperparametros de 026_paso0_y_modelos.py (res_011)
        m_r11 = LGBMRegressor(
            num_leaves=31, learning_rate=0.05, n_estimators=300,
            min_child_samples=5000, subsample=0.5, subsample_freq=1,
            colsample_bytree=0.8, random_state=0, n_jobs=-1, verbose=-1,
        )
        m_r11.fit(X_tr, y_tr)
        pred_lgbm_r11[m_te] = m_r11.predict(X_te)

        # B) Hiperparametros explicitos del encargo afilado (§0)
        m_enc = LGBMRegressor(
            num_leaves=31, learning_rate=0.05, n_estimators=200,
            min_child_samples=5000, subsample=0.8, subsample_freq=1,
            colsample_bytree=0.8, reg_lambda=10.0, random_state=42, n_jobs=-1, verbose=-1,
        )
        m_enc.fit(X_tr, y_tr)
        pred_lgbm_enc[m_te] = m_enc.predict(X_te)

        # C) Ridge(alpha=1000.0)
        m_rg = Ridge(alpha=1000.0)
        m_rg.fit(X_tr, y_tr)
        pred_ridge[m_te] = m_rg.predict(X_te)

    oos_mask = df["anio"].isin(ANIOS_WF).to_numpy()
    oos = df[oos_mask].copy()

    r_r11 = eval_oos(oos, pred_lgbm_r11[oos_mask])
    r_enc = eval_oos(oos, pred_lgbm_enc[oos_mask])
    r_rg = eval_oos(oos, pred_ridge[oos_mask])

    log.p("## 2. Control sobre top-400 (`026_tabla_intradia_v2.parquet`) tras corregir `hueco_noche`")
    log.p("")
    log.p("| modelo (top-400) | 2022-2024 σ_h (t) | 2022-2024 pb cub. (t) | 2022-2024 €/día | 2018-2024 σ_h (t) | 2018-2024 pb cub. | 2022 / 2023 / 2024 (pb) |")
    log.p("|---|---|---|---|---|---|---|")
    log.p("| `res_011` original (CON fuga `hueco_noche`, LGBM n=300) | +0.0113 (3.83) | +0.36 (2.77) | +27.0 | +0.0138 (7.48) | +0.55 | +0.55 / +0.42 / -0.24 |")
    for lbl, res in [
        ("LGBM `res_011` limpio (n=300, sub=0.5, λ=0, seed=0)", r_r11),
        ("LGBM encargo §0 limpio (n=200, sub=0.8, λ=10, seed=42)", r_enc),
        ("Ridge(α=1000) limpio (referencia vs +0.0097 / +0.45 pb)", r_rg),
    ]:
        a, b = res["2022-2024"], res["2018-2024"]
        log.p(
            f"| {lbl} | {a['sig']:+.4f} ({a['t']:.2f}) | {a['pb']:+.2f} ({a['t_pb']:.2f}) | "
            f"{a['eur_d']:+.1f} | {b['sig']:+.4f} ({b['t']:.2f}) | {b['pb']:+.2f} | "
            f"{res['2022']['pb']:+.2f} / {res['2023']['pb']:+.2f} / {res['2024']['pb']:+.2f} |"
        )

    log.p("")
    log.p("### Terciles de liquidez en top-400 limpio (2022-2024)")
    log.p("")
    log.p("| modelo | tercil | pago apuesta σ_h (t) | pb apuesta | D10−D1 intra-tercil σ_h (t) | D10−D1 intra-tercil pb (t) |")
    log.p("|---|---|---|---|---|---|")
    for lbl, res in [("LGBM `res_011` limpio", r_r11), ("LGBM encargo §0 limpio", r_enc)]:
        for tv, tn in [(1, "T1 Bajo"), (2, "T2 Medio"), (3, "T3 Alto")]:
            x = res["terc_22"][tv]
            log.p(f"| {lbl} | {tn} | {x['ap_sig']:+.4f} ({x['ap_t']:.2f}) | {x['ap_pb']:+.2f} pb | {x['it_sig']:+.4f} ({x['it_t']:.2f}) | {x['it_pb']:+.2f} pb ({x['it_tpb']:.2f}) |")

    log.p("")
    log.p(f"Tiempo total Sección 0: **{time.time()-t0:.1f} s**")
    log.save()
    print(f"Guardado en {SALIDA_MD}", flush=True)


if __name__ == "__main__":
    main()
