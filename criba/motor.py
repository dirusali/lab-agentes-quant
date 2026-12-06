"""El motor de la criba. NINGÚN AGENTE PUEDE MODIFICAR ESTE FICHERO.

Por qué está protegido
----------------------
Si el agente que busca ventaja puede además editar la regla que mide, acabará
midiendo mal. No por malicia: porque ajustar la medida hasta que dé bien es el
camino de menor resistencia. Aquí vive la medida; las hipótesis viven en
`criba/muestreos/`.

Qué hace
--------
Recibe una hipótesis de muestreo -una función que dice EN QUÉ INSTANTES mirar- y
la pasa por tres puertas. Se para en la primera que falle.

  Puerta 1  ¿Encuentra movimiento?   Sin etiquetas y sin modelo.
  Puerta 2  ¿Hay asimetría?          Con etiquetas, sin modelo.
  Puerta 3  ¿La hay con modelo?      20 variables, walk-forward año a año.

Las tres se miden SIEMPRE contra un grupo de control: las mismas acciones y el
mismo periodo, en días sin evento. Entre 2016 y 2024 el mercado subió, así que
sin control cualquier cosa parece que funciona.

Las 20 variables salen todas de precio diario y contexto de mercado, y NO
dependen de cómo muestrees. Eso es a propósito: así la misma criba compara
hipótesis distintas en igualdad de condiciones.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ_DATOS = os.environ.get("LAB_DATOS", "/opt/lopez_prado/src/machine_learning/data/raw_stocks")
HORIZONTE = 5          # por defecto; se puede cambiar con --horizonte
LOOKBACK = 20
MIN_SESIONES_EVENTO = 30

# Por encima de este plazo las ventanas de dias contiguos se solapan tanto que
# agrupar el error por sesion deja de valer: dos dias seguidos comparten casi
# toda la ventana. A partir de aqui se agrupa por semana (lo hace correr.py).
HORIZONTE_SOLAPE = 5

# Tramos de mercado a la baja o lateral. La regla de decisión exige que la idea
# no se derrumbe aquí, por bueno que sea el agregado.
TRAMOS_MALOS = [("2018-10-01", "2018-12-31"), ("2020-02-15", "2020-04-15"),
                ("2022-01-01", "2022-12-31")]


# ---------------------------------------------------------------- datos ----
def cargar_diario(ticker: str) -> pd.DataFrame | None:
    p = Path(RAIZ_DATOS) / ticker / "daily.parquet"
    if not p.exists():
        return None
    d = pd.read_parquet(p)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    return d if len(d) >= 300 else None


def cargar_minutos(ticker: str, dia: pd.Timestamp) -> pd.DataFrame | None:
    p = Path(RAIZ_DATOS) / ticker / "intraday" / ("%s.parquet" % pd.Timestamp(dia).date())
    if not p.exists():
        return None
    try:
        return pd.read_parquet(p)
    except Exception:
        return None


# ----------------------------------------------------------- variables ----
def variables_baratas(d: pd.DataFrame, spy: pd.Series) -> pd.DataFrame:
    """20 variables causales de precio diario y contexto. Mismo juego para todas
    las hipótesis, para que la comparación sea justa."""
    c = d["Close"].astype(float)
    r = np.log(c).diff()
    hi, lo, vol = d["High"].astype(float), d["Low"].astype(float), d["Volume"].astype(float)
    tr = pd.concat([hi - lo, (hi - c.shift()).abs(), (lo - c.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(14).mean()
    rs = r.clip(lower=0).rolling(14).mean() / r.clip(upper=0).abs().rolling(14).mean()
    rspy = np.log(spy).diff().reindex(c.index)

    X = pd.DataFrame(index=c.index)
    X["vol_20d"] = r.rolling(20).std()
    X["vol_60d"] = r.rolling(60).std()
    X["vol_ratio"] = X.vol_20d / X.vol_60d
    for n in (1, 5, 20, 60, 120):
        X["ret_%dd" % n] = c / c.shift(n) - 1.0
    for n in (20, 50, 200):
        X["dist_ma%d" % n] = (c / c.rolling(n).mean() - 1.0) / (atr / c)
    for n in (20, 60):
        mn, mx = lo.rolling(n).min(), hi.rolling(n).max()
        X["pos_rango_%dd" % n] = (c - mn) / (mx - mn).replace(0, np.nan)
    X["rsi14"] = 100 - 100 / (1 + rs)
    X["vol_negociado"] = vol / vol.rolling(20).mean()
    X["liquidez"] = np.log((c * vol).rolling(20).median().clip(lower=1))
    X["spy_ret_5d"] = (spy / spy.shift(5) - 1.0).reindex(c.index)
    X["spy_ret_20d"] = (spy / spy.shift(20) - 1.0).reindex(c.index)
    X["beta_60d"] = r.rolling(60).cov(rspy) / rspy.rolling(60).var()
    X["rango_atr"] = (hi - lo) / atr
    # todo desplazado un día: solo información disponible ANTES de entrar
    return X.shift(1)


COLS_X = ["vol_20d", "vol_60d", "vol_ratio", "ret_1d", "ret_5d", "ret_20d", "ret_60d",
          "ret_120d", "dist_ma20", "dist_ma50", "dist_ma200", "pos_rango_20d",
          "pos_rango_60d", "rsi14", "vol_negociado", "liquidez", "spy_ret_5d",
          "spy_ret_20d", "beta_60d", "rango_atr"]


# --------------------------------------------------------- estadistica ----
def ols_agrupado(y: np.ndarray, X: np.ndarray, grupos: np.ndarray):
    """Coeficientes con errores agrupados por sesión. Sin agrupar, el `t` sale
    inflado 12-14 veces porque las señales se agolpan el mismo día."""
    n, k = X.shape
    inv = np.linalg.pinv(X.T @ X)
    b = inv @ (X.T @ y)
    e = y - X @ b
    o = np.argsort(grupos, kind="stable")
    g, Xo, eo = grupos[o], X[o], e[o]
    cortes = np.flatnonzero(np.diff(g)) + 1
    meat = np.zeros((k, k))
    for tr in np.split(np.arange(n), cortes):
        s = Xo[tr].T @ eo[tr]
        meat += np.outer(s, s)
    G = len(cortes) + 1
    if G <= 1 or n <= k:
        return b, np.full(k, np.nan)
    V = inv @ ((G / (G - 1.0)) * ((n - 1.0) / (n - k)) * meat) @ inv
    se = np.sqrt(np.clip(np.diag(V), 0, None))
    with np.errstate(divide="ignore", invalid="ignore"):
        return b, np.where(se > 0, b / se, np.nan)


def dentro_de_sesion(y: np.ndarray, d: np.ndarray, grupos: np.ndarray):
    """Compara evento contra control DENTRO de cada sesión, no mezclando fechas.

    Por qué hace falta
    ------------------
    Comparar la media de todos los eventos contra la media de todos los días sin
    evento parece justo, pero no lo es: los eventos se agolpan en ciertos días, y
    esos días el mercado entero hizo algo. El resultado se parte en dos sumandos:

        lo que aporta el evento  +  beta media x (lo que hizo el mercado los dias
                                     de evento - lo que hizo los demas dias)

    El segundo sumando no dice nada de la acción, solo de qué días dispara el
    filtro. Con una deriva de +0,067 sigmas a cinco dias comprando cualquier cosa,
    basta que los eventos caigan en fechas algo mejores o peores que la media para
    mover el resultado tanto como el efecto que buscamos.

    Restando a cada fila la media de su sesión, ese sumando desaparece: lo que
    queda es evento contra control el mismo dia, con el mercado ya descontado. Las
    sesiones que solo tienen eventos, o solo controles, dejan de aportar, y es
    correcto que lo hagan: no contienen ninguna comparación.

    Devuelve (efecto, t, n_sesiones_que_comparan).
    """
    o = np.argsort(grupos, kind="stable")
    g, yo, do = grupos[o], y[o].astype(float), d[o].astype(float)
    cortes = np.flatnonzero(np.diff(g)) + 1
    yc, dc = np.empty_like(yo), np.empty_like(do)
    utiles = 0
    for tr in np.split(np.arange(len(g)), cortes):
        dd = do[tr]
        yc[tr] = yo[tr] - yo[tr].mean()
        dc[tr] = dd - dd.mean()
        if dd.min() != dd.max():
            utiles += 1
    hay = np.abs(dc) > 1e-12
    if utiles < 2 or hay.sum() < 10:
        return np.nan, np.nan, utiles
    X = dc.reshape(-1, 1)
    b, t = ols_agrupado(yc, X, g)
    return float(b[0]), float(t[0]), utiles


def listón(n_pruebas: int) -> float:
    """|t| máximo esperado por azar con n pruebas. Barato no es gratis."""
    return float(np.sqrt(2 * np.log(max(2, n_pruebas))))


# -------------------------------------------------------------- recoger ----
def filas_de_ticker(ticker: str, instantes, spy: pd.Series, tp: float, sl: float,
                    desde: pd.Timestamp, hasta: pd.Timestamp,
                    horizonte: int = HORIZONTE, extra=None) -> pd.DataFrame:
    """Una fila por acción y sesión, con sus variables, lo que pasó después, y
    si la hipótesis marcó esa sesión como evento.

    `horizonte` son sesiones. Era una constante de 5, y eso no lo pidió nadie:
    cerraba por decreto cualquier cauce que pague en un día o en un mes. Ahora
    lo elige quien mide, y el informe puede traer varios plazos de la misma
    tabla de eventos.

    `extra` es una función opcional que la hipótesis define para añadir **sus
    propias variables** a las 20 de la casa. Las 20 se quedan, para que la
    comparación entre hipótesis siga siendo justa; lo que añada cada una es
    suyo. Se desplazan un día igual que las de la casa, así que no pueden mirar
    al futuro por descuido.
    """
    d = cargar_diario(ticker)
    if d is None:
        return pd.DataFrame()
    c = d["Close"].astype(float)
    hi, lo = d["High"].astype(float), d["Low"].astype(float)
    sig = np.log(c).diff().rolling(LOOKBACK).std().shift(1)
    X = variables_baratas(d, spy)

    if extra is not None:
        try:
            E = extra(ticker, d, cargar_minutos)
            if E is not None and len(E):
                E = pd.DataFrame(E).reindex(d.index).shift(1)
                E = E.loc[:, [k for k in E.columns if k not in X.columns]]
                X = pd.concat([X, E.astype(float)], axis=1)
        except Exception as exc:
            print("  %s: las variables de la hipotesis fallaron: %s" % (ticker, exc), flush=True)

    try:
        marcas = instantes(ticker, d, cargar_minutos)
    except Exception as exc:
        print("  %s: la hipotesis fallo: %s" % (ticker, exc), flush=True)
        return pd.DataFrame()
    marcas = {pd.Timestamp(x).normalize() for x in marcas}

    # las 20 de la casa, mas las que haya traido la hipotesis
    cols = list(COLS_X) + [k for k in X.columns if k not in COLS_X]

    idx = list(d.index)
    filas = []
    for i, dia in enumerate(idx):
        if dia < desde or dia > hasta or i + horizonte >= len(idx):
            continue
        s, px = float(sig.iloc[i]), float(c.iloc[i])
        if not (np.isfinite(s) and s > 0 and np.isfinite(px) and px > 0):
            continue
        esc = s * np.sqrt(horizonte)
        fh = hi.iloc[i + 1:i + 1 + horizonte].to_numpy()
        fl = lo.iloc[i + 1:i + 1 + horizonte].to_numpy()
        sube, baja = (fh.max() / px - 1) / esc, (fl.min() / px - 1) / esc
        rango = sube - baja
        if not np.isfinite(rango) or rango > 20:
            continue
        # etiqueta de triple barrera: cuál se toca primero. Empate el mismo día
        # cuenta como STOP, que es el supuesto conservador.
        arriba, abajo = px * (1 + tp * esc), px * (1 - sl * esc)
        lab = 0
        for k in range(horizonte):
            if fl[k] <= abajo:
                lab = -1
                break
            if fh[k] >= arriba:
                lab = 1
                break
        f = {"ticker": ticker, "sesion": dia, "evento": int(dia in marcas),
             "rango": rango, "sube": sube, "baja": baja, "etiqueta": lab,
             "ret": float(c.iloc[i + horizonte] / px - 1.0)}
        for col in cols:
            f[col] = float(X[col].iloc[i]) if col in X else np.nan
        filas.append(f)
    return pd.DataFrame(filas)


def cargar_hipotesis(ruta: str):
    spec = importlib.util.spec_from_file_location("hipotesis", ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "instantes"):
        raise ValueError("el fichero de muestreo debe definir instantes(ticker, diario, cargar_minutos)")
    return mod
