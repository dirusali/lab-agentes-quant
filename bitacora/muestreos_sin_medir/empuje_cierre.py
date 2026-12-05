"""HIPOTESIS 001: empuje vendedor propio en la ultima hora, con volumen.

Idea: bitacora/ideas/001_empuje_al_cierre.md

Marca la sesion D cuando, en la ventana [cierre-70 min, cierre-10 min], la
accion cae mucho MAS QUE LO QUE EXPLICA EL MERCADO (residuo frente a SPY) y con
mucho volumen en dolares para esa misma ventana. La lectura: alguien obligado a
operar al cierre (fondos indexados, salidas de fondos que liquidan a valor
liquidativo, programas referenciados al cierre) ha empujado el precio, y ese
empuje se devuelve en los dias siguientes.

Por que la ventana acaba 10 minutos antes del cierre: la orden al cierre se
tiene que mandar antes de las 15:50 (hora de Nueva York). Todo lo que se usa
para decidir esta disponible antes de entrar al precio de cierre de D.

Causalidad, punto por punto:
  - beta y sigmas diarias: con datos hasta D-1 (shift(1)).
  - la escala de la ventana: desviacion de los residuos de la MISMA ventana en
    las 60 sesiones anteriores, nunca la de hoy.
  - el volumen de referencia: mediana de las 20 ventanas anteriores.
Parametros fijados ANTES de medir. No se barren.

SIGNO = -1 -> empuje vendedor (la hipotesis). La copia espejo
(empuje_cierre_espejo.py) usa SIGNO = +1 y es su control: el empuje comprador
deberia salir con aporte <= 0.
"""
from __future__ import annotations

import os
from collections import deque
from pathlib import Path

import numpy as np
import pandas as pd

SIGNO = -1
Z_MIN = 2.0            # residuo de la ventana, en desviaciones de su propia historia
VOL_MIN = 1.5          # volumen en dolares de la ventana / mediana de las 20 anteriores
VENTANA_MIN = 60       # minutos que dura la ventana
MARGEN_MIN = 10        # minutos antes del cierre en que acaba (orden al cierre)
HIST_Z = 60            # ventanas pasadas para la escala
MIN_HIST_Z = 40
HIST_VOL = 20
PRECIO_MIN = 5.0
MIN_BARRAS_VENTANA = 30

_RAIZ = os.environ.get("LAB_DATOS", "/opt/lopez_prado/src/machine_learning/data/raw_stocks")
_SPY_DIARIO: pd.Series | None = None
_SPY_VENTANA: dict = {}


# ------------------------------------------------------------------ util ----
def _tiempos(m: pd.DataFrame) -> pd.DatetimeIndex | None:
    """Indice temporal en hora de Nueva York, solo sesion regular.

    SUPUESTO A VERIFICAR por el implementador: si las marcas no traen zona
    horaria, se toman como hora local de Nueva York."""
    if isinstance(m.index, pd.DatetimeIndex):
        t = m.index
    else:
        col = next((c for c in ("timestamp", "datetime", "Datetime", "date", "Date", "time")
                    if c in m.columns), None)
        if col is None:
            return None
        t = pd.DatetimeIndex(pd.to_datetime(m[col]))
    if t.tz is not None:
        t = t.tz_convert("America/New_York").tz_localize(None)
    return t


def _sesion_regular(m: pd.DataFrame) -> pd.DataFrame | None:
    t = _tiempos(m)
    if t is None:
        return None
    m = m.copy()
    m.index = t
    m = m.sort_index()
    hm = m.index.hour * 60 + m.index.minute
    r = m[(hm >= 9 * 60 + 30) & (hm < 16 * 60)]
    # si el filtro deja casi nada, las horas no son las que suponemos:
    # mejor no marcar nada que marcar con la ventana equivocada.
    return r if len(r) >= 200 else None


def _ventana(m: pd.DataFrame):
    """(retorno log de la ventana, dolares negociados en ella, fin de ventana).
    El cierre de la sesion se toma de la ultima vela regular (vale para medias
    sesiones)."""
    s = _sesion_regular(m)
    if s is None:
        return None
    fin_sesion = s.index[-1]
    fin = fin_sesion - pd.Timedelta(minutes=MARGEN_MIN)
    ini = fin - pd.Timedelta(minutes=VENTANA_MIN)
    antes = s[s.index <= ini]
    dentro = s[(s.index > ini) & (s.index <= fin)]
    if antes.empty or len(dentro) < MIN_BARRAS_VENTANA:
        return None
    p0, p1 = float(antes["Close"].iloc[-1]), float(dentro["Close"].iloc[-1])
    if not (p0 > 0 and p1 > 0):
        return None
    tp = (dentro["High"].astype(float) + dentro["Low"].astype(float)
          + dentro["Close"].astype(float)) / 3
    dv = float((tp * dentro["Volume"].astype(float)).sum())
    return float(np.log(p1 / p0)), dv, (ini.time(), fin.time())


def _spy_diario() -> pd.Series | None:
    global _SPY_DIARIO
    if _SPY_DIARIO is None:
        p = Path(_RAIZ) / "SPY" / "daily.parquet"
        if not p.exists():
            return None
        d = pd.read_parquet(p)
        d = d[~d.index.duplicated(keep="last")].sort_index()
        _SPY_DIARIO = d["Close"].astype(float)
    return _SPY_DIARIO


def _spy_ventana(dia, cargar_minutos, horas) -> float | None:
    """Retorno de SPY en la misma ventana horaria. Cacheado por proceso."""
    clave = (pd.Timestamp(dia).normalize(), horas)
    if clave in _SPY_VENTANA:
        return _SPY_VENTANA[clave]
    out = None
    m = cargar_minutos("SPY", dia)
    if m is not None and not m.empty:
        s = _sesion_regular(m)
        if s is not None:
            d0 = s.index[0].normalize()
            ini = d0 + pd.Timedelta(hours=horas[0].hour, minutes=horas[0].minute)
            fin = d0 + pd.Timedelta(hours=horas[1].hour, minutes=horas[1].minute)
            a, b = s[s.index <= ini], s[s.index <= fin]
            if not a.empty and not b.empty:
                p0, p1 = float(a["Close"].iloc[-1]), float(b["Close"].iloc[-1])
                if p0 > 0 and p1 > 0:
                    out = float(np.log(p1 / p0))
    _SPY_VENTANA[clave] = out
    return out


# ------------------------------------------------------------- hipotesis ----
def instantes(ticker: str, diario: pd.DataFrame, cargar_minutos) -> list:
    if ticker == "SPY":
        return []
    spy = _spy_diario()
    if spy is None:
        return []
    c = diario["Close"].astype(float)
    r = np.log(c).diff()
    rs = np.log(spy).diff().reindex(c.index)
    beta = (r.rolling(60).cov(rs) / rs.rolling(60).var()).clip(0.0, 3.0).shift(1)   # causal
    prev_close = c.shift(1)

    hist_res: deque = deque(maxlen=HIST_Z)     # residuos de ventanas ANTERIORES
    hist_dv: deque = deque(maxlen=HIST_VOL)
    salida = []
    for dia in diario.index:
        m = cargar_minutos(ticker, dia)
        if m is None or m.empty:
            continue
        v = _ventana(m)
        if v is None:
            continue
        rw, dv, horas = v
        rsw = _spy_ventana(dia, cargar_minutos, horas)
        b = float(beta.get(dia, np.nan))
        if rsw is None or not np.isfinite(b):
            continue
        res = rw - b * rsw

        # decidir SOLO con la historia anterior; despues se anade el dia de hoy
        pc = float(prev_close.get(dia, np.nan))
        if (len(hist_res) >= MIN_HIST_Z and len(hist_dv) >= HIST_VOL
                and np.isfinite(pc) and pc >= PRECIO_MIN):
            esc = float(np.std(np.array(hist_res), ddof=1))
            med = float(np.median(np.array(hist_dv)))
            if esc > 1e-9 and med > 0:
                z = res / esc
                if SIGNO * z >= Z_MIN and dv >= VOL_MIN * med:
                    salida.append(dia)
        hist_res.append(res)
        hist_dv.append(dv)
    return salida
