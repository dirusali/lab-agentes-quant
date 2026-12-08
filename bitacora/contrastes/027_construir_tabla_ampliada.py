"""027 — Construccion de la tabla intradia ampliada congelada (`027_tabla_intradia_ampliada.parquet`).

Implementa la limpieza, inventario, reutilizacion y construccion de la Pieza 1 (y columnas gratuitas
`r_h_cierre` y `amihud_20d` para Piezas 1 y 4):
  - Corte estricto <= 2024-05-31 en TODOS los ficheros daily e intraday al leerlos.
  - Lista explicita FUERA (16 tickers): TIE, BMC, CBE, CFC, GLK, PTV, RX, BNY, SLE, MI, STI, EP, LIFE,
    BBBY, CA, SHLD.
  - Ajustes diarios auditados: AAPL (< 2020-08-31: OHLC/4, V*4), KDP (< 2018-07-10: OHLC*(1-103.75/123.66)),
    MBI (< 2023-12-26: OHLC*(1-8.00/14.19)).
  - Filtro automatico y causal de bloques (ticker, anio) reutilizados: si en una muestra determinista de
    hasta 20 pares de sesiones del anio la mediana de |ret_intraday_dia - ret_daily_dia| supera 1,0%
    (medido tanto en close-to-close como en open-to-close), se excluye ese bloque (ticker, anio) y se
    documenta en la tabla de salida.
  - Minimo de liquidez causal invariante a splits: ADV_20d >= 1 M$ (mediana 20d de Close*Volume con shift(1)).
  - Reutilizacion: tickers limpios (distintos de MBI) cuyas sesiones validas ya estan 100% presentes en
    `026_tabla_intradia_v2.parquet` (ya con hueco_noche corregido) se reutilizan y solo se lee Open/Close
    intradia para extraer `r_h_cierre`; el resto corre `tabla_ticker` (importado sin tocar de
    `bitacora/muestreos_sin_medir/misma_ventana_dias_previos.py`) extrayendo `r_h_cierre` en la misma pasada.
  - `hueco_noche` se sobreescribe en TODAS las filas con `log(Open_daily(D) / Close_daily(D-1))` de daily limpio.
  - Semejantes (`z_sem`, `z_menos_sem`, `vrel_sem`) recalculados al inicio de cada mes M con todos los tickers
    limpios activos del universo ampliado al cierre de M-1 (>= 150 de las 250 sesiones estrictamente < M).

Guarda:
  - `bitacora/contrastes/027_tabla_intradia_ampliada.parquet`
  - `bitacora/contrastes/027_construir_tabla_ampliada.salida.md`
"""
from __future__ import annotations

import os
import sys
import time
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "/opt/lab")
from bitacora.muestreos_sin_medir import misma_ventana_dias_previos as M  # noqa: E402

R = Path("/opt/lopez_prado/src/machine_learning/data/raw_stocks")
TABLA_026 = "/opt/lab/bitacora/contrastes/026_tabla_intradia_v2.parquet"
SALIDA_PARQUET = "/opt/lab/bitacora/contrastes/027_tabla_intradia_ampliada.parquet"
SALIDA_MD = "/opt/lab/bitacora/contrastes/027_construir_tabla_ampliada.salida.md"

DESDE = pd.Timestamp("2016-06-01")
HASTA = pd.Timestamp("2024-05-31")
ADV_MIN = 1_000_000.0  # 1 M$ causal, invariante a splits

FUERA = {
    "TIE", "BMC", "CBE", "CFC", "GLK", "PTV", "RX",
    "BNY",
    "SLE", "MI", "STI", "EP", "LIFE", "BBBY",
    "CA", "SHLD",
}
FUERA_MOTIVO = {
    "TIE": "corrupta (saltos extremos)", "BMC": "corrupta (saltos extremos)",
    "CBE": "corrupta (saltos extremos)", "CFC": "corrupta (saltos extremos)",
    "GLK": "corrupta (saltos extremos)", "PTV": "corrupta (saltos extremos)",
    "RX": "corrupta (saltos extremos)",
    "BNY": "instrumento distinto daily (BK) vs intraday (fondo muni)",
    "SLE": "micro-cap / reverse splits / vol cero", "MI": "micro-cap / reverse splits / vol cero",
    "STI": "micro-cap / reverse splits / vol cero", "EP": "micro-cap / reverse splits / vol cero",
    "LIFE": "micro-cap / reverse splits / vol cero", "BBBY": "micro-cap / quiebra / reverse splits",
    "CA": "serie testimonial (<180 dias / <30 velas RTH)",
    "SHLD": "serie testimonial (<180 dias / <30 velas RTH)",
}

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

# Globales solo lectura para workers fork
_SPY_D: pd.DataFrame | None = None
_SPY_MIN: dict | None = None
_DIARIOS: dict[str, pd.DataFrame] = {}
_REUSAR_SESIONES: dict[str, list[pd.Timestamp]] = {}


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


def leer_diario(p: Path) -> pd.DataFrame:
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


def minutos_seguros(ticker: str, dia: pd.Timestamp) -> pd.DataFrame | None:
    if dia > HASTA:
        return None
    p = R / ticker / "intraday" / f"{dia.strftime('%Y-%m-%d')}.parquet"
    if not p.exists():
        return None
    try:
        m = pd.read_parquet(p)
    except Exception:
        return None
    if m is None or m.empty:
        return None
    if ticker == "AAPL" and dia < AAPL_SPLIT:
        m = m.copy()
        for c in ("Open", "High", "Low", "Close"):
            if c in m.columns:
                m[c] = m[c] / 4.0
        if "Volume" in m.columns:
            m["Volume"] = m["Volume"] * 4.0
    elif ticker == "KDP" and dia < KDP_DIV:
        m = m.copy()
        for c in ("Open", "High", "Low", "Close"):
            if c in m.columns:
                m[c] = m[c] * KDP_FAC
    return m


def _close_cierre_rth(c_arr: np.ndarray) -> float:
    """Ultimo cierre valido en los ultimos 5 minutos RTH [15:55..15:59] (indices 385..389).
    Devuelve NaN en medias sesiones (evita contaminar r_h_cierre con sesiones cortas)."""
    for j in (389, 388, 387, 386, 385):
        v = c_arr[j]
        if np.isfinite(v) and v > 0:
            return float(v)
    return np.nan


def _chequear_reutilizacion_ticker(t: str) -> list[tuple]:
    """Comprueba para cada anio de `t` si daily e intraday corresponden al mismo activo."""
    d = _DIARIOS[t]
    ip = R / t / "intraday"
    ifiles = sorted([
        f.name for f in ip.iterdir()
        if f.name.endswith(".parquet") and "2016-06-01" <= f.name[:10] <= "2024-05-31"
    ])
    by_y: dict[int, list[str]] = {}
    for fn in ifiles:
        by_y.setdefault(int(fn[:4]), []).append(fn)

    flags = []
    for y, fns in sorted(by_y.items()):
        if len(fns) < 2:
            continue
        step = max(1, (len(fns) - 1) // 20)
        idxs = list(range(1, len(fns), step))[:20]
        d_oc, d_cc = [], []
        for k in idxs:
            dt0, dt1 = pd.Timestamp(fns[k - 1][:10]), pd.Timestamp(fns[k][:10])
            if dt0 not in d.index or dt1 not in d.index:
                continue
            try:
                m0 = pd.read_parquet(ip / fns[k - 1], columns=["Open", "Close"])
                m1 = pd.read_parquet(ip / fns[k], columns=["Open", "Close"])
            except Exception:
                continue

            def _oc(m):
                if m is None or m.empty:
                    return np.nan, np.nan
                mod = (m.index.hour * 60 + m.index.minute) - 570
                ok = (mod >= 0) & (mod < 390)
                if ok.sum() < 50:
                    return np.nan, np.nan
                ms = m.iloc[np.flatnonzero(ok)]
                return float(ms["Open"].iloc[0]), float(ms["Close"].iloc[-1])

            o0, c0 = _oc(m0)
            o1, c1 = _oc(m1)
            if not (all(np.isfinite([o0, c0, o1, c1])) and min(o0, c0, o1, c1) > 0):
                continue
            od1, cd1, cd0 = float(d.loc[dt1, "Open"]), float(d.loc[dt1, "Close"]), float(d.loc[dt0, "Close"])
            if np.isfinite(od1) and np.isfinite(cd1) and od1 > 0 and cd1 > 0:
                d_oc.append(abs(np.log(c1 / o1) - np.log(cd1 / od1)))
            if np.isfinite(cd0) and np.isfinite(cd1) and cd0 > 0 and cd1 > 0:
                d_cc.append(abs(np.log(c1 / c0) - np.log(cd1 / cd0)))
        if len(d_cc) >= 3 or len(d_oc) >= 3:
            moc = float(np.median(d_oc)) if d_oc else 0.0
            mcc = float(np.median(d_cc)) if d_cc else 0.0
            if max(moc, mcc) > 0.01:
                flags.append((t, y, len(fns), len(d_cc), moc, mcc))
    return flags


def _extraer_rh_cierre_reusado(t: str) -> tuple[str, pd.DataFrame | None, str | None]:
    """Para tickers reutilizados de 026, extrae unicamente r_h_cierre leyendo solo Open/Close."""
    try:
        sesiones = _REUSAR_SESIONES[t]
        ip = R / t / "intraday"
        rows = []
        for dia in sesiones:
            p = ip / f"{dia.strftime('%Y-%m-%d')}.parquet"
            if not p.exists():
                continue
            try:
                m = pd.read_parquet(p, columns=["Open", "Close"])
            except Exception:
                continue
            if m is None or m.empty:
                continue
            mod = (m.index.hour * 60 + m.index.minute) - 570
            ok = (mod >= 0) & (mod < 390)
            if not ok.any():
                continue
            mod_ok = np.asarray(mod)[ok]
            o_arr = np.full(390, np.nan)
            c_arr = np.full(390, np.nan)
            o_arr[mod_ok] = m["Open"].astype(float).to_numpy()[ok]
            c_arr[mod_ok] = m["Close"].astype(float).to_numpy()[ok]
            c_end = _close_cierre_rth(c_arr)
            if not np.isfinite(c_end):
                continue
            for H in M.DECISIONES:
                pe = M._px(o_arr, c_arr, H + 1)
                if np.isfinite(pe) and pe > 0:
                    rows.append((t, dia, H, float(np.log(c_end / pe))))
        if not rows:
            return t, pd.DataFrame(columns=["ticker", "sesion", "hora", "r_h_cierre"]), None
        return t, pd.DataFrame(rows, columns=["ticker", "sesion", "hora", "r_h_cierre"]), None
    except Exception as e:
        return t, None, repr(e)


def _procesar_ticker_nuevo(t: str) -> tuple[str, pd.DataFrame | None, str | None]:
    """Corre tabla_ticker + extrae r_h_cierre en una sola pasada de lectura de minutos."""
    try:
        d = _DIARIOS[t]
        rh_map: dict[tuple[pd.Timestamp, int], float] = {}

        def cargar_y_medir(tk: str, dia: pd.Timestamp) -> pd.DataFrame | None:
            m = minutos_seguros(tk, dia)
            if tk == t and m is not None and not m.empty and dia >= DESDE:
                mod = (m.index.hour * 60 + m.index.minute) - 570
                ok = (mod >= 0) & (mod < 390)
                if ok.any():
                    mod_ok = np.asarray(mod)[ok]
                    o_arr = np.full(390, np.nan)
                    c_arr = np.full(390, np.nan)
                    o_arr[mod_ok] = m["Open"].astype(float).to_numpy()[ok]
                    c_arr[mod_ok] = m["Close"].astype(float).to_numpy()[ok]
                    c_end = _close_cierre_rth(c_arr)
                    if np.isfinite(c_end):
                        for H in M.DECISIONES:
                            pe = M._px(o_arr, c_arr, H + 1)
                            if np.isfinite(pe) and pe > 0:
                                rh_map[(dia, H)] = float(np.log(c_end / pe))
            return m

        tab = M.tabla_ticker(t, d, cargar_y_medir, spy_min=_SPY_MIN, spy_diario=_SPY_D)
        if tab is None or tab.empty:
            return t, None, None
        tab["fuente"] = (tab["fuente"] == "polygon").astype(np.int8)
        tab["sesion"] = pd.to_datetime(tab["sesion"]).dt.normalize()
        tab = tab[(tab["sesion"] >= DESDE) & (tab["sesion"] <= HASTA)].copy()
        if tab.empty:
            return t, None, None
        tab["r_h_cierre"] = [rh_map.get((s, int(h)), np.nan) for s, h in zip(tab["sesion"], tab["hora"])]
        return t, tab, None
    except Exception as e:
        return t, None, repr(e)


def construir_semejantes(X: pd.DataFrame, res_diario: pd.DataFrame, univ_por_dia: dict) -> pd.DataFrame:
    """Post-proceso causal mensual de z_sem, z_menos_sem, vrel_sem sobre el universo ampliado."""
    all_tickers = sorted(res_diario.columns)
    t2i = {t: i for i, t in enumerate(all_tickers)}
    n_t = len(all_tickers)

    res_mat = res_diario[all_tickers].sort_index()
    res_dates = res_mat.index

    X = X.copy()
    X["_mes"] = X["sesion"].dt.to_period("M")
    meses = sorted(X["_mes"].unique())

    z_sem_out = np.full(len(X), np.nan, dtype=np.float64)
    vrel_sem_out = np.full(len(X), np.nan, dtype=np.float64)
    n_peers_out = np.zeros(len(X), dtype=np.int16)

    mes_grupos = X.groupby("_mes", sort=False).indices
    n_meses = 0

    for mes in meses:
        inicio_mes = mes.start_time
        prev_dates = res_dates[res_dates < inicio_mes]
        if len(prev_dates) < 150:
            continue
        win_dates = prev_dates[-250:]
        win = res_mat.loc[win_dates]

        ultima_prev = prev_dates[-1]
        cand_set = univ_por_dia.get(ultima_prev, set())
        cand_cols = [t for t in all_tickers if t in cand_set and win[t].notna().sum() >= 150]
        if len(cand_cols) < 2:
            continue
        row_cols = [t for t in all_tickers if win[t].notna().sum() >= 150]
        if not row_cols:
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
            if ok.sum() == 0:
                continue
            ok_pos = np.flatnonzero(ok)
            vals = row_c[ok_pos]
            if len(vals) > 10:
                top_local = np.argpartition(vals, -10)[-10:]
                chosen = cand_idx_global[ok_pos[top_local]]
            else:
                chosen = cand_idx_global[ok_pos]
            W[gi, chosen] = 1.0

        n_meses += 1
        idx_m = mes_grupos[mes]
        sub_m = X.iloc[idx_m]

        gsh_m = sub_m["gsh"].to_numpy()
        ti_m = sub_m["ticker"].map(t2i).to_numpy(dtype=np.int64)
        z_m = sub_m["z"].to_numpy(dtype=np.float64)
        v_m = sub_m["vrel"].to_numpy(dtype=np.float64)

        ugsh, inv_g = np.unique(gsh_m, return_inverse=True)
        n_g = len(ugsh)

        Z_mat = np.zeros((n_g, n_t), dtype=np.float64)
        Z_ok = np.zeros((n_g, n_t), dtype=np.float64)
        V_mat = np.zeros((n_g, n_t), dtype=np.float64)
        V_ok = np.zeros((n_g, n_t), dtype=np.float64)

        fz = np.isfinite(z_m)
        Z_mat[inv_g[fz], ti_m[fz]] = z_m[fz]
        Z_ok[inv_g[fz], ti_m[fz]] = 1.0

        fv = np.isfinite(v_m)
        V_mat[inv_g[fv], ti_m[fv]] = v_m[fv]
        V_ok[inv_g[fv], ti_m[fv]] = 1.0

        sum_z = Z_mat @ W.T
        cnt_z = Z_ok @ W.T
        sum_v = V_mat @ W.T
        cnt_v = V_ok @ W.T

        cz = cnt_z[inv_g, ti_m]
        sz = sum_z[inv_g, ti_m]
        cv = cnt_v[inv_g, ti_m]
        sv = sum_v[inv_g, ti_m]

        with np.errstate(divide="ignore", invalid="ignore"):
            z_sem_out[idx_m] = np.where(cz > 0, sz / cz, np.nan)
            vrel_sem_out[idx_m] = np.where(cv > 0, sv / cv, np.nan)
        n_peers_out[idx_m] = cz.astype(np.int16)

    X["z_sem"] = z_sem_out
    X["z_menos_sem"] = X["z"] - X["z_sem"]
    X["vrel_sem"] = vrel_sem_out
    X = X.drop(columns=["_mes"])
    return X, n_meses, len(meses), n_peers_out


def main():
    t0 = time.time()
    log = Log(SALIDA_MD)
    log.p("# 027 — Construcción de la tabla intradía ampliada (`027_tabla_intradia_ampliada.parquet`)")
    log.p("")

    # 1. Inventario real de raw_stocks (<= 2024-05-31)
    dirs = sorted([p.name for p in R.iterdir() if p.is_dir()])
    vacios, solo_diario_sin_intra, cortos_diario, fuera_audit, limpios = [], [], [], [], []
    early_end = []
    intra_dates_by_ticker: dict[str, set[pd.Timestamp]] = {}

    for t in dirs:
        if t == "SPY":
            continue
        dp = R / t / "daily.parquet"
        ip = R / t / "intraday"
        has_d = dp.exists()
        ifiles = sorted([
            f.name for f in ip.iterdir()
            if f.name.endswith(".parquet") and f.name[:10] <= "2024-05-31"
        ]) if ip.exists() else []
        if not has_d and not ifiles:
            vacios.append(t)
            continue
        if t in FUERA:
            fuera_audit.append((t, has_d, len(ifiles), FUERA_MOTIVO[t]))
            continue
        if not has_d:
            continue
        if not ifiles:
            solo_diario_sin_intra.append(t)
            continue
        d = arreglar_diario(t, leer_diario(dp))
        if len(d) < 300:
            cortos_diario.append((t, len(d), len(ifiles)))
            continue
        limpios.append(t)
        _DIARIOS[t] = d
        intra_dates_by_ticker[t] = {
            pd.Timestamp(fn[:10]) for fn in ifiles if "2016-06-01" <= fn[:10] <= "2024-05-31"
        }
        if ifiles[-1][:10] < "2024-05-01":
            early_end.append((t, len(ifiles), ifiles[0][:10], ifiles[-1][:10]))

    n_daily_no_intra_total = len(solo_diario_sin_intra) + sum(1 for x in fuera_audit if x[1] and x[2] == 0)

    log.p("## 1. Inventario de disco y limpieza (`<= 2024-05-31`)")
    log.p("")
    log.p(f"- Subdirectorios en `raw_stocks`: **{len(dirs)}** ({len(dirs)-1} acciones + `SPY`).")
    log.p(f"- Carpetas vacías (sin `daily.parquet` ni `intraday/ <= 2024-05-31`): **{len(vacios)}** (bajas históricas del S&P 500 sin datos en disco).")
    log.p(f"- Tickers con `daily.parquet` y **0 ficheros `intraday/`**: **{n_daily_no_intra_total}** ({len(solo_diario_sin_intra)} fuera de `FUERA` + {sum(1 for x in fuera_audit if x[1] and x[2]==0)} dentro de `FUERA`).")
    log.p(f"- Lista explícita `FUERA`: **{len(fuera_audit)}** tickers excluidos.")
    log.p(f"- Series diarias cortas (`< 300` sesiones hasta `2024-05-31`): **{len(cortos_diario)}** ({', '.join(f'{t}({nd}d)' for t, nd, _ in cortos_diario)}).")
    log.p(f"- **Tickers limpios candidatos**: **{len(limpios)}**.")
    log.p(f"- **Ajustes diarios aplicados**: `AAPL` (`< 2020-08-31`: OHLC/4, V×4), `KDP` (`< 2018-07-10`: OHLC×{KDP_FAC:.6f}), `MBI` (`< 2023-12-26`: OHLC×{MBI_FAC:.6f}, dividendo especial de $8,00 sobre cierre $14,19).")
    log.p(f"- **Sesgo de supervivencia auditado**: entre los {len(limpios)} tickers limpios, solo **{len(early_end)}** terminan sus ficheros de minutos antes de `2024-05-01`: "
          + ", ".join(f"`{t}` ({f0}..{f1}, {nf}d)" for t, nf, f0, f1 in early_end)
          + " (los 3 son cambios de ticker/clase, no quiebras). Las ~145 bajas reales del S&P 500 no tienen datos en disco: **sí existe sesgo de supervivencia** en el listado.")
    log.p("")
    log.p("### Tabla de exclusiones `FUERA` (16 tickers)")
    log.p("")
    log.p("| ticker | daily | ficheros intraday (<=2024-05-31) | motivo |")
    log.p("|---|---:|---:|---|")
    for t, hd, ni, mot in sorted(fuera_audit):
        log.p(f"| `{t}` | {'sí' if hd else 'no'} | {ni} | {mot} |")
    log.p("")

    # Evitar conflictos de hilos de pyarrow tras fork
    try:
        import pyarrow as pa
        pa.set_cpu_count(1)
        pa.set_io_thread_count(1)
    except Exception:
        pass

    # 2. Filtro automatico de bloques (ticker, anio) reutilizados
    t_flt = time.time()
    bloques_malos = []
    with get_context("fork").Pool(7) as pool:
        for res in pool.imap_unordered(_chequear_reutilizacion_ticker, limpios, chunksize=4):
            bloques_malos.extend(res)
    bloques_malos.sort()
    malos_set = {(t, y) for t, y, _, _, _, _ in bloques_malos}

    log.p(f"## 2. Filtro automático de bloques `(ticker, año)` reutilizados ({time.time()-t_flt:.1f}s)")
    log.p("")
    log.p("Regla: mediana de `|ret_intraday_dia - ret_daily_dia| > 1,0%` (comprobado en open-to-close y close-to-close sobre muestra determinista de hasta 20 sesiones del año).")
    log.p("")
    log.p(f"Bloques `(ticker, año)` excluidos: **{len(bloques_malos)}** (en **{len({x[0] for x in bloques_malos})}** tickers).")
    log.p("")
    log.p("| ticker | año | ficheros intradía | muestra pares | med |r_i - r_d| (O→C) | med |r_i - r_d| (C→C) |")
    log.p("|---|---:|---:|---:|---:|---:|")
    for t, y, nf, ns, moc, mcc in bloques_malos:
        log.p(f"| `{t}` | {y} | {nf} | {ns} | {moc*100:.2f}% | {mcc*100:.2f}% |")
    log.p("")

    # 3. Cargar SPY diario y minutos, y calcular diarios limpios (ADV_20d, hueco_limpio, amihud_20d, top400, res_diario)
    spy_d = leer_diario(R / "SPY" / "daily.parquet")
    spy_min = {dia: M._dia_a_arrays(minutos_seguros("SPY", dia)) for dia in spy_d.index}
    rspy_d = np.log(spy_d["Close"].astype(float)).diff()

    global _SPY_D, _SPY_MIN
    _SPY_D = spy_d
    _SPY_MIN = spy_min

    meta_parts = []
    res_diario_dict = {}
    for t in limpios:
        d = _DIARIOS[t]
        o = d["Open"].astype(float)
        c = d["Close"].astype(float)
        v = d["Volume"].astype(float)
        dv = c * v
        adv = dv.rolling(20).median().shift(1)
        r_d = np.log(c).diff()
        c_prev = c.shift(1)
        ok_gap = (o > 0) & (c_prev > 0)
        gap = pd.Series(np.nan, index=d.index, dtype=np.float64)
        gap.loc[ok_gap] = np.log(o.loc[ok_gap] / c_prev.loc[ok_gap])

        # amihud_20d: mediana movil de 20 sesiones hasta D-1 de |r_diario| / (Close * Volume)
        amihud_raw = pd.Series(np.nan, index=d.index, dtype=np.float64)
        ok_am = np.isfinite(r_d) & np.isfinite(dv) & (dv > 0)
        amihud_raw.loc[ok_am] = np.abs(r_d.loc[ok_am]) / dv.loc[ok_am]
        amihud_20d = amihud_raw.rolling(20, min_periods=10).median().shift(1)

        rs_al = rspy_d.reindex(c.index)
        beta_d = (r_d.rolling(60).cov(rs_al) / rs_al.rolling(60).var()).shift(1)
        res_diario_dict[t] = r_d - beta_d * rs_al

        sub = pd.DataFrame({
            "ticker": t,
            "sesion": d.index,
            "adv_20d": adv.to_numpy(dtype=np.float64),
            "hueco_limpio": gap.to_numpy(dtype=np.float64),
            "amihud_20d": amihud_20d.to_numpy(dtype=np.float64),
        })
        sub = sub[(sub["sesion"] >= DESDE) & (sub["sesion"] <= HASTA) & sub["adv_20d"].notna()]
        meta_parts.append(sub)

    meta = pd.concat(meta_parts, ignore_index=True)
    # Ranking causal diario de ADV_20d entre todos los tickers limpios activos ese dia
    meta["rk_adv"] = meta.groupby("sesion")["adv_20d"].rank(ascending=False, method="first")
    meta["top400"] = (meta["rk_adv"] <= 400).astype(np.int8)
    # Universo ampliado elegible causal por dia (ADV_20d >= 1 M$)
    meta_ok = meta[meta["adv_20d"] >= ADV_MIN].copy()
    univ_por_dia = meta_ok.groupby("sesion")["ticker"].apply(set).to_dict()

    # 4. Decidir que tickers se reutilizan de 026_tabla_intradia_v2.parquet vs los que corren tabla_ticker
    df026 = pd.read_parquet(TABLA_026)
    df026["sesion"] = pd.to_datetime(df026["sesion"]).dt.normalize()
    ses_026_by_t = df026.groupby("ticker")["sesion"].apply(set).to_dict()

    # Sesiones elegibles (ADV >= 1M$ y con fichero intradia y fecha >= 2016-07-01 tras warm-up)
    meta_elig_by_t = meta_ok[meta_ok["sesion"] >= pd.Timestamp("2016-07-01")].groupby("ticker")["sesion"].apply(set).to_dict()

    reusar_tickers, nuevos_tickers = [], []
    for t in limpios:
        if t == "MBI" or t not in ses_026_by_t:
            nuevos_tickers.append(t)
            continue
        elig_con_intra = meta_elig_by_t.get(t, set()) & intra_dates_by_ticker.get(t, set())
        faltan = elig_con_intra - ses_026_by_t[t]
        # Quitamos medias sesiones o dias donde falto SPY (<= 15 dias tipicos de medias sesiones)
        # Mas seguro: reutilizar solo si 0 sesiones fuera de top400 entre sus sesiones con intradia
        fuera_top400 = set(meta_ok.loc[(meta_ok["ticker"] == t) & (meta_ok["top400"] == 0), "sesion"]) & intra_dates_by_ticker.get(t, set())
        if len(fuera_top400) == 0 and len(faltan) <= 25:
            reusar_tickers.append(t)
            _REUSAR_SESIONES[t] = sorted(ses_026_by_t[t])
        else:
            nuevos_tickers.append(t)

    print(f"[{time.time()-t0:.1f}s] Reutilizados de 026: {len(reusar_tickers)} | A construir con tabla_ticker: {len(nuevos_tickers)}", flush=True)

    # 5A. Extraer r_h_cierre para reutilizados de 026
    t_re = time.time()
    rh_parts = []
    with get_context("fork").Pool(7) as pool:
        for i, (t, rh_df, err) in enumerate(pool.imap_unordered(_extraer_rh_cierre_reusado, reusar_tickers, chunksize=2)):
            if err:
                print(f"  ERROR rh_cierre {t}: {err}", flush=True)
            elif rh_df is not None and len(rh_df):
                rh_parts.append(rh_df)
    rh_reus = pd.concat(rh_parts, ignore_index=True) if rh_parts else pd.DataFrame(columns=["ticker", "sesion", "hora", "r_h_cierre"])
    df_reus = df026[df026["ticker"].isin(set(reusar_tickers))].drop(columns=["z_sem", "z_menos_sem", "vrel_sem", "gid", "gsh", "rs_s60"], errors="ignore").copy()
    df_reus = df_reus.merge(rh_reus, on=["ticker", "sesion", "hora"], how="left")
    print(f"[{time.time()-t0:.1f}s] Reutilizados listos ({time.time()-t_re:.1f}s): {len(df_reus):,} filas, r_h_cierre cov={df_reus['r_h_cierre'].notna().mean()*100:.2f}%", flush=True)

    # 5B. Correr tabla_ticker para el resto (en paralelo, 7 workers)
    t_nv = time.time()
    tab_nuevos, errores = [], []
    with get_context("fork").Pool(7) as pool:
        for i, (t, tab, err) in enumerate(pool.imap_unordered(_procesar_ticker_nuevo, nuevos_tickers, chunksize=1)):
            if err:
                errores.append((t, err))
            elif tab is not None and len(tab):
                tab_nuevos.append(tab)
            if (i + 1) % 30 == 0 or (i + 1) == len(nuevos_tickers):
                print(f"[{time.time()-t0:.1f}s] nuevos: {i+1}/{len(nuevos_tickers)} | errores: {len(errores)}", flush=True)
    if errores:
        log.p(f"ADVERTENCIA — errores en tabla_ticker: {errores[:10]}")

    df_nuevos = pd.concat(tab_nuevos, ignore_index=True) if tab_nuevos else pd.DataFrame()
    print(f"[{time.time()-t0:.1f}s] Nuevos listos ({time.time()-t_nv:.1f}s): {len(df_nuevos):,} filas", flush=True)

    # 6. Combinar, aplicar filtro causal de liquidez (>= 1 M$), filtro de bloques reutilizados, hueco_noche limpio, amihud_20d y rs_s60
    X = pd.concat([df_reus, df_nuevos], ignore_index=True)
    X["sesion"] = pd.to_datetime(X["sesion"]).dt.normalize()
    X = X[(X["sesion"] >= DESDE) & (X["sesion"] <= HASTA)]
    X = X[X["y_s60"].notna()].copy()

    # Merge con meta diaria limpia (adv_20d, hueco_limpio, amihud_20d, top400, rk_adv)
    X = X.merge(meta[["ticker", "sesion", "adv_20d", "hueco_limpio", "amihud_20d", "top400", "rk_adv"]],
                on=["ticker", "sesion"], how="inner")

    n_antes_adv = len(X)
    X = X[X["adv_20d"] >= ADV_MIN].copy()
    n_quit_adv = n_antes_adv - len(X)

    # Sobreescribir hueco_noche con hueco_limpio (100% daily.parquet) y liq consistente
    X["hueco_noche"] = X["hueco_limpio"]
    X = X.drop(columns=["hueco_limpio"])

    # Excluir bloques (ticker, anio) reutilizados
    n_antes_reut = len(X)
    if malos_set:
        anios_col = X["sesion"].dt.year.to_numpy()
        tks_col = X["ticker"].to_numpy()
        keep = np.array([(tk, int(yr)) not in malos_set for tk, yr in zip(tks_col, anios_col)], dtype=bool)
        X = X[keep].copy()
    n_quit_reut = n_antes_reut - len(X)

    # Orden determinista + gid + gsh
    X = X.sort_values(["sesion", "hora", "ticker"], kind="mergesort").reset_index(drop=True)
    X["gid"] = X["sesion"].values.astype("datetime64[D]").astype(np.int64)
    X["gsh"] = X["gid"] * 1000 + X["hora"].astype(np.int64)

    # Anadir rs_s60
    rs_map = {}
    for dia, sa in spy_min.items():
        if sa is None:
            continue
        for H in M.DECISIONES:
            pe_s = M._px(sa["O"], sa["C"], H + 1)
            px_s = M._px(sa["O"], sa["C"], H + 1 + 60)
            if np.isfinite(pe_s) and np.isfinite(px_s):
                rs_map[(pd.Timestamp(dia), H)] = float(np.log(px_s / pe_s))
    X["rs_s60"] = [rs_map.get((d, int(h)), np.nan) for d, h in zip(X["sesion"], X["hora"])]
    X = X[X["rs_s60"].notna()].copy().reset_index(drop=True)

    # 7. Recalcular semejantes (z_sem, z_menos_sem, vrel_sem) sobre el universo ampliado
    t_sem = time.time()
    res_diario = pd.DataFrame({t: res_diario_dict[t] for t in sorted(X["ticker"].unique())})
    X, n_meses, tot_meses, n_peers = construir_semejantes(X, res_diario, univ_por_dia)
    print(f"[{time.time()-t0:.1f}s] Semejantes ampliados listos ({time.time()-t_sem:.1f}s)", flush=True)

    # 8. Comprobaciones de seguridad
    assert X["sesion"].max() <= HASTA, "FUGA DE FECHA > 2024-05-31!"
    assert not X["ticker"].isin(FUERA).any(), "TICKER DE FUERA PRESENTE!"
    assert set(COLS_30).issubset(set(X.columns)), "FALTAN COLUMNAS PREDICTORAS!"
    assert X["hueco_noche"].abs().gt(0.25).mean() < 0.001, "BUG DE HUECO_NOCHE NO CORREGIDO!"

    # Guardar tabla congelada
    X.to_parquet(SALIDA_PARQUET, index=False)
    sz_mb = os.path.getsize(SALIDA_PARQUET) / (1024 * 1024)

    # 9. Resumen en salida.md
    X["anio"] = X["sesion"].dt.year
    m18 = X["anio"] >= 2018
    log.p("## 3. Resumen de `027_tabla_intradia_ampliada.parquet`")
    log.p("")
    log.p(f"- Tickers reutilizados de `026`: **{len(reusar_tickers)}**; recalculados con `tabla_ticker`: **{len(nuevos_tickers)}**.")
    log.p(f"- Filas descartadas por `ADV_20d < 1 M$`: **{n_quit_adv:,}**; por bloques `(ticker, año)` reutilizados: **{n_quit_reut:,}**.")
    log.p(f"- **Filas finales**: **{len(X):,}** | **Tickers**: **{X['ticker'].nunique()}** | **Sesiones**: **{X['sesion'].nunique()}** | Tamaño en disco: **{sz_mb:.1f} MB**.")
    log.p(f"- Control `hueco_noche`: `|hueco_noche| > 0,25` en **{int(X['hueco_noche'].abs().gt(0.25).sum())}** filas ({X['hueco_noche'].abs().gt(0.25).mean()*100:.4f}%), rango `[{X['hueco_noche'].min():+.3f}, {X['hueco_noche'].max():+.3f}]`.")
    log.p(f"- Cobertura `r_h_cierre`: **{X['r_h_cierre'].notna().mean()*100:.2f}%** (en `hora == 300`: **{X.loc[X['hora']==300, 'r_h_cierre'].notna().mean()*100:.2f}%**).")
    log.p(f"- Cobertura `amihud_20d`: **{X['amihud_20d'].notna().mean()*100:.2f}%**.")
    log.p(f"- Semejantes ampliados: {n_meses}/{tot_meses} meses; cobertura `z_sem` 2018-2024: **{X.loc[m18, 'z_sem'].notna().mean()*100:.2f}%**, mediana vecinos: **{np.median(n_peers[m18]):.0f}**.")
    log.p("")
    log.p("### Cobertura anual (acciones medias por sesión-hora: total, top-400 y tramo #401+)")
    log.p("")
    log.p("| año | sesiones | filas | acc/sh total | acc/sh top-400 | acc/sh #401+ | fuente Polygon % |")
    log.p("|---|---:|---:|---:|---:|---:|---:|")
    for yr, g in X.groupby("anio"):
        n_sh = g["gsh"].nunique()
        acc_tot = len(g) / n_sh
        acc_t4 = (g["top400"] == 1).sum() / n_sh
        acc_401 = (g["top400"] == 0).sum() / n_sh
        poly_pct = g["fuente"].mean() * 100.0
        log.p(f"| {yr} | {g['sesion'].nunique()} | {len(g):,} | {acc_tot:.1f} | {acc_t4:.1f} | {acc_401:.1f} | {poly_pct:.1f}% |")
    log.p("")
    log.p(f"Tiempo total construcción tabla ampliada: **{(time.time()-t0)/60.0:.2f} min** ({time.time()-t0:.1f} s)")
    log.save()
    print(f"Guardado en {SALIDA_PARQUET} y {SALIDA_MD}", flush=True)


if __name__ == "__main__":
    main()
