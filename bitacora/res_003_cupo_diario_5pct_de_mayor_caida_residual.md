# Cupo diario 5pct de mayor caida residual intradia sin hueco se devuelve

- muestreo: `criba/muestreos/reversion_cupo.py`
- periodo: 2016-06-01 a 2024-05-31 | 400 acciones | barreras tp 0.8 / sl 1.2

## Muestra

| | |
|---|---|
| parejas accion-sesion | 564,231 |
| eventos | 20,391 (3.61% de los dias) |
| sesiones distintas con evento | 1,901 |

## Puerta 1 — ¿encuentra movimiento?

Recorrido total (de maximo a minimo) en las 5 sesiones siguientes, en sigmas.
Lo que decide es la comparacion **dentro de cada sesion**: evento contra
control el mismo dia, con el mercado ya descontado. La fila mezclada esta
solo para ver cuanto del resultado venia de en que dias dispara el filtro.

| | |
|---|---|
| control (dias sin evento) | 1.6470 |
| **recorrido extra, dentro del dia** | **+0.0960** (+5.8%) |
| t agrupado por sesion | +12.02 |
| sesiones que comparan de verdad | 1901 |
| _mezclando fechas (no decide)_ | _+0.0917, t +10.72_ |

**PASA**

## Puerta 2 — ¿hay asimetria?

| | esperanza (sigmas) |
|---|---|
| comprando tras el evento | +0.0788 |
| comprando un dia cualquiera | +0.0869 |
| **aporte dentro del dia** | **-0.0129** (t -2.01, 1901 sesiones) |
| _aporte mezclando fechas (no decide)_ | _-0.0081_ |

Reparto de clases del evento: objetivo 42.9% · en medio 35.1% · stop 22.0%

**NO PASA: el aporte es NEGATIVO; comprar tras el evento sale peor que comprar un dia cualquiera. Solo valdria en corto, y los cortos estan descartados**

---

## Veredicto: FALLA EN LA PUERTA 2

Es la prueba numero **3** del registro. Con ese numero de pruebas, el |t| maximo esperado por azar es **1.48**: cualquier cosa por debajo no es un hallazgo.

_6.9 minutos_
## Lectura del implementador

**Qué ha pasado, en una frase.** La 004 (comprar cada día el 5% de acciones que más han caído frente al mercado sin hueco de apertura) detecta movimiento de sobra, pero comprar tras el evento rinde algo **menos** que comprar un día cualquiera: −0,0129σ frente a la misma sesión (t −2,01, 1.901 sesiones). Es la condición de muerte que la idea 006 escribió antes de medir (puerta 2 negativa con t < −1, sin rescate). Fallo en la puerta 2.

**Lo que he tenido que decidir yo.** Nada. Medí `reversion_cupo.py` tal como lo dejó el creativo, con su único añadido (un bloque de comentario al principio; comprobado con el `diff` de la 006 que el código es idéntico a `muestreos_sin_medir/reversion_cupo.py`). Antes de correr repasé otra vez los cálculos: beta, escalas de 60 sesiones y filtro de precio van con `.shift(1)`, el hueco usa el cierre de la víspera, y el corte del 5% compara acciones de la misma sesión a la misma hora. No encontré nada que mire al futuro. Tampoco estaba en `registro_pruebas.csv`: no había ninguna fila de la 004. Parámetros sin tocar, una sola corrida.

**Lo que no se puede concluir de esto.**
- Los números dicen que, con este cupo, esta hora (15:50) y estas barreras (0,8/1,2), no hay rebote que cobrar. No dicen que la reversión no exista en otras horas o con otro filtro, y la regla de la idea es no reintentar variantes.
- El t de −2,01 supera el listón de azar de 1,48 para 3 pruebas, pero apunta hacia el lado malo. Con tres pruebas hechas, no lo leería como una señal real de continuación; la lectura prudente es «cero o ligeramente negativo». Un solo signo negativo no autoriza ponerse en corto: los cortos están descartados.
- Salieron 20.391 eventos, no los ~30.000 que estimaba la 006, así que el error estándar real (~0,0064σ según el t) es algo mayor que el previsto. La predicción del creativo (+0,01 a +0,03σ) queda fuera por más de tres errores estándar.
- **No he hecho los cortes de la tabla de la 006**: reparto noche/día, β, tercios de liquidez, tasa de huecos en la barrera. El motor no los produce y el contraste `005_ret_dentro_de_sesion.py` pide adaptarlo. Como la condición de muerte principal ya se cumple, no cambian el veredicto, pero tampoco sé por qué falla: puede ser el efecto de las noticias de sesión (el caso de JPM) o simplemente que no hay nada. Si el crítico los quiere, son un análisis de la misma muestra, no una corrida nueva.
- No he mirado datos posteriores a junio de 2024 (la caché de la 004 acaba en 2024-06-30; el periodo medido acaba en 2024-05-31).

**Queja al crítico (no he tocado el motor).** `correr.py` emite un `Pandas4Warning` por `Timestamp.utcnow` en la línea 294; no afecta a los números.

**Coste**: 6,9 minutos de servidor (no los ~26 previstos).

## El muestreo que se midio

Pegado aqui al terminar la vuelta: el fichero se borra para no acumular,
y con esto el informe se basta solo para reproducir la prueba.

```python
# --- nota de la 006 (creativo, vuelta 2 del 5 de diciembre) ---
# Este fichero es el muestreo de la idea 004, SIN CAMBIOS DE CODIGO. Lo unico
# añadido es este bloque de comentario, para que su huella no coincida con la
# b58351a98384 de huellas.txt, que se apunto en una vuelta en la que no se pudo
# medir nada (el registro no tiene ninguna fila de la 004). Explicacion completa
# en bitacora/ideas/006_medir_la_004_ya.md, seccion 6. El resto del fichero es
# byte a byte bitacora/muestreos_sin_medir/reversion_cupo.py.
# --- fin de la nota de la 006 ---
"""HIPOTESIS 004: cupo diario de reversion del empuje intradia propio.

Idea: bitacora/ideas/004_cupo_diario_de_reversion.md

Cada sesion D, a 10 minutos del cierre, se ordenan las acciones del universo por
lo que han caido DESDE LA APERTURA y POR ENCIMA DE LO QUE EXPLICA EL SPY (residuo
intradia), medido en desviaciones de su propia historia. Se marca el 5% de abajo.
No hay umbral: hay CUPO. Cada sesion entra el mismo porcentaje del universo, asi
que los eventos quedan repartidos por igual entre fechas y el control agrupado
del motor se comporta como un control de la misma sesion (el mercado del dia se
cancela entre evento y control).

Se excluyen las acciones con un hueco de apertura propio grande hoy (noticia de
la noche): el cauce es flujo negociado durante la sesion, no informacion nueva.

Causalidad, punto por punto:
  - apertura y precio de decision (ultima vela regular - 10 min) de D: se
    conocen antes de mandar la orden al cierre.
  - cierre de D-1 (para el hueco): de los minutos de D-1, via shift(1).
  - beta: retornos diarios hasta D-1 (shift(1)).
  - escalas del residuo y del hueco: 60 sesiones ANTERIORES (shift(1)).
  - filtro de precio: cierre de D-1.
  - el corte del 5% usa las mismas magnitudes de las demas acciones en D a la
    misma hora: simultaneo, no futuro.
Todo lo intradia sale de los MINUTOS (apertura, decision y cierre), para no
mezclar precios diarios ajustados con minutos sin ajustar.

La cache de minutos solo cubre hasta mediados de 2024: este muestreo no puede
ver el tramo reservado aunque se le pida.

Parametros fijados ANTES de medir. No se barren.
MODO: "fondo" = la hipotesis; "techo" = espejo; "azar" = placebo con cupo.
"""
from __future__ import annotations

import os
import time
import zlib
from pathlib import Path

import numpy as np
import pandas as pd

MODO = "fondo"
CUPO = 0.05            # fraccion de acciones elegibles que se marca cada sesion
MARGEN_MIN = 10        # la decision se toma 10 min antes de la ultima vela regular
HIST = 60              # sesiones para las escalas
MIN_HIST = 40
Z_HUECO_MAX = 2.0      # |hueco residual| por encima de esto = noticia, fuera
PRECIO_MIN = 5.0
MIN_ELEGIBLES = 100    # sesiones con menos acciones elegibles no marcan nada
N_UNIVERSO = 400       # el mismo universo que correr.py por defecto
SEMILLA = 20261205     # solo para MODO="azar"
DESDE_CACHE = pd.Timestamp("2015-10-01")
HASTA_CACHE = pd.Timestamp("2024-06-30")
VERSION = "v1"

_RAIZ = os.environ.get("LAB_DATOS", "/opt/lopez_prado/src/machine_learning/data/raw_stocks")
_CACHE = Path(os.environ.get("LAB_CACHE_004", "/tmp/lab_cache_004_" + VERSION))
_EST: dict = {}


# ------------------------------------------------------------ minutos ----
def _tiempos(m: pd.DataFrame):
    """Indice en hora de Nueva York. SUPUESTO (igual que la 001): marcas sin zona
    = hora de Nueva York. Si no lo fueran, el filtro de abajo deja < 200 velas y
    el dia se salta: el fallo sale como 'pocos eventos', no como eventos falsos."""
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


def _tres_precios(m: pd.DataFrame):
    """(apertura, precio de decision, cierre) de la sesion regular."""
    t = _tiempos(m)
    if t is None:
        return None
    m = m.copy()
    m.index = t
    m = m.sort_index()
    hm = m.index.hour * 60 + m.index.minute
    s = m[(hm >= 9 * 60 + 30) & (hm < 16 * 60)]
    if len(s) < 200:
        return None
    fin = s.index[-1] - pd.Timedelta(minutes=MARGEN_MIN)
    antes = s[s.index <= fin]
    if len(antes) < 100:
        return None
    ab, de, ci = float(s["Open"].iloc[0]), float(antes["Close"].iloc[-1]), float(s["Close"].iloc[-1])
    if not (ab > 0 and de > 0 and ci > 0):
        return None
    return ab, de, ci


def _diario(tk: str):
    p = Path(_RAIZ) / tk / "daily.parquet"
    if not p.exists():
        return None
    d = pd.read_parquet(p)
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    d.index = idx.normalize()
    d = d[~d.index.duplicated(keep="last")]
    return d if len(d) >= 300 else None


def _calcular_serie(tk: str, cargar_minutos) -> pd.DataFrame:
    d = _diario(tk)
    if d is None:
        return pd.DataFrame(columns=["ab", "de", "ci"])
    dias = d.index[(d.index >= DESDE_CACHE) & (d.index <= HASTA_CACHE)]
    filas, fechas = [], []
    for dia in dias:
        try:
            m = cargar_minutos(tk, dia)
        except Exception:
            m = None
        if m is None or len(m) == 0:
            continue
        v = _tres_precios(m)
        if v is None:
            continue
        filas.append(v)
        fechas.append(dia)
    return pd.DataFrame(filas, index=pd.DatetimeIndex(fechas), columns=["ab", "de", "ci"])


def _asegurar(tickers, cargar_minutos) -> dict:
    """Cache en disco compartida por los procesos del motor. Cada proceso
    reclama con un fichero .lock las acciones que nadie esta calculando, y
    espera a las demas. Asi la pasada por los minutos se hace UNA vez entre
    todos, no una vez por proceso."""
    _CACHE.mkdir(parents=True, exist_ok=True)
    pend = list(tickers)
    if pend:
        rot = os.getpid() % len(pend)
        pend = pend[rot:] + pend[:rot]
    out: dict = {}
    while pend:
        resto = []
        for tk in pend:
            fin = _CACHE / ("%s.pkl" % tk)
            if fin.exists():
                try:
                    out[tk] = pd.read_pickle(fin)
                    continue
                except Exception:
                    pass
            lock = _CACHE / ("%s.lock" % tk)
            try:
                fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.close(fd)
            except FileExistsError:
                try:
                    if time.time() - lock.stat().st_mtime > 600:   # cerrojo huerfano
                        lock.unlink()
                except FileNotFoundError:
                    pass
                resto.append(tk)
                continue
            try:
                s = _calcular_serie(tk, cargar_minutos)
                tmp = _CACHE / ("%s.%d.tmp" % (tk, os.getpid()))
                s.to_pickle(tmp)
                os.replace(tmp, fin)
                out[tk] = s
            finally:
                try:
                    lock.unlink()
                except FileNotFoundError:
                    pass
        if resto:
            time.sleep(2.0)
        pend = resto
    return out


# ------------------------------------------------------------ rasgos ----
def _mad(x: np.ndarray) -> float:
    x = x[np.isfinite(x)]
    if len(x) < MIN_HIST:
        return np.nan
    return float(1.4826 * np.median(np.abs(x - np.median(x))))


def _rasgos_spy(cargar_minutos):
    if "spy" not in _EST:
        d = _diario("SPY")
        s = _asegurar(["SPY"], cargar_minutos)["SPY"]
        if d is None or s.empty:
            _EST["spy"] = None
        else:
            s = s.reindex(d.index)
            _EST["spy"] = pd.DataFrame({
                "r": np.log(d["Close"].astype(float)).diff(),
                "intr": np.log(s["de"] / s["ab"]),
                "hueco": np.log(s["ab"] / s["ci"].shift(1)),
            })
    return _EST["spy"]


def _rasgos(tk: str, serie: pd.DataFrame, spy: pd.DataFrame):
    """Serie diaria con z (residuo intradia escalado) y si la accion es elegible."""
    d = _diario(tk)
    if d is None or serie is None or serie.empty or spy is None:
        return None
    idx = d.index
    s = serie.reindex(idx)
    intr = np.log(s["de"] / s["ab"])
    hueco = np.log(s["ab"] / s["ci"].shift(1))       # cierre de la sesion ANTERIOR
    r = np.log(d["Close"].astype(float)).diff()
    rs = spy["r"].reindex(idx)
    beta = (r.rolling(60).cov(rs) / rs.rolling(60).var()).clip(0.0, 3.0).shift(1)
    e = intr - beta * spy["intr"].reindex(idx)
    g = hueco - beta * spy["hueco"].reindex(idx)
    se = e.rolling(HIST, min_periods=MIN_HIST).std().shift(1)
    sg = g.rolling(HIST, min_periods=MIN_HIST).apply(_mad, raw=True).shift(1)
    z = e / se
    ok = ((s["ci"].shift(1) >= PRECIO_MIN) & (se > 0) & (sg > 0)
          & (g.abs() <= Z_HUECO_MAX * sg) & np.isfinite(z)
          & (idx >= DESDE_CACHE) & (idx <= HASTA_CACHE))
    return pd.DataFrame({"z": z.where(ok), "ok": ok.fillna(False)})


def _universo():
    tk = sorted(x for x in os.listdir(_RAIZ) if (Path(_RAIZ) / x).is_dir())
    tk = tk[:: max(1, len(tk) // N_UNIVERSO)][:N_UNIVERSO]
    return [t for t in tk if t != "SPY"]


def _cortes(cargar_minutos):
    """Por sesion: el z del k-esimo por abajo (fondo) o por arriba (techo)."""
    clave = ("cortes", MODO)
    if clave in _EST:
        return _EST[clave]
    spy = _rasgos_spy(cargar_minutos)
    uni = _universo()
    series = _asegurar(uni, cargar_minutos)
    cols = {}
    for tk in uni:
        f = _rasgos(tk, series.get(tk), spy)
        if f is not None:
            cols[tk] = f["z"]
    Z = pd.DataFrame(cols)
    n = Z.notna().sum(axis=1)
    k = (CUPO * n).round().clip(lower=1).astype(int)
    cortes = {}
    for dia, fila in Z.iterrows():
        if n[dia] < MIN_ELEGIBLES:
            continue
        v = np.sort(fila.dropna().to_numpy())
        cortes[dia] = v[k[dia] - 1] if MODO == "fondo" else v[-k[dia]]
    _EST[clave] = pd.Series(cortes, dtype=float)
    return _EST[clave]


# --------------------------------------------------------- hipotesis ----
def instantes(ticker: str, diario: pd.DataFrame, cargar_minutos) -> list:
    if ticker == "SPY":
        return []
    spy = _rasgos_spy(cargar_minutos)
    serie = _asegurar([ticker], cargar_minutos).get(ticker)
    f = _rasgos(ticker, serie, spy)
    if f is None:
        return []
    if MODO == "azar":
        # placebo: mismo cupo en promedio, elegido por sorteo con semilla fija
        out = []
        for dia in f.index[f["ok"].to_numpy(bool)]:
            h = zlib.crc32(("%d|%s|%s" % (SEMILLA, ticker, dia.date())).encode())
            if h / 2**32 < CUPO:
                out.append(dia)
        return out
    cortes = _cortes(cargar_minutos)
    z = f["z"].reindex(cortes.index)
    marca = (z <= cortes) if MODO == "fondo" else (z >= cortes)
    return list(z.index[marca.fillna(False).to_numpy(bool)])
```
