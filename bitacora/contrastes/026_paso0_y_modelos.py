"""Paso 0 (calibracion + descriptivos A y B) y Pruebas n.º 9 (Ridge) y n.º 10 (LightGBM).

Implementa las secciones 3, 4 y 5 de `bitacora/ENCARGO_IMPLEMENTADOR.md` sobre
`bitacora/contrastes/026_tabla_intradia_v2.parquet`, usando `ols_agrupado`, `TRAMOS_MALOS` y
`listón` de `criba/motor.py` sin modificarlo.

Uso:
    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/026_paso0_y_modelos.py
"""
from __future__ import annotations

import argparse
import sys
import time

import numpy as np
import pandas as pd
from lightgbm import LGBMRegressor
from sklearn.linear_model import Ridge

sys.path.insert(0, "/opt/lab")
from criba.motor import TRAMOS_MALOS, listón, ols_agrupado  # noqa: E402

TABLA_DEF = "/opt/lab/bitacora/contrastes/026_tabla_intradia_v2.parquet"
SALIDA_DEF = "/opt/lab/bitacora/contrastes/026_paso0_y_modelos.salida.md"
HASTA = pd.Timestamp("2024-05-31")
CAPITAL_HORA = 150000.0
CAPITAL_LADO = 75000.0
ANIOS_WF = (2018, 2019, 2020, 2021, 2022, 2023, 2024)
EMBARGO_SESIONES = 5
LISTON_RIDGE = 2.09
LISTON_LGBM = 2.13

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
        nl = chr(10)
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(nl.join(self.lines) + nl)


def media_t_agrupado(y: np.ndarray, grupos: np.ndarray):
    ok = np.isfinite(y)
    y = y[ok].astype(np.float64)
    g = grupos[ok]
    if len(y) < 10:
        return np.nan, np.nan, int(len(y)), int(len(np.unique(g)))
    b, t = ols_agrupado(y, np.ones((len(y), 1), dtype=np.float64), g)
    return float(b[0]), float(t[0]), int(len(y)), int(len(np.unique(g)))


def asignar_deciles_sh(gsh: np.ndarray, score: np.ndarray, min_n: int = 20) -> np.ndarray:
    """Asigna deciles 1..10 (1=menor, 10=mayor) dentro de cada (sesion, hora). 0 = invalido."""
    dec = np.zeros(len(score), dtype=np.int8)
    s = pd.Series(score)
    ok = s.notna().to_numpy()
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


def evaluar_ls_deciles_sh(df: pd.DataFrame, dec_col: str, y_col: str = "y_s60"):
    """Calcula pago por apuesta = (mean_D10 - mean_D1) / 2 por (sesion, hora), con t agrupado por sesion."""
    sub = df[df[dec_col].isin([1, 10]) & df[y_col].notna()]
    if sub.empty:
        return np.nan, np.nan, 0, 0
    g10 = sub[sub[dec_col] == 10].groupby("gsh")[y_col].mean()
    g1 = sub[sub[dec_col] == 1].groupby("gsh")[y_col].mean()
    com = g10.index.intersection(g1.index)
    if len(com) < 10:
        return np.nan, np.nan, len(com), 0
    pay = ((g10.loc[com] - g1.loc[com]) / 2.0).to_numpy(dtype=np.float64)
    gid = (com.to_numpy(dtype=np.int64) // 1000)
    m, t, n_sh, n_ses = media_t_agrupado(pay, gid)
    return m, t, n_sh, n_ses


def evaluar_corte_ls_completo(df: pd.DataFrame, score: np.ndarray, nombre: str, log: Log, min_n: int = 20):
    """Evalua una senal continua en cartera D10-D1 en 2016-2021 y 2022-2024, total y por fuente."""
    tmp = df[["gsh", "gid", "anio", "fuente", "y_s60", "A_y_s60"]].copy()
    tmp["dec"] = asignar_deciles_sh(tmp["gsh"].to_numpy(), score, min_n=min_n)
    tmp["side"] = np.where(tmp["dec"] == 10, 1.0, np.where(tmp["dec"] == 1, -1.0, 0.0))

    log.p("")
    log.p(f"### {nombre}")
    log.p("")
    log.p("| corte | sesiones-hora | sesiones | pago D10-D1 (sigma_h) | t | apuestas (D10+D1) | pago por apuesta A_y_s60 | t apuesta |")
    log.p("|---|---|---|---|---|---|---|---|")

    cortes = [
        ("todo 2016-2024", np.ones(len(tmp), dtype=bool)),
        ("2016-2021", (tmp["anio"] < 2022).to_numpy()),
        ("2016-2021 · AV (fuente=0)", ((tmp["anio"] < 2022) & (tmp["fuente"] == 0)).to_numpy()),
        ("2016-2021 · Polygon (fuente=1)", ((tmp["anio"] < 2022) & (tmp["fuente"] == 1)).to_numpy()),
        ("**2022-2024**", (tmp["anio"] >= 2022).to_numpy()),
        ("2022-2024 · AV (fuente=0)", ((tmp["anio"] >= 2022) & (tmp["fuente"] == 0)).to_numpy()),
        ("2022-2024 · Polygon (fuente=1)", ((tmp["anio"] >= 2022) & (tmp["fuente"] == 1)).to_numpy()),
    ]
    for etq, m in cortes:
        sub = tmp[m]
        m_sh, t_sh, n_sh, n_ses = evaluar_ls_deciles_sh(sub, "dec", "y_s60")
        ap = sub[sub["side"] != 0.0]
        m_ap, t_ap, n_ap, _ = media_t_agrupado((ap["side"] * ap["A_y_s60"]).to_numpy(), ap["gid"].to_numpy())
        fmt_sh = f"{m_sh:+.4f}" if np.isfinite(m_sh) else "—"
        fmt_tsh = f"{t_sh:.2f}" if np.isfinite(t_sh) else "—"
        fmt_ap = f"{m_ap:+.4f}" if np.isfinite(m_ap) else "—"
        fmt_tap = f"{t_ap:.2f}" if np.isfinite(t_ap) else "—"
        log.p(f"| {etq} | {n_sh} | {n_ses} | {fmt_sh} | {fmt_tsh} | {n_ap} | {fmt_ap} | {fmt_tap} |")


def neutralizar_contra_beta_sh(df: pd.DataFrame, score: np.ndarray) -> np.ndarray:
    """Regresion lineal de `score` sobre [1, beta] dentro de cada (sesion, hora); devuelve el residuo."""
    out = np.full(len(df), np.nan, dtype=np.float64)
    beta = df["beta"].to_numpy(dtype=np.float64)
    ok = np.isfinite(score) & np.isfinite(beta)
    if not ok.any():
        return out
    sub = pd.DataFrame({
        "gsh": df["gsh"].to_numpy()[ok],
        "sc": score[ok],
        "b": beta[ok],
        "idx": np.flatnonzero(ok),
    })
    g = sub.groupby("gsh", sort=False)
    sc_m = g["sc"].transform("mean").to_numpy()
    b_m = g["b"].transform("mean").to_numpy()
    dsc = sub["sc"].to_numpy() - sc_m
    db = sub["b"].to_numpy() - b_m
    sub["num"] = dsc * db
    sub["den"] = db * db
    num = sub.groupby("gsh", sort=False)["num"].transform("sum").to_numpy()
    den = sub.groupby("gsh", sort=False)["den"].transform("sum").to_numpy()
    slope = np.where(den > 1e-12, num / den, 0.0)
    out[sub["idx"].to_numpy()] = dsc - slope * db
    return out


def transformar_rangos_sh(df: pd.DataFrame, cols: list[str]) -> np.ndarray:
    """Dentro de cada (sesion, hora), rango percentil centrado en [-0.5, +0.5], NaN -> 0.0."""
    X = np.empty((len(df), len(cols)), dtype=np.float64)
    gsh = df["gsh"]
    for j, c in enumerate(cols):
        s = df[c]
        rk = s.groupby(gsh).rank(method="average", na_option="keep")
        cnt = s.groupby(gsh).transform("count")
        val = ((rk - 0.5) / cnt - 0.5).fillna(0.0).to_numpy(dtype=np.float64)
        X[:, j] = val
    return X


def calcular_ordenes_y_neteo(oos: pd.DataFrame, dec_col: str):
    """Calcula ordenes/dia sin netear y neteadas entre horas consecutivas, y tamano medio en EUR."""
    sub = oos[oos[dec_col].isin([1, 10])][["gid", "hora", "ticker", dec_col]].copy()
    sub["side"] = np.where(sub[dec_col] == 10, 1, -1)

    n_lado = sub.groupby(["gid", "hora", "side"]).size().to_dict()

    ord_sin_netear = []
    ord_neteadas = []
    eur_sin_netear = []
    eur_neteado = []

    for gid, dg in sub.groupby("gid", sort=True):
        horas = sorted(dg["hora"].unique())
        pos_por_h = {}
        raw_ord = 0
        raw_eur = 0.0
        for h in horas:
            dh = dg[dg["hora"] == h]
            pos = {}
            for tk, sd in zip(dh["ticker"].to_numpy(), dh["side"].to_numpy()):
                n_s = n_lado[(gid, h, int(sd))]
                slot = CAPITAL_LADO / n_s
                pos[tk] = (int(sd), slot)
            pos_por_h[h] = pos
            raw_ord += 2 * len(pos)
            raw_eur += 2.0 * CAPITAL_HORA

        net_ord = 0
        net_eur = 0.0
        prev_h = None
        prev_pos: dict[str, tuple[int, float]] = {}
        for h in horas:
            curr_pos = pos_por_h[h]
            if prev_h is None:
                net_ord += len(curr_pos)
                net_eur += sum(v[1] for v in curr_pos.values())
            elif h == prev_h + 60:
                all_tk = set(prev_pos.keys()) | set(curr_pos.keys())
                for tk in all_tk:
                    in_p = tk in prev_pos
                    in_c = tk in curr_pos
                    if in_p and in_c:
                        sp, ep = prev_pos[tk]
                        sc, ec = curr_pos[tk]
                        if sp == sc:
                            continue
                        else:
                            net_ord += 1
                            net_eur += ep + ec
                    elif in_p:
                        net_ord += 1
                        net_eur += prev_pos[tk][1]
                    else:
                        net_ord += 1
                        net_eur += curr_pos[tk][1]
            else:
                net_ord += len(prev_pos) + len(curr_pos)
                net_eur += sum(v[1] for v in prev_pos.values()) + sum(v[1] for v in curr_pos.values())
            prev_h = h
            prev_pos = curr_pos
        net_ord += len(prev_pos)
        net_eur += sum(v[1] for v in prev_pos.values())

        ord_sin_netear.append(raw_ord)
        ord_neteadas.append(net_ord)
        eur_sin_netear.append(raw_eur)
        eur_neteado.append(net_eur)

    ord_sin = np.array(ord_sin_netear, dtype=np.float64)
    ord_net = np.array(ord_neteadas, dtype=np.float64)
    eur_sin = np.array(eur_sin_netear, dtype=np.float64)
    eur_net = np.array(eur_neteado, dtype=np.float64)
    return {
        "ord_sin_media": float(ord_sin.mean()),
        "ord_sin_mediana": float(np.median(ord_sin)),
        "tam_sin_eur": float(eur_sin.sum() / ord_sin.sum()),
        "ord_net_media": float(ord_net.mean()),
        "ord_net_mediana": float(np.median(ord_net)),
        "tam_net_eur": float(eur_net.sum() / ord_net.sum()),
        "reduccion_pct": float((1.0 - ord_net.sum() / ord_sin.sum()) * 100.0),
    }


def curva_diaria_stats(ser_dia: pd.Series):
    q = ser_dia.to_numpy(dtype=np.float64)
    mean = float(q.mean())
    sd = float(q.std(ddof=1)) if len(q) > 1 else np.nan
    sharpe = (mean / sd * np.sqrt(252.0)) if (np.isfinite(sd) and sd > 0) else np.nan
    n_m1 = int((q < -1000.0).sum())
    n_m2 = int((q < -2000.0).sum())
    i_min = int(np.argmin(q))
    peor_val = float(q[i_min])
    peor_dt = str(ser_dia.index[i_min].date())
    return {
        "n_dias": len(q),
        "media": mean,
        "sd": sd,
        "sharpe": sharpe,
        "n_m1": n_m1,
        "pct_m1": n_m1 / len(q) * 100.0,
        "n_m2": n_m2,
        "pct_m2": n_m2 / len(q) * 100.0,
        "peor": peor_val,
        "peor_dt": peor_dt,
    }


def evaluar_modelo(
    nombre_prueba: str,
    n_prueba: int,
    liston_fijo: float,
    oos: pd.DataFrame,
    pred_col: str,
    imp_df: pd.DataFrame,
    es_ridge: bool,
    log: Log,
    min_n: int = 20,
):
    log.p("")
    log.p("---")
    log.p("")
    log.p(f"## {nombre_prueba} (listón |t| = {liston_fijo:.2f}; motor.listón({n_prueba}) = {listón(n_prueba):.2f})")
    log.p("")

    dec_col = "_dec"
    oos = oos.copy()
    oos[dec_col] = asignar_deciles_sh(oos["gsh"].to_numpy(), oos[pred_col].to_numpy(), min_n=min_n)
    oos["side"] = np.where(oos[dec_col] == 10, 1.0, np.where(oos[dec_col] == 1, -1.0, 0.0))

    d10 = oos[oos[dec_col] == 10].groupby("gsh").agg(
        y60=("y_s60", "mean"),
        y15=("y_s15", "mean"),
        y30=("y_s30", "mean"),
        y2=("y2_s60", "mean"),
        pb_res=("r_res_pb_s60", "mean"),
        pb_ls=("r_acc_pb_s60", "mean"),
        pb_15=("r_res_pb_s15", "mean"),
        pb_30=("r_res_pb_s30", "mean"),
        pb_y2=("r_res_pb_y2", "mean"),
        gid=("gid", "first"),
        sesion=("sesion", "first"),
        hora=("hora", "first"),
        anio=("anio", "first"),
        malo=("malo", "first"),
        n10=("y_s60", "size"),
    )
    d1 = oos[oos[dec_col] == 1].groupby("gsh").agg(
        y60=("y_s60", "mean"),
        y15=("y_s15", "mean"),
        y30=("y_s30", "mean"),
        y2=("y2_s60", "mean"),
        pb_res=("r_res_pb_s60", "mean"),
        pb_ls=("r_acc_pb_s60", "mean"),
        pb_15=("r_res_pb_s15", "mean"),
        pb_30=("r_res_pb_s30", "mean"),
        pb_y2=("r_res_pb_y2", "mean"),
        n1=("y_s60", "size"),
    )
    com = d10.index.intersection(d1.index)
    sh = pd.DataFrame({
        "gid": d10.loc[com, "gid"],
        "sesion": d10.loc[com, "sesion"],
        "hora": d10.loc[com, "hora"],
        "anio": d10.loc[com, "anio"],
        "malo": d10.loc[com, "malo"],
        "sig60": (d10.loc[com, "y60"] - d1.loc[com, "y60"]) / 2.0,
        "sig15": (d10.loc[com, "y15"] - d1.loc[com, "y15"]) / 2.0,
        "sig30": (d10.loc[com, "y30"] - d1.loc[com, "y30"]) / 2.0,
        "sig_y2": (d10.loc[com, "y2"] - d1.loc[com, "y2"]) / 2.0,
        "pb_res": (d10.loc[com, "pb_res"] - d1.loc[com, "pb_res"]) / 2.0,
        "pb_ls": (d10.loc[com, "pb_ls"] - d1.loc[com, "pb_ls"]) / 2.0,
        "pb_15": (d10.loc[com, "pb_15"] - d1.loc[com, "pb_15"]) / 2.0,
        "pb_30": (d10.loc[com, "pb_30"] - d1.loc[com, "pb_30"]) / 2.0,
        "pb_y2": (d10.loc[com, "pb_y2"] - d1.loc[com, "pb_y2"]) / 2.0,
        "n_plazas": d10.loc[com, "n10"] + d1.loc[com, "n1"],
    })
    sh["eur_res"] = CAPITAL_HORA * (sh["pb_res"] / 1e4)
    sh["eur_ls"] = CAPITAL_HORA * (sh["pb_ls"] / 1e4)

    # ---- 1. Tabla principal: sigma_h y pb brutos ----
    log.p("### 1. Pago D10 − D1 en sigmas y retorno bruto en pb por apuesta (ida y vuelta, sin comisiones)")
    log.p("")
    log.p("| tramo | sesiones-hora | sesiones | pago (sigma_h) | t (sesión) | bruto cubierto (pb) | t pb cub. | bruto L/S sin SPY (pb) | t pb L/S |")
    log.p("|---|---|---|---|---|---|---|---|---|")

    tramos = [
        ("**2022-2024 (lectura principal)**", sh["anio"] >= 2022),
        ("2018-2021", sh["anio"] < 2022),
        ("2018-2024 (todo OOS)", np.ones(len(sh), dtype=bool)),
        ("tramos malos (2018-2024)", sh["malo"]),
        ("resto (2018-2024)", ~sh["malo"]),
    ] + [(f"año {y}", sh["anio"] == y) for y in ANIOS_WF]

    principal = {}
    for etq, m in tramos:
        s = sh[m]
        ms, ts, nsh, nses = media_t_agrupado(s["sig60"].to_numpy(), s["gid"].to_numpy())
        mpr, tpr, _, _ = media_t_agrupado(s["pb_res"].to_numpy(), s["gid"].to_numpy())
        mpl, tpl, _, _ = media_t_agrupado(s["pb_ls"].to_numpy(), s["gid"].to_numpy())
        log.p(f"| {etq} | {nsh} | {nses} | {ms:+.4f} | {ts:.2f} | {mpr:+.2f} | {tpr:.2f} | {mpl:+.2f} | {tpl:.2f} |")
        if etq.startswith("**2022-2024"):
            principal = {"sig": ms, "t": ts, "pb_res": mpr, "pb_ls": mpl, "n_ses": nses}

    # ---- 2. Curva diaria en euros brutos ----
    log.p("")
    log.p("### 2. Curva diaria en euros brutos (150.000 €/hora = 75.000 € largos D10 + 75.000 € cortos D1, 0 comisiones)")
    log.p("")
    log.p("| tramo y cobertura | sesiones | media €/día | sd €/día | Sharpe anual | días < -1.000 € | días < -2.000 € | peor día (€ y fecha) |")
    log.p("|---|---|---|---|---|---|---|---|")

    todas_ses = sorted(oos["sesion"].unique())
    dia_df = sh.groupby("sesion")[["eur_res", "eur_ls"]].sum().reindex(todas_ses, fill_value=0.0)
    dia_df.index = pd.DatetimeIndex(dia_df.index)
    for etq_t, mask_d in [
        ("2022-2024", dia_df.index.year >= 2022),
        ("2018-2021", dia_df.index.year < 2022),
        ("2018-2024", np.ones(len(dia_df), dtype=bool)),
    ]:
        for etq_c, col in [("cubierto beta×SPY", "eur_res"), ("sin SPY (L/S puro)", "eur_ls")]:
            st = curva_diaria_stats(dia_df.loc[mask_d, col])
            log.p(
                f"| {etq_t} · {etq_c} | {st['n_dias']} | {st['media']:+.1f} | {st['sd']:.1f} | "
                f"{st['sharpe']:+.2f} | {st['n_m1']} ({st['pct_m1']:.2f}%) | "
                f"{st['n_m2']} ({st['pct_m2']:.2f}%) | {st['peor']:+.0f} € ({st['peor_dt']}) |"
            )

    # ---- 3. Hechos de ejecucion ----
    log.p("")
    log.p("### 3. Hechos de ejecución")
    log.p("")
    ord_all = calcular_ordenes_y_neteo(oos, dec_col)
    ord_22 = calcular_ordenes_y_neteo(oos[oos["anio"] >= 2022], dec_col)
    log.p("| periodo | órdenes/día sin netear (media / mediana) | tamaño medio sin netear | órdenes/día neteadas (media / mediana) | reducción por neteo | tamaño medio neto |")
    log.p("|---|---|---|---|---|---|")
    for etq_o, od in [("2022-2024", ord_22), ("2018-2024", ord_all)]:
        log.p(
            f"| {etq_o} | {od['ord_sin_media']:.1f} / {od['ord_sin_mediana']:.0f} | {od['tam_sin_eur']:.0f} € | "
            f"{od['ord_net_media']:.1f} / {od['ord_net_mediana']:.0f} | {od['reduccion_pct']:.1f}% | {od['tam_net_eur']:.0f} € |"
        )

    # Latencia +1 min y salidas a 15 y 30 min
    log.p("")
    log.p("#### Latencia (+1 min, entrada en H+2) y salidas a 15 y 30 min")
    log.p("")
    log.p("| horizonte / entrada | 2022-2024 sigma_h (t) | 2022-2024 pb cub. | 2018-2024 sigma_h (t) | 2018-2024 pb cub. |")
    log.p("|---|---|---|---|---|")
    sh22 = sh[sh["anio"] >= 2022]
    for etq_h, cs, cp in [
        ("entrada H+1, salida 60 min (base)", "sig60", "pb_res"),
        ("entrada H+2 (+1 min latencia), salida 60 min", "sig_y2", "pb_y2"),
        ("entrada H+1, salida 15 min", "sig15", "pb_15"),
        ("entrada H+1, salida 30 min", "sig30", "pb_30"),
    ]:
        m22, t22, _, _ = media_t_agrupado(sh22[cs].to_numpy(), sh22["gid"].to_numpy())
        p22, _, _, _ = media_t_agrupado(sh22[cp].to_numpy(), sh22["gid"].to_numpy())
        ma, ta, _, _ = media_t_agrupado(sh[cs].to_numpy(), sh["gid"].to_numpy())
        pa, _, _, _ = media_t_agrupado(sh[cp].to_numpy(), sh["gid"].to_numpy())
        log.p(f"| {etq_h} | {m22:+.4f} ({t22:.2f}) | {p22:+.2f} pb | {ma:+.4f} ({ta:.2f}) | {pa:+.2f} pb |")

    # Desglose en 2022-2024 por fuente (AV vs Polygon)
    log.p("")
    log.p("#### Desglose en 2022-2024 por fuente de minutos (AV vs Polygon)")
    log.p("")
    log.p("| fuente (2022-2024) | apuestas D10+D1 | sesiones | pago apuesta A_y_s60 (t) | pb cubierto | sesiones-hora D10∩f−D1∩f | pago D10−D1 mismo sh (t) |")
    log.p("|---|---|---|---|---|---|---|")
    oos22 = oos[oos["anio"] >= 2022].copy()
    oos22["A_r_res_pb"] = oos22["r_res_pb_s60"] - oos22.groupby("gsh")["r_res_pb_s60"].transform("mean")
    fuente_pay = {}
    for fval, fname in [(0, "Alpha Vantage (fuente=0)"), (1, "Polygon (fuente=1)")]:
        sub_f = oos22[oos22["fuente"] == fval]
        ap_f = sub_f[sub_f["side"] != 0.0]
        m_ap, t_ap, n_ap, n_ses_ap = media_t_agrupado((ap_f["side"] * ap_f["A_y_s60"]).to_numpy(), ap_f["gid"].to_numpy())
        p_ap, _, _, _ = media_t_agrupado((ap_f["side"] * ap_f["A_r_res_pb"]).to_numpy(), ap_f["gid"].to_numpy())
        m_sh, t_sh, n_sh, _ = evaluar_ls_deciles_sh(sub_f, dec_col, "y_s60")
        fuente_pay[fval] = {"ap": m_ap, "t_ap": t_ap, "sh": m_sh, "t_sh": t_sh}
        fmt_sh = f"{m_sh:+.4f} ({t_sh:.2f})" if np.isfinite(m_sh) else "—"
        log.p(f"| {fname} | {n_ap} | {n_ses_ap} | {m_ap:+.4f} ({t_ap:.2f}) | {p_ap:+.2f} pb | {n_sh} | {fmt_sh} |")

    # Desglose en 2022-2024 por tercil de liquidez `liq`
    log.p("")
    log.p("#### Desglose en 2022-2024 por tercil de liquidez `liq` (dentro de cada sesión-hora)")
    log.p("")
    log.p("| tercil de liquidez (2022-2024) | apuestas D10+D1 | pago apuesta A_y_s60 (t) | pb cubierto | pago D10−D1 dentro tercil (t) |")
    log.p("|---|---|---|---|---|")
    rk_liq = oos22.groupby("gsh")["liq"].rank(method="first", ascending=True).to_numpy()
    cnt_liq = oos22.groupby("gsh")["liq"].transform("count").to_numpy()
    terc = np.zeros(len(oos22), dtype=np.int8)
    ok_l = np.isfinite(rk_liq) & (cnt_liq > 0)
    terc[ok_l] = np.clip(np.floor((rk_liq[ok_l] - 1.0) * 3.0 / cnt_liq[ok_l]).astype(np.int8) + 1, 1, 3)
    oos22["terc_liq"] = terc
    for tval, tname in [(1, "Bajo (tercil 1)"), (2, "Medio (tercil 2)"), (3, "Alto (tercil 3)")]:
        sub_t = oos22[oos22["terc_liq"] == tval]
        ap_t = sub_t[sub_t["side"] != 0.0]
        m_ap, t_ap, n_ap, _ = media_t_agrupado((ap_t["side"] * ap_t["A_y_s60"]).to_numpy(), ap_t["gid"].to_numpy())
        p_ap, _, _, _ = media_t_agrupado((ap_t["side"] * ap_t["A_r_res_pb"]).to_numpy(), ap_t["gid"].to_numpy())
        m_sh, t_sh, _, _ = evaluar_ls_deciles_sh(sub_t, dec_col, "y_s60")
        fmt_sh = f"{m_sh:+.4f} ({t_sh:.2f})" if np.isfinite(m_sh) else "—"
        log.p(f"| {tname} | {n_ap} | {m_ap:+.4f} ({t_ap:.2f}) | {p_ap:+.2f} pb | {fmt_sh} |")

    # Desglose por hora de decision
    log.p("")
    log.p("#### Desglose por hora de decisión (NY)")
    log.p("")
    log.p("| hora | 2022-2024 sigma_h (t) | 2022-2024 pb cub. | 2018-2024 sigma_h (t) | 2018-2024 pb cub. |")
    log.p("|---|---|---|---|---|")
    for H in (60, 120, 180, 240, 300):
        hh = f"{9 + (30 + H) // 60}:{(30 + H) % 60:02d}"
        s22h = sh22[sh22["hora"] == H]
        sah = sh[sh["hora"] == H]
        m22, t22, _, _ = media_t_agrupado(s22h["sig60"].to_numpy(), s22h["gid"].to_numpy())
        p22, _, _, _ = media_t_agrupado(s22h["pb_res"].to_numpy(), s22h["gid"].to_numpy())
        ma, ta, _, _ = media_t_agrupado(sah["sig60"].to_numpy(), sah["gid"].to_numpy())
        pa, _, _, _ = media_t_agrupado(sah["pb_res"].to_numpy(), sah["gid"].to_numpy())
        log.p(f"| {hh} | {m22:+.4f} ({t22:.2f}) | {p22:+.2f} pb | {ma:+.4f} ({ta:.2f}) | {pa:+.2f} pb |")

    # Tabla de los 10 deciles (D1 a D10)
    log.p("")
    log.p("#### Tabla de los 10 deciles (media de A_y_s60 en sigmas y pb residual centrado, t agrupado por sesión)")
    log.p("")
    log.p("| decil | 2022-2024 A_y_s60 (t) | 2022-2024 pb | 2018-2024 A_y_s60 (t) | 2018-2024 pb |")
    log.p("|---|---|---|---|---|")
    oos["A_r_res_pb"] = oos["r_res_pb_s60"] - oos.groupby("gsh")["r_res_pb_s60"].transform("mean")
    for dk in range(1, 11):
        s22 = oos22[oos22[dec_col] == dk]
        sall = oos[oos[dec_col] == dk]
        g22 = s22.groupby("gsh").agg(a=("A_y_s60", "mean"), pb=("A_r_res_pb", "mean"), gid=("gid", "first"))
        gall = sall.groupby("gsh").agg(a=("A_y_s60", "mean"), pb=("A_r_res_pb", "mean"), gid=("gid", "first"))
        m22, t22, _, _ = media_t_agrupado(g22["a"].to_numpy(), g22["gid"].to_numpy())
        p22, _, _, _ = media_t_agrupado(g22["pb"].to_numpy(), g22["gid"].to_numpy())
        ma, ta, _, _ = media_t_agrupado(gall["a"].to_numpy(), gall["gid"].to_numpy())
        pa, _, _, _ = media_t_agrupado(gall["pb"].to_numpy(), gall["gid"].to_numpy())
        log.p(f"| D{dk} | {m22:+.4f} ({t22:.2f}) | {p22:+.2f} pb | {ma:+.4f} ({ta:.2f}) | {pa:+.2f} pb |")

    # Importancia top-10 de variables
    log.p("")
    log.p("#### Importancia top-10 de variables (media walk-forward 2018-2024)")
    log.p("")
    if es_ridge:
        log.p("| # | variable | coef. medio | coef. |medio| | sd entre años | coef. 2024 |")
        log.p("|---|---|---|---|---|---|")
        for rk_i, row in imp_df.head(10).reset_index(drop=True).iterrows():
            log.p(f"| {rk_i+1} | `{row['var']}` | {row['mean']:+.5f} | {row['abs_mean']:.5f} | {row['sd']:.5f} | {row['y2024']:+.5f} |")
    else:
        log.p("| # | variable | ganancia media (%) | splits medios (%) | ganancia 2024 (%) |")
        log.p("|---|---|---|---|---|")
        for rk_i, row in imp_df.head(10).reset_index(drop=True).iterrows():
            log.p(f"| {rk_i+1} | `{row['var']}` | {row['gain_pct']:.2f}% | {row['split_pct']:.2f}% | {row['gain_2024_pct']:.2f}% |")

    # Regla de muerte (§5)
    c1_muere = not (np.isfinite(principal["sig"]) and principal["sig"] >= 0.03)
    c2_muere = not (np.isfinite(principal["t"]) and principal["t"] >= liston_fijo)
    av_pay = fuente_pay[0]["ap"]
    poly_pay = fuente_pay[1]["ap"]
    c3_muere = (not np.isfinite(av_pay)) or (av_pay <= 0.0) or (not np.isfinite(poly_pay)) or (poly_pay <= 0.0)
    muere = c1_muere or c2_muere or c3_muere

    log.p("")
    log.p(f"### Veredicto de {nombre_prueba} (regla de muerte §5)")
    log.p("")
    log.p("| condición de muerte (2022-2024) | resultado | ¿muere por esta? |")
    log.p("|---|---|---|")
    log.p(f"| pago D10 − D1 < +0,0300 sigma_h | {principal['sig']:+.4f} sigma_h ({principal['pb_res']:+.2f} pb) | {'**SÍ**' if c1_muere else 'no'} |")
    log.p(f"| t agrupado por sesión < {liston_fijo:.2f} | t = {principal['t']:.2f} | {'**SÍ**' if c2_muere else 'no'} |")
    log.p(f"| pago <= 0 en AV o en Polygon | AV {av_pay:+.4f} (t {fuente_pay[0]['t_ap']:.2f}); Polygon {poly_pay:+.4f} (t {fuente_pay[1]['t_ap']:.2f}) | {'**SÍ**' if c3_muere else 'no'} |")
    vered = "**MUERE**" if muere else "**PASA LA REGLA DE MUERTE**"
    log.p("")
    log.p(f"**Veredicto final {nombre_prueba}: {vered}**")
    return {
        "muere": muere,
        "c1": c1_muere,
        "c2": c2_muere,
        "c3": c3_muere,
        "sig_22": principal["sig"],
        "t_22": principal["t"],
        "pb_22": principal["pb_res"],
        "av_22": av_pay,
        "poly_22": poly_pay,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tabla", type=str, default=TABLA_DEF)
    ap.add_argument("--salida", type=str, default=SALIDA_DEF)
    ap.add_argument("--min-n", type=int, default=20, help="Minimo de acciones por sesion-hora para deciles (bajar en smoke)")
    args = ap.parse_args()

    t0 = time.time()
    log = Log(args.salida)
    log.p("# 026 — Paso 0 (calibración y descriptivos) + Pruebas n.º 9 (Ridge) y n.º 10 (LightGBM)")
    log.p("")

    df = pd.read_parquet(args.tabla)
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

    # Objetivo centrado por (sesion, hora) sobre todas las elegibles
    df["A_y_s60"] = df["y_s60"] - df.groupby("gsh")["y_s60"].transform("mean")

    # Retornos brutos en puntos basicos (exactos simples para 60m; log*1e4 para 15m, 30m, H+2)
    r_acc_60 = np.expm1(df["yb_s60"].to_numpy() * df["sig_h"].to_numpy())
    r_spy_60 = np.expm1(df["rs_s60"].to_numpy())
    df["r_acc_pb_s60"] = r_acc_60 * 1e4
    df["r_res_pb_s60"] = (r_acc_60 - df["beta"].to_numpy() * r_spy_60) * 1e4
    df["r_res_pb_s15"] = df["y_s15"] * df["sig_h"] * 1e4
    df["r_res_pb_s30"] = df["y_s30"] * df["sig_h"] * 1e4
    df["r_res_pb_y2"] = df["y2_s60"] * df["sig_h"] * 1e4

    log.p(f"- Tabla cargada: `{args.tabla}`")
    log.p(f"- Filas elegibles: **{len(df):,}** | Acciones: **{df['ticker'].nunique()}** | "
          f"Sesiones: **{df['sesion'].nunique()}** (2016-2021: {df[df['anio'] < 2022]['sesion'].nunique()}, "
          f"2022-2024: {df[df['anio'] >= 2022]['sesion'].nunique()})")
    log.p(f"- Rango de fechas: `{df['sesion'].min().date()}` a `{df['sesion'].max().date()}`")
    log.p(f"- Mediana `sig_h`: {df['sig_h'].median()*100:.3f}% (1 sigma_h ≈ {df['sig_h'].median()*1e4:.1f} pb)")
    f22 = df[df["anio"] >= 2022]["fuente"].value_counts().to_dict()
    log.p(f"- Fuente en 2022-2024: Polygon (`1`) = {f22.get(1, 0):,}, Alpha Vantage (`0`) = {f22.get(0, 0):,}")
    log.p("")

    # =========================================================================
    # PASO 0 — CALIBRACION Y DIAGNOSTICOS DESCRIPTIVOS (NO SUBEN EL CONTADOR)
    # =========================================================================
    log.p("## Paso 0 — Calibración y diagnósticos descriptivos (no suben el contador)")
    log.p("")

    # 1. Puerta de calibracion
    rng = np.random.default_rng(0)
    s_rand = rng.choice(np.array([-1.0, 1.0]), size=len(df))
    p_cal = s_rand * df["A_y_s60"].to_numpy()
    m_cal, t_cal, n_cal, n_ses_cal = media_t_agrupado(p_cal, df["gid"].to_numpy())

    # Contraste complementario: deciles D10-D1 sobre puntuacion uniforme aleatoria (semilla 0)
    u_rand = np.random.default_rng(0).random(len(df))
    dec_rand = asignar_deciles_sh(df["gsh"].to_numpy(), u_rand, min_n=args.min_n)
    tmp_r = df[["gsh", "gid", "y_s60"]].copy()
    tmp_r["dec_r"] = dec_rand
    m_rls, t_rls, n_sh_rls, _ = evaluar_ls_deciles_sh(tmp_r, "dec_r", "y_s60")

    log.p("### 0.1 Puerta de calibración (semilla 0, umbral de aborto |t| >= 2,00)")
    log.p("")
    log.p("| prueba de calibración | n | sesiones | pago (sigma_h) | t agrupado por sesión | estado |")
    log.p("|---|---|---|---|---|---|")
    pasa_cal = np.isfinite(t_cal) and abs(t_cal) < 2.0
    log.p(f"| signo aleatorio {{-1, +1}} × A_y_s60 (puerta obligatoria) | {n_cal:,} | {n_ses_cal} | {m_cal:+.5f} | {t_cal:.2f} | {'**PASA**' if pasa_cal else '**ABORTA**'} |")
    log.p(f"| cartera D10 − D1 con orden aleatorio (complementario) | {n_sh_rls:,} sh | {n_ses_cal} | {m_rls:+.5f} | {t_rls:.2f} | descriptivo |")

    if not pasa_cal:
        log.p("")
        log.p("**ABORTADO EN CALIBRACIÓN**: `|t| >= 2.0`. No se entrenan los modelos 9 y 10 ni se registra ninguna prueba.")
        log.save()
        sys.exit(2)

    # 2. Descriptivo A: cierre de duda de la 014
    log.p("")
    log.p("### 0.2 Descriptivo A — Regla de la idea 014 (`|z| > 1.5` y `vrel > 2.0`, pago `-sign(z)*y_s60` menos media de sesión-hora)")
    log.p("")
    p014 = -np.sign(df["z"].to_numpy()) * df["y_s60"].to_numpy()
    df["A_014"] = p014 - pd.Series(p014).groupby(df["gsh"]).transform("mean").to_numpy()
    ev014 = df[(df["z"].abs() > 1.5) & (df["vrel"] > 2.0)]

    log.p("| corte | eventos | sesiones | pago (sigma_h) | t agrupado por sesión |")
    log.p("|---|---|---|---|---|")
    for etq, sub in [
        ("todo 2016-2024", ev014),
        ("2016-2021 (total)", ev014[ev014["anio"] < 2022]),
        ("2016-2021 · AV (fuente=0)", ev014[(ev014["anio"] < 2022) & (ev014["fuente"] == 0)]),
        ("2016-2021 · Polygon (fuente=1)", ev014[(ev014["anio"] < 2022) & (ev014["fuente"] == 1)]),
        ("**2022-2024 (total)**", ev014[ev014["anio"] >= 2022]),
        ("2022-2024 · AV (fuente=0)", ev014[(ev014["anio"] >= 2022) & (ev014["fuente"] == 0)]),
        ("2022-2024 · Polygon (fuente=1)", ev014[(ev014["anio"] >= 2022) & (ev014["fuente"] == 1)]),
    ]:
        m, t, n, nses = media_t_agrupado(sub["A_014"].to_numpy(), sub["gid"].to_numpy())
        fmt_m = f"{m:+.4f}" if np.isfinite(m) else "—"
        fmt_t = f"{t:.2f}" if np.isfinite(t) else "—"
        log.p(f"| {etq} | {n} | {nses} | {fmt_m} | {fmt_t} |")

    # 3. Descriptivo B: corte B de la 015 (tal cual y neutralizado vs beta) y corte de semejantes
    log.p("")
    log.p("### 0.3 Descriptivo B — Corte B de la 015 (`mv_1 + mv_2_5`) y corte de semejantes (`-z_menos_sem`)")
    score_mv = (df["mv_1"] + df["mv_2_5"]).to_numpy(dtype=np.float64)
    score_mv_neut = neutralizar_contra_beta_sh(df, score_mv)
    score_sem = (-df["z_menos_sem"]).to_numpy(dtype=np.float64)

    evaluar_corte_ls_completo(df, score_mv, "Corte B de la 015: `mv_1 + mv_2_5` tal cual (D10 largo − D1 corto)", log, min_n=args.min_n)
    evaluar_corte_ls_completo(df, score_mv_neut, "Corte B de la 015: `mv_1 + mv_2_5` neutralizado vs `beta` en cada sesión-hora", log, min_n=args.min_n)
    evaluar_corte_ls_completo(df, score_sem, "Corte de semejantes: `-z_menos_sem` (comprar rezagada vs 10 semejantes, vender adelantada)", log, min_n=args.min_n)

    # =========================================================================
    # PRUEBAS N.º 9 (RIDGE) Y N.º 10 (LIGHTGBM) — WALK-FORWARD ANUAL EXPANSIVO
    # =========================================================================
    log.p("")
    log.p("---")
    log.p("")
    log.p(f"## Entrenamiento walk-forward anual expansivo (30 variables en rango [-0,5, +0,5], embargo {EMBARGO_SESIONES} sesiones)")
    log.p("")
    t_feat = time.time()
    X_mat = transformar_rangos_sh(df, COLS_30)
    assert X_mat.shape == (len(df), 30)
    assert np.isfinite(X_mat).all(), "NaN/Inf tras imputacion en X_mat!"
    assert X_mat.min() >= -0.5 - 1e-12 and X_mat.max() <= 0.5 + 1e-12
    print(f"[{time.time()-t0:.1f}s] Matriz X (30 rangos causales) lista en {time.time()-t_feat:.1f}s", flush=True)

    y_all = df["A_y_s60"].to_numpy(dtype=np.float64)
    pred_ridge = np.full(len(df), np.nan, dtype=np.float64)
    pred_lgbm = np.full(len(df), np.nan, dtype=np.float64)

    ridge_coefs = {}
    lgbm_gain = {}
    lgbm_split = {}

    log.p("| año prueba | inicio train | fin train (tras embargo) | 5 sesiones embargadas | filas train | filas test | tiempo Ridge | tiempo LGBM |")
    log.p("|---|---|---|---|---|---|---|---|")

    for Y in ANIOS_WF:
        tr_dates = sorted(df.loc[df["anio"] < Y, "sesion"].unique())
        assert len(tr_dates) > EMBARGO_SESIONES, f"Pocas sesiones de entrenamiento antes de {Y}"
        emb_dates = tr_dates[-EMBARGO_SESIONES:]
        valid_tr_dates = set(tr_dates[:-EMBARGO_SESIONES])

        m_tr = df["sesion"].isin(valid_tr_dates).to_numpy()
        m_te = (df["anio"] == Y).to_numpy()
        assert df.loc[m_tr, "sesion"].max() < emb_dates[0] < df.loc[m_te, "sesion"].min()

        X_tr, y_tr = X_mat[m_tr], y_all[m_tr]
        X_te = X_mat[m_te]

        # Prueba 9: Ridge(alpha=1000.0)
        tr0 = time.time()
        m9 = Ridge(alpha=1000.0)
        m9.fit(X_tr, y_tr)
        pred_ridge[m_te] = m9.predict(X_te)
        ridge_coefs[Y] = m9.coef_.copy()
        dt_r = time.time() - tr0

        # Prueba 10: LightGBM fijo
        tl0 = time.time()
        m10 = LGBMRegressor(
            num_leaves=31,
            learning_rate=0.05,
            n_estimators=300,
            min_child_samples=5000,
            subsample=0.5,
            subsample_freq=1,
            colsample_bytree=0.8,
            random_state=0,
            n_jobs=-1,
            verbose=-1,
        )
        m10.fit(X_tr, y_tr)
        pred_lgbm[m_te] = m10.predict(X_te)
        g_imp = m10.booster_.feature_importance(importance_type="gain").astype(np.float64)
        s_imp = m10.booster_.feature_importance(importance_type="split").astype(np.float64)
        lgbm_gain[Y] = (g_imp / g_imp.sum() * 100.0) if g_imp.sum() > 0 else np.zeros_like(g_imp)
        lgbm_split[Y] = (s_imp / s_imp.sum() * 100.0) if s_imp.sum() > 0 else np.zeros_like(s_imp)
        dt_l = time.time() - tl0

        log.p(
            f"| {Y} | {tr_dates[0].date()} | {tr_dates[-EMBARGO_SESIONES - 1].date()} | "
            f"{emb_dates[0].date()}..{emb_dates[-1].date()} | {int(m_tr.sum()):,} | {int(m_te.sum()):,} | "
            f"{dt_r:.2f}s | {dt_l:.1f}s |"
        )

    df["pred_ridge"] = pred_ridge
    df["pred_lgbm"] = pred_lgbm
    oos = df[df["anio"].isin(ANIOS_WF)].copy()
    assert oos["pred_ridge"].notna().all() and oos["pred_lgbm"].notna().all()

    rc_mat = np.vstack([ridge_coefs[y] for y in ANIOS_WF])
    imp_ridge = pd.DataFrame({
        "var": COLS_30,
        "mean": rc_mat.mean(axis=0),
        "abs_mean": np.abs(rc_mat).mean(axis=0),
        "sd": rc_mat.std(axis=0, ddof=1),
        "y2024": ridge_coefs[2024],
    }).sort_values("abs_mean", ascending=False)

    lg_mat = np.vstack([lgbm_gain[y] for y in ANIOS_WF])
    ls_mat = np.vstack([lgbm_split[y] for y in ANIOS_WF])
    imp_lgbm = pd.DataFrame({
        "var": COLS_30,
        "gain_pct": lg_mat.mean(axis=0),
        "split_pct": ls_mat.mean(axis=0),
        "gain_2024_pct": lgbm_gain[2024],
    }).sort_values("gain_pct", ascending=False)

    evaluar_modelo("Prueba n.º 9 — Ridge(alpha=1000.0)", 9, LISTON_RIDGE, oos, "pred_ridge", imp_ridge, True, log, min_n=args.min_n)
    evaluar_modelo("Prueba n.º 10 — LightGBM", 10, LISTON_LGBM, oos, "pred_lgbm", imp_lgbm, False, log, min_n=args.min_n)

    c_rl = float(np.corrcoef(oos["pred_ridge"].to_numpy(), oos["pred_lgbm"].to_numpy())[0, 1])
    log.p("")
    log.p("---")
    log.p("")
    log.p(f"Correlación OOS (2018-2024) entre predicciones Ridge y LightGBM: **{c_rl:+.3f}**")
    log.p(f"Tiempo total de Paso 0 + Pruebas 9 y 10: **{time.time()-t0:.1f} s**")
    log.save()
    print(f"Salida guardada en {args.salida}", flush=True)


if __name__ == "__main__":
    main()
