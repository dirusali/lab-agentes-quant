"""Construccion de la tabla intradia v2 (Paso 0 + Pruebas n.º 9 y n.º 10).

Implementa las secciones 1 y 2 de `bitacora/ENCARGO_IMPLEMENTADOR.md`:
  - Periodo estricto: 2016-06-01 a 2024-05-31 (corte inmediato al leer; no se abre nada > 2024-05-31).
  - Limpieza diaria de `contrastes/023`: fuera TIE y BMC; ajuste de AAPL (< 2020-08-31: OHLC/4, V*4) y
    KDP (< 2018-07-10: OHLC * (1 - 103.75/123.66)), aplicado tambien a sus minutos previos a esa fecha
    para mantener `hueco_noche` y `vrel` en la misma escala sin alterar ningun retorno intradia.
  - Universo causal: top-400 acciones por mediana movil de 20 sesiones de Close*Volume con .shift(1).
  - Importa `tabla_ticker` de `bitacora/muestreos_sin_medir/misma_ventana_dias_previos.py` sin tocarlo:
      * Beta diaria de 60 sesiones hasta D-1 contra `SPY/daily.parquet`.
      * Columna `fuente` convertida a int8: 1 = Polygon (vela >= 16:00), 0 = Alpha Vantage.
      * 19 variables de la ventana previa (idea 014) + 8 de periodicidad/BVC (idea 015).
      * Salidas `y_s15`, `yb_s15`, `y_s30`, `yb_s30`, `y_s60`, `yb_s60`, `y2_s60` (entrada H+2).
  - Anade `rs_s60` (log-retorno de SPY en [H+1, H+61)) para retornos simples exactos en pb y euros.
  - Post-proceso causal mensual de las 3 variables cruzadas de semejantes (`z_sem`, `z_menos_sem`, `vrel_sem`):
      * Al inicio de cada mes natural M, con residuos diarios r_i - beta_i * r_SPY de las 250 sesiones
        anteriores a M (minimo 150 sesiones comunes), halla para cada accion sus 10 semejantes de mayor
        correlacion de Pearson entre las acciones del top-400 al cierre de M-1.
      * Calcula en cada (sesion, hora) de M la media de `z` y `vrel` de esas 10 semejantes y `z - z_sem`.

Guarda: `bitacora/contrastes/026_tabla_intradia_v2.parquet`

Uso:
    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/026_construir_tabla_intradia_v2.py
    /opt/lopez_prado/venv/bin/python -u bitacora/contrastes/026_construir_tabla_intradia_v2.py --smoke 15
"""
from __future__ import annotations

import argparse
import glob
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
N_UNIV = 400
FUERA = {"TIE", "BMC"}
SALIDA = "/opt/lab/bitacora/contrastes/026_tabla_intradia_v2.parquet"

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
    try:
        diario = arreglar_diario(t, leer_diario(f"{R}/{t}/daily.parquet"))
        tab = M.tabla_ticker(t, diario, minutos_seguros, spy_min=_SPY_MIN, spy_diario=_SPY_D)
    except Exception as exc:  # noqa: BLE001
        return t, None, repr(exc)
    if tab is None or tab.empty:
        return t, pd.DataFrame(), ""
    tab["sesion"] = pd.to_datetime(tab["sesion"])
    tab["fuente"] = (tab["fuente"] == "polygon").astype(np.int8)
    # Asegurar que todas las columnas de COLS_19 + COLS_8 existan aunque algun dia faltase
    for c in COLS_19 + COLS_8 + ["y_s15", "yb_s15", "y_s30", "yb_s30", "y_s60", "yb_s60", "y2_s60"]:
        if c not in tab.columns:
            tab[c] = np.nan
    return t, tab, ""


def construir_semejantes(X: pd.DataFrame, res_diario: pd.DataFrame, univ_por_dia: dict) -> pd.DataFrame:
    """Anade z_sem, z_menos_sem y vrel_sem de forma estrictamente causal por mes natural."""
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
    n_peers_out = np.zeros(len(X), dtype=np.int16)

    # Indices de filas agrupadas por mes
    mes_grupos = X.groupby("_mes", sort=False).indices
    n_meses_con_pares = 0

    for mes in meses:
        inicio_mes = mes.start_time  # dia 1 del mes M; solo usamos fechas < inicio_mes
        prev_dates = res_dates[res_dates < inicio_mes]
        if len(prev_dates) < 150:
            continue
        win_dates = prev_dates[-250:]
        win = res_mat.loc[win_dates]

        # Candidatos a semejantes: acciones presentes en el top-400 en la ultima sesion anterior a M
        ultima_prev = prev_dates[-1]
        cand_set = univ_por_dia.get(ultima_prev, set())
        cand_cols = [t for t in all_tickers if t in cand_set and win[t].notna().sum() >= 150]
        if len(cand_cols) < 2:
            continue

        # Acciones que necesitan vecinos (todas las que tengan >= 150 sesiones en la ventana)
        row_cols = [t for t in all_tickers if win[t].notna().sum() >= 150]
        if not row_cols:
            continue

        # Matriz de correlacion de Pearson con minimo 150 observaciones comunes (vectorizada)
        sub_cols = sorted(set(row_cols) | set(cand_cols))
        corr_df = win[sub_cols].corr(min_periods=150)

        # Construir matriz dispersa/densa de adyacencia W (n_t x n_t): W[i, j] = 1 si j es uno de los 10 semejantes de i
        W = np.zeros((n_t, n_t), dtype=np.float64)
        cand_in_corr = [c for c in cand_cols if c in corr_df.columns]
        cand_idx_global = np.array([t2i[c] for c in cand_in_corr], dtype=np.int64)
        corr_sub = corr_df.loc[row_cols, cand_in_corr].to_numpy(dtype=np.float64)

        for r_pos, tk in enumerate(row_cols):
            gi = t2i[tk]
            row_c = corr_sub[r_pos].copy()
            # Excluir la propia accion
            self_mask = (cand_idx_global == gi)
            row_c[self_mask] = np.nan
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

        n_meses_con_pares += 1
        idx_m = mes_grupos[mes]
        sub_m = X.iloc[idx_m]

        # Pivotar por (sesion, hora) dentro del mes M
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

        # Producto matricial: para cada (sesion, hora) y accion i, suma sobre sus 10 semejantes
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

    m18 = X["sesion"] >= pd.Timestamp("2018-01-01")
    print(f"semejantes calculados en {n_meses_con_pares}/{len(meses)} meses; "
          f"cobertura z_sem total {X['z_sem'].notna().mean()*100:.2f}%, "
          f"en 2018-2024 {X.loc[m18, 'z_sem'].notna().mean()*100:.2f}%, "
          f"mediana de vecinos validos en 2018-2024: {np.median(n_peers_out[m18]):.0f}")
    return X


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smoke", type=int, default=0, help="Si > 0, corre solo N acciones para prueba de humo")
    ap.add_argument("--workers", type=int, default=7)
    ap.add_argument("--salida", type=str, default=SALIDA)
    args = ap.parse_args()

    t0 = time.time()
    print(f"Inicio construccion tabla intradia v2 | periodo {DESDE.date()} a {HASTA.date()} | smoke={args.smoke}")

    # 1. Cargar SPY diario y en minutos (cortado en 2024-05-31)
    spy_d = leer_diario(f"{R}/SPY/daily.parquet")
    spy_min = {}
    for dia in spy_d.index:
        spy_min[dia] = M._dia_a_arrays(minutos_seguros("SPY", dia))
    rspy_d = np.log(spy_d["Close"].astype(float)).diff()
    print(f"[{time.time()-t0:.1f}s] SPY diario: {len(spy_d)} sesiones; SPY minutos validos: "
          f"{sum(v is not None for v in spy_min.values())}")

    # 2. Universo causal top-400 y residuos diarios para semejantes
    partes = []
    res_diario_dict = {}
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
        liq = (c * v).rolling(20).median().shift(1)
        x = pd.DataFrame({"t": t, "liq": liq})
        x = x[(x.index >= DESDE) & x["liq"].notna()]
        partes.append(x)

        # Residuo diario causal frente a beta_60d * r_SPY (misma beta diaria que tabla_ticker)
        r_d = np.log(c).diff()
        rs_al = rspy_d.reindex(c.index)
        beta_d = (r_d.rolling(60).cov(rs_al) / rs_al.rolling(60).var()).shift(1)
        res_diario_dict[t] = r_d - beta_d * rs_al

    U = pd.concat(partes)
    U["dia"] = U.index
    U["rk"] = U.groupby("dia")["liq"].rank(ascending=False, method="first")
    U = U[U["rk"] <= N_UNIV][["t", "dia"]].reset_index(drop=True)
    univ_por_dia = U.groupby("dia")["t"].apply(set).to_dict()

    tickers = sorted(U["t"].unique())
    print(f"[{time.time()-t0:.1f}s] universo top-{N_UNIV}: {len(U)} acciones-dia, "
          f"{len(tickers)} acciones distintas, {U['dia'].nunique()} sesiones")

    if args.smoke > 0:
        # Escoger acciones con buena liquidez/historia para que haya correlaciones validas
        top_tk = U["t"].value_counts().head(args.smoke).index.tolist()
        tickers = sorted(top_tk)
        U = U[U["t"].isin(tickers)].copy()
        univ_por_dia = U.groupby("dia")["t"].apply(set).to_dict()
        print(f"MODO SMOKE: limitado a {len(tickers)} acciones: {tickers[:10]}")

    res_diario = pd.DataFrame({t: res_diario_dict[t] for t in tickers})

    # 3. Construir tablas por ticker en paralelo (importando misma_ventana_dias_previos.tabla_ticker)
    global _SPY_D, _SPY_MIN
    _SPY_D = spy_d
    _SPY_MIN = spy_min

    # Evitar conflictos de hilos de pyarrow tras fork
    try:
        import pyarrow as pa
        pa.set_cpu_count(1)
        pa.set_io_thread_count(1)
    except Exception:
        pass

    tablas, errores = [], []
    with get_context("fork").Pool(args.workers) as pool:
        for i, (t, tab, err) in enumerate(pool.imap_unordered(_procesar_ticker, tickers, chunksize=1)):
            if err:
                errores.append((t, err))
            elif tab is not None and len(tab):
                tablas.append(tab)
            if (i + 1) % 25 == 0 or (i + 1) == len(tickers):
                print(f"[{time.time()-t0:.1f}s] tablas: {i+1}/{len(tickers)} acciones | errores: {len(errores)}",
                      flush=True)

    if errores:
        print("ERRORES EN TICKERS:", errores[:10])
    X = pd.concat(tablas, ignore_index=True)
    print(f"[{time.time()-t0:.1f}s] filas brutas de tabla_ticker: {len(X)}")

    # 4. Filtrar al universo causal top-400, periodo estricto y filas con y_s60 valido
    X = X.merge(U.rename(columns={"t": "ticker", "dia": "sesion"}), on=["ticker", "sesion"], how="inner")
    X = X[(X["sesion"] >= DESDE) & (X["sesion"] <= HASTA)]
    n_sin_y = int(X["y_s60"].isna().sum())
    X = X[X["y_s60"].notna()].copy()

    # Orden determinista
    X = X.sort_values(["sesion", "hora", "ticker"], kind="mergesort").reset_index(drop=True)
    X["gid"] = X["sesion"].values.astype("datetime64[D]").astype(np.int64)
    X["gsh"] = X["gid"] * 1000 + X["hora"].astype(np.int64)

    # 5. Anadir rs_s60 (log-retorno de SPY en [H+1, H+61)) para retornos simples exactos en euros y pb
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

    # 6. Anadir las 3 variables cruzadas de semejantes (causal por mes natural)
    X = construir_semejantes(X, res_diario, univ_por_dia)

    # 7. Diagnosticos de higiene antes de guardar
    assert X["sesion"].max() <= HASTA, "Fuga de fecha > 2024-05-31!"
    assert not X["ticker"].isin(FUERA).any(), "TIE o BMC presente!"
    assert set(COLS_30).issubset(set(X.columns)), "Faltan columnas predictoras!"

    print("\n=== Resumen de tabla final ===")
    print(f"filas elegibles: {len(X)} (quitadas sin y_s60: {n_sin_y})")
    print(f"acciones distintas: {X['ticker'].nunique()} | sesiones: {X['sesion'].nunique()} "
          f"| 2022-2024 sesiones: {X[X['sesion'] >= '2022-01-01']['sesion'].nunique()}")
    print("sesiones por anio:", X.groupby(X["sesion"].dt.year)["sesion"].nunique().to_dict())
    print("fuente (0=AV, 1=Poly) en 2016-2021:", X[X["sesion"] < "2022-01-01"]["fuente"].value_counts().to_dict())
    print("fuente (0=AV, 1=Poly) en 2022-2024:", X[X["sesion"] >= "2022-01-01"]["fuente"].value_counts().to_dict())
    print("NaN % en las 30 predictoras (2018-2024):")
    m18 = X["sesion"] >= "2018-01-01"
    nan_pct = (X.loc[m18, COLS_30].isna().mean() * 100).round(2)
    print(nan_pct[nan_pct > 0].to_dict() if (nan_pct > 0).any() else "0% NaN en todas")
    print(f"y_s60: media={X['y_s60'].mean():+.4f}, sd={X['y_s60'].std():.4f}, "
          f"min={X['y_s60'].min():.2f}, max={X['y_s60'].max():.2f}")
    print(f"sig_h mediana: {X['sig_h'].median()*100:.3f}%")

    # Guardar parquet (compacto con float32 en las predictoras? Mejor float64 exacto para reproducibilidad)
    out_path = args.salida if args.smoke == 0 else "/tmp/026_smoke.parquet"
    X.to_parquet(out_path, index=False)
    sz_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"[{time.time()-t0:.1f}s] Guardada en {out_path} ({sz_mb:.1f} MB)")


if __name__ == "__main__":
    main()
