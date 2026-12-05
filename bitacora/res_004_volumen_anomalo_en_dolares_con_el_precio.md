# Volumen anomalo en dolares con el precio quieto, cupo diario 5pct

- muestreo: `criba/muestreos/volumen_quieto.py`
- periodo: 2016-06-01 a 2024-05-31 | 400 acciones | barreras tp 0.8 / sl 1.2

## Muestra

| | |
|---|---|
| parejas accion-sesion | 564,231 |
| eventos | 14,716 (2.61% de los dias) |
| sesiones distintas con evento | 1,857 |

## Puerta 1 — ¿encuentra movimiento?

Recorrido total (de maximo a minimo) en las 5 sesiones siguientes, en sigmas.
Lo que decide es la comparacion **dentro de cada sesion**: evento contra
control el mismo dia, con el mercado ya descontado. La fila mezclada esta
solo para ver cuanto del resultado venia de en que dias dispara el filtro.

| | |
|---|---|
| control (dias sin evento) | 1.6481 |
| **recorrido extra, dentro del dia** | **+0.1014** (+6.2%) |
| t agrupado por sesion | +11.59 |
| sesiones que comparan de verdad | 1857 |
| _mezclando fechas (no decide)_ | _+0.0834, t +8.77_ |

**PASA**

## Puerta 2 — ¿hay asimetria?

| | esperanza (sigmas) |
|---|---|
| comprando tras el evento | +0.0782 |
| comprando un dia cualquiera | +0.0868 |
| **aporte dentro del dia** | **-0.0119** (t -1.96, 1857 sesiones) |
| _aporte mezclando fechas (no decide)_ | _-0.0086_ |

Reparto de clases del evento: objetivo 42.0% · en medio 36.4% · stop 21.5%

**NO PASA: el aporte es NEGATIVO; comprar tras el evento sale peor que comprar un dia cualquiera. Solo valdria en corto, y los cortos estan descartados**

---

## Veredicto: FALLA EN LA PUERTA 2

Es la prueba numero **4** del registro. Con ese numero de pruebas, el |t| maximo esperado por azar es **1.67**: cualquier cosa por debajo no es un hallazgo.

_6.6 minutos_
---

## Lectura del implementador

**Qué ha pasado, en una frase.** Las acciones que negocian mucho más volumen del normal con el
precio quieto se mueven más en los cinco días siguientes (un 6,2% más de recorrido que el resto
del mismo día, t 11,6), pero no suben más que las igual de quietas con volumen normal:
**+0,0099σ, con t +0,89**. La idea predijo +0,03σ y fijó que moría con ≤ +0,01σ o con t < 1,67.
**Muere por los dos lados.**

La medida que decide no es la puerta 2 de arriba, sino el contraste de la ficha (§4). Lo he sacado
con `bitacora/contrastes/009_cortes_de_la_007.py` (salida completa en `009_cortes_de_la_007.salida.md`).
Ahí está el rendimiento a 5 días en sigmas propias (σ = desviación típica de los últimos 20 días
× √5, ≈ 3,4% en la acción típica), comparado con las elegibles sin evento de la misma sesión:

| lo que la idea predijo | predicción | resultado | ¿cumple? |
|---|---|---|---|
| contraste de `ret`, todo | +0,03σ, t ≥ 1,67 | **+0,0099σ, t +0,89** | no |
| tercio más líquido | ≥ +0,02σ | +0,0255σ, t +1,13 (3.347 eventos) | el punto sí, pero no se distingue de cero |
| tramos malos | ≥ 0 | −0,023σ, t −0,97 | no; no llega al «t < −1» que la mataba por sí solo |
| más de la mitad en la noche | noche > día | noche +0,0047σ (t 0,70), día −0,0040σ (t −0,45) | los dos son cero |
| curva por veintiles de volumen | creciente en la mitad de arriba | plana: pendiente +0,003σ, t +0,40; los veintiles 14 a 20 saltan entre −0,018 y +0,016 sin orden | no |
| puerta 1 | +3% a +10% | +6,2% | sí, aunque no decide nada |
| pago de barrera de la puerta 2 | no decide | −0,0125σ, t −2,04 | no decide |

Esta prueba no ha medido nada que no estuviera ya: la fila nº 4 del registro es nueva (las
filas 1 a 3 disparaban todas con el precio propio), y no había nada que pudiera mirar el futuro
(abajo).

**Comprobación de mirar al futuro (antes de correr).** He revisado `instantes()` y `_rasgos()`
línea por línea. Beta, escala del residuo, base de volumen y guarda de splits llevan `.shift(1)`:
usan solo datos hasta D-1. El precio y el volumen de D llegan hasta la vela de decisión. El corte
del 5% compara acciones a la misma hora del mismo día. **No he arreglado nada.** Hay una cosa
que dejo apuntada pero no he tocado, porque es igual que en la 004 (`res_003`): la hora de
decisión no es «las 15:50» fijas, sino 10 minutos antes de la **última vela que tuvo la acción ese
día**, y un día sólo cuenta si tuvo al menos 200 velas en total. Las dos cosas se saben del todo
solo al cierre. En una acción líquida da 15:50 casi siempre, y los medios días se saben de
antemano por calendario, así que su efecto es marginal y no va a favor de la idea.

**Lo que he tenido que decidir yo.**
- El muestreo lo dejó escrito el creativo y no lo he cambiado. Los parámetros (cupo 5%,
  ventana de volumen de 20 sesiones, quieto = ±1σ, mínimo de 100 elegibles) son los suyos.
- El nombre del registro: «Volumen anomalo en dolares con el precio quieto, cupo diario 5pct».
- He copiado el contraste de la 004 a `009_cortes_de_la_007.py`. Solo cambian `MUESTREO`,
  `TABLA` (`/tmp/cortes_007.parquet`) y el rótulo de la curva: aquí el evento es el veintil
  **20** (volumen alto), no el 1.
- Una sola corrida. Nada repetido.

**Lo que no se puede concluir de esto.**
- **Hay menos eventos de los previstos**: 14.716 en lugar de unos 22.000, y 1.857 sesiones de
  unas 2.000. Las elegibles son el 53% de las parejas acción-sesión, no el 57%. Además, ~140
  sesiones no comparan nada (probablemente por tener menos de 100 elegibles o por días sin
  minutos; no lo he desglosado). El error estándar sale ±0,011σ, como esperaba la ficha. La
  muestra es suficiente para descartar el +0,03σ (está a casi dos errores estándar), pero **no**
  para distinguir +0,01σ de cero.
- **El total se apoya en un año.** 2019 da +0,075σ (t 2,89). Los demás años están entre −0,054σ
  y +0,029σ, y desde 2022 todos son negativos. Quitando 2019 (media ponderada por eventos de
  los demás años), el total pasa de +0,0099σ a ≈ −0,001σ. No es una prima estable que se haya ido diluyendo; es ruido con un año bueno.
- **El tercio más líquido (+0,0255σ) no es un hallazgo.** t 1,13, sobre 3.347 eventos, y es uno de
  los tres cortes que se miraron. Sería quedarse con el mejor trozo de una prueba muerta.
- **Algo no cuadra entre `ret` y su reparto.** `ret` sale +0,0099σ, pero noche + día (dos
  sumas de log-retornos desde el cierre de D) dan solo +0,0007σ. Parte de la diferencia es que
  `ret` es un rendimiento simple y noche/día son logaritmos. Como los eventos se mueven más, el
  simple los favorece algo (convexidad), aunque calculo que eso explica menos de la cuarta parte.
  No lo he resuelto: queda como pregunta para el crítico sobre la propia medida. Sea cual sea la
  causa, empuja el número **a favor** de la idea, así que no cambia el veredicto.
- **La puerta 2 del motor da negativo con t −1,96** (−2,04 contra las elegibles). No lo leo como
  «sirve en corto». La crítica 004 ya dejó dicho que el pago de barrera no decide. Los eventos
  saltan la primera barrera por hueco más a menudo (10,7% frente a 8,1%), y con un stop de 1,2 y
  un objetivo de 0,8, eso basta para castigar a lo que se mueve más sin moverlo de signo.
- **Esto no dice que el volumen no sirva para nada.** Anuncia movimiento (puerta 1, t 11,6), igual
  que en la autopsia A.4 de la idea. Lo que dice es que, con el precio quieto, en este universo y
  a 5 días, el volumen no trae dirección. Según el §5 de la propia ficha, lo que toca ahora es no
  gastar la segunda prueba de signo en el grupo y pasar a la propuesta 008. Esa decisión es del
  creativo y del crítico, no mía.

**Coste**: 6,6 minutos de servidor la criba (incluida la construcción de la caché de minutos,
que se esperaba en ~26) + 2 minutos el contraste = **≈ 9 minutos**.

## El muestreo que se midio

Pegado aqui al terminar la vuelta: el fichero se borra para no acumular,
y con esto el informe se basta solo para reproducir la prueba.

```python
"""HIPOTESIS 007: volumen anomalo con el precio quieto (prima de visibilidad).

Idea: bitacora/ideas/007_volumen_con_precio_quieto.md

Cada sesion D, a 10 minutos del cierre, se toman las acciones cuyo precio se ha
movido POCO frente al mercado desde el cierre de D-1 (|residuo| <= 1 sigma propia):
el precio no ha dicho nada. Entre ellas se ordena el VOLUMEN EN DOLARES negociado
hasta ese minuto frente a su mediana de las 20 sesiones anteriores en la misma
franja, y se marca el 5% de arriba. No hay umbral: hay CUPO, como en la 004, para
que evento y control salgan de la misma sesion y el mercado del dia se cancele.

Es la primera prueba del laboratorio cuyo disparador NO es un desplazamiento del
precio de la accion (cusum_15, resultados_calendario y reversion_cupo lo eran).

El control que decide es el de las ELEGIBLES sin evento de la misma sesion (precio
igual de quieto, volumen normal): bandera `ok` de `_rasgos`, con la misma interfaz
que reversion_cupo.py para que `bitacora/contrastes/007_cortes_de_la_004.py` sirva
cambiando solo la ruta del muestreo. La columna `z` es aqui el log del cociente de
volumen, asi que la curva por veintiles de ese script es la curva del volumen.

Causalidad, punto por punto:
  - precio de decision y volumen acumulado de D: minutos hasta 15:50, antes de la orden.
  - cierre de D-1: ultima vela regular de D-1 (shift(1) sobre el indice diario).
  - beta: retornos de cierre a cierre de los MINUTOS hasta D-1 (shift(1)).
  - escala del residuo: MAD de 60 sesiones ANTERIORES (shift(1)).
  - base de volumen: mediana de 20 sesiones ANTERIORES, misma franja (shift(1)).
  - filtro de precio: cierre de D-1. Guarda de splits: saltos de D-60..D-1.
  - el corte del 5% usa las mismas magnitudes de las demas acciones en D a la
    misma hora: simultaneo, no futuro.
Volumen en DOLARES (acciones x precio) para que un split no fabrique un volumen x4
durante 20 sesiones: los diarios y los minutos estan SIN ajustar (crit. 003).
Todo sale de los minutos; no se mezcla con el diario.

Cambio de proveedor de minutos (Alpha Vantage hasta 2021, Polygon despues): el
nivel de volumen puede cambiar de golpe, pero cambia para todas las acciones el
mismo dia, y el corte es transversal dentro de la sesion. No se corrige nada.

La cache de minutos solo cubre hasta mediados de 2024: este muestreo no puede
ver el tramo reservado aunque se le pida.

Parametros fijados ANTES de medir. No se barren. Un solo modo.
"""
from __future__ import annotations

import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

CUPO = 0.05            # fraccion de elegibles que se marca cada sesion
MARGEN_MIN = 10        # decision 10 min antes de la ultima vela regular
HIST = 60              # sesiones para beta y escala del residuo
MIN_HIST = 40
VENT_VOL = 20          # sesiones para la base de volumen
MIN_VOL = 15
Z_QUIETO = 1.0         # |residuo cierre D-1 -> decision| <= esto, en sigmas propias
SALTO_SPLIT = 0.4      # |ln| cierre a cierre por encima = split o dato roto
PRECIO_MIN = 5.0
MIN_ELEGIBLES = 100
N_UNIVERSO = 400       # el mismo universo que correr.py por defecto
DESDE_CACHE = pd.Timestamp("2015-10-01")
HASTA_CACHE = pd.Timestamp("2024-06-30")
VERSION = "v1"

_RAIZ = os.environ.get("LAB_DATOS", "/opt/lopez_prado/src/machine_learning/data/raw_stocks")
_CACHE = Path(os.environ.get("LAB_CACHE_007", "/tmp/lab_cache_007_" + VERSION))
_EST: dict = {}


# ------------------------------------------------------------ minutos ----
def _tiempos(m: pd.DataFrame):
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


def _cuatro(m: pd.DataFrame):
    """(precio de decision, cierre, acciones negociadas hasta la decision)."""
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
    de, ci = float(antes["Close"].iloc[-1]), float(s["Close"].iloc[-1])
    vh = float(np.nansum(antes["Volume"].to_numpy(dtype=float)))
    if not (de > 0 and ci > 0 and vh > 0):
        return None
    return de, ci, vh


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
        return pd.DataFrame(columns=["de", "ci", "vh"])
    dias = d.index[(d.index >= DESDE_CACHE) & (d.index <= HASTA_CACHE)]
    filas, fechas = [], []
    for dia in dias:
        try:
            m = cargar_minutos(tk, dia)
        except Exception:
            m = None
        if m is None or len(m) == 0:
            continue
        v = _cuatro(m)
        if v is None:
            continue
        filas.append(v)
        fechas.append(dia)
    return pd.DataFrame(filas, index=pd.DatetimeIndex(fechas), columns=["de", "ci", "vh"])


def _asegurar(tickers, cargar_minutos) -> dict:
    """Cache en disco compartida por los procesos del motor (igual que la 004)."""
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
                    if time.time() - lock.stat().st_mtime > 600:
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
                "rc": np.log(s["ci"] / s["ci"].shift(1)),     # cierre a cierre
                "rd": np.log(s["de"] / s["ci"].shift(1)),     # cierre D-1 a decision D
            })
    return _EST["spy"]


def _rasgos(tk: str, serie: pd.DataFrame, spy: pd.DataFrame):
    """Serie diaria: z = log(volumen en dolares / su base) y si la accion es elegible."""
    d = _diario(tk)
    if d is None or serie is None or serie.empty or spy is None:
        return None
    idx = d.index
    s = serie.reindex(idx)
    ci_prev = s["ci"].shift(1)
    rc = np.log(s["ci"] / ci_prev)
    rd = np.log(s["de"] / ci_prev)
    src, srd = spy["rc"].reindex(idx), spy["rd"].reindex(idx)
    beta = (rc.rolling(HIST, min_periods=MIN_HIST).cov(src)
            / src.rolling(HIST, min_periods=MIN_HIST).var()).clip(0.0, 3.0).shift(1)
    ec = rc - beta * src
    esc = ec.rolling(HIST, min_periods=MIN_HIST).apply(_mad, raw=True).shift(1)
    zq = (rd - beta * srd) / esc
    dv = s["vh"] * s["de"]
    base = dv.rolling(VENT_VOL, min_periods=MIN_VOL).median().shift(1)
    lv = np.log(dv / base)
    salto = (rc.abs() > SALTO_SPLIT).astype(float).rolling(HIST, min_periods=1).max().shift(1)
    ok = ((ci_prev >= PRECIO_MIN) & (esc > 0) & (base > 0) & np.isfinite(lv)
          & (zq.abs() <= Z_QUIETO) & (salto.fillna(1.0) == 0.0)
          & (idx >= DESDE_CACHE) & (idx <= HASTA_CACHE))
    ok = ok.fillna(False)
    return pd.DataFrame({"z": lv.where(ok), "ok": ok})


def _universo():
    tk = sorted(x for x in os.listdir(_RAIZ) if (Path(_RAIZ) / x).is_dir())
    tk = tk[:: max(1, len(tk) // N_UNIVERSO)][:N_UNIVERSO]
    return [t for t in tk if t != "SPY"]


def _cortes(cargar_minutos):
    """Por sesion: el cociente de volumen del k-esimo por arriba entre elegibles."""
    if "cortes" in _EST:
        return _EST["cortes"]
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
        cortes[dia] = v[-k[dia]]
    _EST["cortes"] = pd.Series(cortes, dtype=float)
    return _EST["cortes"]


# --------------------------------------------------------- hipotesis ----
def instantes(ticker: str, diario: pd.DataFrame, cargar_minutos) -> list:
    if ticker == "SPY":
        return []
    spy = _rasgos_spy(cargar_minutos)
    serie = _asegurar([ticker], cargar_minutos).get(ticker)
    f = _rasgos(ticker, serie, spy)
    if f is None:
        return []
    cortes = _cortes(cargar_minutos)
    z = f["z"].reindex(cortes.index)
    marca = z >= cortes
    return list(z.index[marca.fillna(False).to_numpy(bool)])
```
