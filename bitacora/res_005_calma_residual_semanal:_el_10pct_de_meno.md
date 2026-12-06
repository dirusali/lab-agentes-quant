# Calma residual semanal: el 10pct de menor volatilidad propia frente a SPY, cada lunes

- muestreo: `criba/muestreos/calma_residual.py`
- periodo: 2016-06-01 a 2024-05-31 | 400 acciones | barreras tp 0.8 / sl 1.2

## Muestra

| | |
|---|---|
| parejas accion-sesion | 564,231 |
| eventos | 11,239 (1.99% de los dias) |
| sesiones distintas con evento | 406 |

## Puerta 1 — ¿encuentra movimiento?

Recorrido total (de maximo a minimo) en las 5 sesiones siguientes, en sigmas.
Lo que decide es la comparacion **dentro de cada sesion**: evento contra
control el mismo dia, con el mercado ya descontado. La fila mezclada esta
solo para ver cuanto del resultado venia de en que dias dispara el filtro.

| | |
|---|---|
| control (dias sin evento) | 1.6461 |
| **recorrido extra, dentro del dia** | **+0.2108** (+12.8%) |
| t agrupado por sesion | +13.60 |
| sesiones que comparan de verdad | 406 |
| _mezclando fechas (no decide)_ | _+0.2097, t +7.40_ |

**PASA**

## Puerta 2 — ¿hay asimetria?

| | esperanza (sigmas) |
|---|---|
| comprando tras el evento | +0.0846 |
| comprando un dia cualquiera | +0.0866 |
| **aporte dentro del dia** | **-0.0018** (t -0.16, 406 sesiones) |
| _aporte mezclando fechas (no decide)_ | _-0.0020_ |

Reparto de clases del evento: objetivo 46.0% · en medio 30.3% · stop 23.6%

**NO PASA: el aporte es NEGATIVO; comprar tras el evento sale peor que comprar un dia cualquiera. Solo valdria en corto, y los cortos estan descartados**

---

## Veredicto: FALLA EN LA PUERTA 2

Es la prueba numero **5** del registro. Con ese numero de pruebas, el |t| maximo esperado por azar es **1.79**: cualquier cosa por debajo no es un hallazgo.

_1.2 minutos_
## Lectura del implementador

**Qué ha pasado, en una frase.** Las acciones más tranquilas del lunes no rinden más que las demás
de ese mismo lunes, por unidad de su propio riesgo: **+0,0069σ con t +0,35**, cuando la idea
predijo +0,03σ y fijó que moría con ≤ +0,010σ o con t < 1,79. **Muere por los dos lados.**

La medida que decide no es la puerta 2 de arriba (pago de barreras), sino la de la idea (§4):
rendimiento a 5 sesiones dividido por la σ propia (desviación típica diaria de los 20 días
anteriores × √5), marcadas frente a las **demás elegibles del mismo lunes**. La saco con
`bitacora/contrastes/014_medida_de_la_009.py` (salida completa en `014_medida_de_la_009.salida.md`),
que reconstruye exactamente las mismas filas que vio el motor (564.231 parejas, 11.239 eventos, 406
sesiones: los mismos tres números de arriba).

| lo que la idea predijo / fijó | predicción | resultado | ¿cumple? |
|---|---|---|---|
| contraste de `ret/(σ·√5)`, todo | +0,03σ, t ≥ 1,79 | **+0,0069σ, t +0,35** | no (muere: ≤ +0,010 y t < 1,79) |
| tramos malos (2018 T4, covid, 2022) | ≥ 0, y ≥ que los buenos | −0,026σ, t −0,59 (buenos: +0,015σ, t +0,68) | no; va al revés, aunque sin llegar al «t < −1» que la mataba por sí solo |
| con β controlada (β de 60 días como covariable en la sesión) | — | +0,0055σ, t +0,29 | la β no esconde nada: con o sin ella, cero |
| quitando β × SPY del rendimiento (`y_res`) | — | −0,011σ, t −0,61 | cero |
| más de la mitad en un año | no | 2018 pone −118% y 2019 +102% del total | el total es tan cercano a cero que el reparto por años no significa nada: los años se cancelan entre sí |
| error estándar declarado | ±0,016σ | ±0,020σ | la prueba era algo más floja de lo que se dijo: +0,03σ habría quedado a 1,5 errores |
| curva entera por deciles de ruido propio (diagnóstico, no prueba) | — | plana: pendiente −0,003σ, t −0,11; deciles entre −0,015 y +0,011 sin orden | no hay gradiente que el cupo del 10% se haya perdido |
| puerta 1 (recorrido) | — | +12,8%, t +13,6 | pasa, pero no decide nada (abajo) |

Por qué pasa la puerta 1 sin ser un suceso: el recorrido se mide en σ propias de los últimos 20
días, y una acción que ha estado excepcionalmente tranquila tiene esa σ baja; en las 5 sesiones
siguientes vuelve a moverse algo más de lo que su σ reciente decía. Es la vuelta a la media de la
volatilidad, no información sobre hacia dónde.

Lo que sí cambia es el perfil, no la media: las marcadas tocan el objetivo un 46,0% de las veces
frente a 40,7% y el stop 23,6% frente a 19,9%; es la misma vuelta a la media del recorrido. El
rendimiento bruto medio a 5 días es +0,20% frente a +0,28% (las marcadas tienen β 0,79 frente a
1,00, y el periodo fue alcista).

Según la regla de parada que la propia idea dejó escrita (§4): **son seis de seis pruebas de signo
en OHLCV a 5 sesiones** (cinco filas del registro más la 008, que no tiene fila). La idea dice que
no se escribe un séptimo muestreo transversal y que lo que queda son preguntas para el humano
(propuestas 008, 010, o un calendario real).

**Comprobación de que no estaba ya medido.** El registro tenía 4 filas: CUSUM, víspera de
resultados, cupo de caída, volumen con precio quieto. Ninguna ordena por volatilidad propia ni
marca un estado en vez de un suceso. Es nueva; ahora es la fila 5.

**Comprobación de mirar al futuro (antes de correr).** He revisado `calma_residual.py` línea por
línea. No he arreglado nada:
- Varianza de la acción, de SPY y covarianza: ventanas de 60 sesiones que incluyen el día t, y la
  volatilidad residual resultante lleva `.shift(1)`, así que el lunes D usa hasta el cierre de D-1.
- Precio mínimo (cierre de D-1) y guarda de splits (ventana con `.shift(1)`): hasta D-1.
- «Primer día de la semana»: sale de comparar la semana ISO del día con la del día anterior en el
  calendario de SPY. No mira precios.
- El corte del 10% compara acciones del mismo lunes con datos de D-1.
- Dos cosas que no son del muestreo sino del montaje, iguales en todas las pruebas: (1) el universo
  son las carpetas que existen hoy, y una acción solo entra si su fichero tiene ≥ 300 filas en total
  (contando años futuros); eso es sesgo de supervivencia leve, compartido con `motor.cargar_diario`.
  (2) El muestreo carga el fichero diario entero, también lo posterior a junio de 2025; ningún cálculo
  de una fecha anterior usa valores posteriores (todo son ventanas hacia atrás) y no hay marcas
  después del 2024-06-30, pero el dato está en memoria. Es justo lo que pide cortar la propuesta 006.

**Lo que he tenido que decidir yo.**
- En el muestreo, nada: lo dejó escrito el creativo y lo he corrido tal cual (100 elegibles mínimo
  por lunes, 50 de 60 sesiones de historia, todo lo dice el fichero).
- En el contraste 014, «elegible» = tener volatilidad residual válida ese lunes en `_tranquilas()`
  (la misma bandera con la que el muestreo corta el 10%). Así el control son las otras ~250
  candidatas del mismo lunes, como pide la idea, no todas las filas como hace el motor.
- `y_res` usa la β de 60 días del motor recortada a [0, 3] y 1 si falta: copiado del contraste 009.
- «Cuánto pone cada año» lo he definido como efecto del año × eventos del año / suma de eso. Con un
  total cercano a cero, ese porcentaje no tiene sentido; lo he dejado igualmente porque la idea lo
  pedía.
- La curva por deciles es un diagnóstico, no un intento con otro cupo: no cuenta como prueba ni
  cambia el veredicto.

**Lo que no se puede concluir de esto.**
- No dice que la «anomalía de baja volatilidad» no exista: dice que **a 5 sesiones, en estas 400
  acciones, 2016-2024, y medido en σ propias**, no hay nada distinguible de cero. Con ±0,020σ de
  error, un efecto real de +0,02σ (pequeño pero no nulo) pasaría desapercibido; si existe, vive a
  más horizonte (propuesta 010), y esta prueba no lo puede ver.
- No dice nada de la parte de la idea que pasaba por el mercado: el contraste dentro de la sesión
  cancela por construcción lo que hace el mercado ese lunes (propuesta 008), y la β baja de las
  marcadas solo se nota ahí.
- Los tramos malos solo tienen 75 lunes y 2.161 eventos; el −0,026σ allí es ruido (t −0,59) y no
  refuta ni confirma el mecanismo de apalancamiento.
- Las marcadas son pocas y muy repetidas: 214 acciones distintas, y 10 de ellas (BRK-B, APH, HON,
  AJG, AME, JNJ, ITW, GL, ACN, BRO) son el 23% de las marcas. Las 11.239 marcas no son 11.239
  observaciones independientes; el `t` agrupado por sesión ya lo tiene en cuenta en parte, pero no
  por acción.

**Queja para el crítico** (no he tocado el motor): la puerta 2 compara con todas las filas sin
evento, incluidas las que el muestreo no consideraba candidatas; para la 009 eso no cambia nada
(−0,0018 frente a −0,0019 con el control correcto), pero sigue siendo la segunda vez que la medida que
decide tiene que salir de un contraste aparte.

**Coste**: 1,2 minutos de servidor la corrida del motor (solo datos diarios; los 26 minutos previstos
eran para muestreos con minutos) y alrededor de un minuto más el contraste 014.

## El muestreo que se midio

Pegado aqui al terminar la vuelta: el fichero se borra para no acumular,
y con esto el informe se basta solo para reproducir la prueba.

```python
"""HIPOTESIS 009: las acciones de menor volatilidad PROPIA (la que no es de mercado),
marcadas una vez por semana.

Idea: bitacora/ideas/009_calma_residual_semanal.md

Cada primera sesion de la semana D se ordenan las acciones por su volatilidad
residual frente a SPY (desviacion tipica de lo que la accion hace que SPY no
explica, 60 sesiones hasta D-1) y se marca el 10% mas tranquilo. No hay umbral:
hay CUPO, como en la 004 y la 007, para que evento y control salgan de la misma
sesion y el mercado de ese dia se cancele.

Por que una vez por semana: la medida es a 5 sesiones. Si se marcara todos los
dias, las ventanas de 5 sesiones se solaparian y el `t` agrupado por sesion
saldria inflado (las filas de un dia y el siguiente comparten 4 de 5 dias). Con
una marca por semana las ventanas no se tocan, y el `t` del motor es honesto.

Causalidad, punto por punto:
  - residuo: retornos cierre a cierre de la accion y de SPY hasta D-1 (shift(1)).
  - varianza residual = var(accion) - cov(accion, SPY)^2 / var(SPY), ventana de 60
    sesiones que termina en D-1. Nada de D ni posterior.
  - "primera sesion de la semana": se decide con el calendario de SPY, que se
    conoce de antemano. No mira precios.
  - elegibilidad: cierre de D-1 >= 5, historia completa, sin saltos de |ln| > 0.4
    en las 60 sesiones anteriores (los diarios vienen SIN ajustar por splits).
  - el corte del 10% compara acciones el mismo dia con datos de D-1: simultaneo.
Solo usa datos diarios; no abre ni un fichero de minutos.

Parametros fijados ANTES de medir. No se barren. Un solo modo.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

CUPO = 0.10            # fraccion de elegibles que se marca (las mas tranquilas)
HIST = 60              # sesiones para beta y varianza residual
MIN_HIST = 50
SALTO_SPLIT = 0.4      # |ln| cierre a cierre por encima = split o dato roto
PRECIO_MIN = 5.0
MIN_ELEGIBLES = 100
N_UNIVERSO = 400       # el mismo universo que correr.py por defecto
DESDE = pd.Timestamp("2015-10-01")
HASTA = pd.Timestamp("2024-06-30")

_RAIZ = os.environ.get("LAB_DATOS", "/opt/lopez_prado/src/machine_learning/data/raw_stocks")
_EST: dict = {}


def _diario(tk: str):
    p = Path(_RAIZ) / tk / "daily.parquet"
    if not p.exists():
        return None
    d = pd.read_parquet(p, columns=["Close"])
    d = d[~d.index.duplicated(keep="last")].sort_index()
    idx = pd.DatetimeIndex(d.index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    d.index = idx.normalize()
    d = d[~d.index.duplicated(keep="last")]
    return d if len(d) >= 300 else None


def _universo():
    tk = sorted(x for x in os.listdir(_RAIZ) if (Path(_RAIZ) / x).is_dir())
    tk = tk[:: max(1, len(tk) // N_UNIVERSO)][:N_UNIVERSO]
    return [t for t in tk if t != "SPY"]


def _spy():
    if "spy" not in _EST:
        d = _diario("SPY")
        _EST["spy"] = d["Close"].astype(float)
    return _EST["spy"]


def _lunes_de_semana(idx: pd.DatetimeIndex) -> pd.Series:
    """True en la primera sesion de cada semana ISO, segun el calendario de SPY."""
    iso = idx.isocalendar()
    sem = (iso["year"].astype(int) * 100 + iso["week"].astype(int)).to_numpy()
    prim = np.r_[True, sem[1:] != sem[:-1]]
    return pd.Series(prim, index=idx)


def _tranquilas() -> pd.DataFrame:
    """Por sesion y accion: volatilidad residual (D-1) si es elegible, NaN si no."""
    if "vr" in _EST:
        return _EST["vr"]
    spy = _spy()
    rs = np.log(spy).diff()
    var_m = rs.rolling(HIST, min_periods=MIN_HIST).var()
    cols = {}
    for tk in _universo():
        d = _diario(tk)
        if d is None:
            continue
        c = d["Close"].astype(float).reindex(spy.index)
        r = np.log(c).diff()
        cov = r.rolling(HIST, min_periods=MIN_HIST).cov(rs)
        var_i = r.rolling(HIST, min_periods=MIN_HIST).var()
        resid = (var_i - cov ** 2 / var_m).clip(lower=0.0)
        vr = np.sqrt(resid).shift(1)                       # solo hasta D-1
        salto = (r.abs() > SALTO_SPLIT).astype(float).rolling(HIST, min_periods=1).max().shift(1)
        ok = ((c.shift(1) >= PRECIO_MIN) & (vr > 0) & np.isfinite(vr)
              & (salto.fillna(1.0) == 0.0))
        cols[tk] = vr.where(ok)
    V = pd.DataFrame(cols)
    _EST["vr"] = V
    return V


def _marcas() -> dict:
    """Por accion: lista de sesiones marcadas. Se calcula una sola vez por proceso."""
    if "marcas" in _EST:
        return _EST["marcas"]
    V = _tranquilas()
    prim = _lunes_de_semana(V.index)
    n = V.notna().sum(axis=1)
    out: dict = {tk: [] for tk in V.columns}
    for dia in V.index[(V.index >= DESDE) & (V.index <= HASTA) & prim.to_numpy()]:
        if n[dia] < MIN_ELEGIBLES:
            continue
        fila = V.loc[dia].dropna()
        k = max(1, int(round(CUPO * len(fila))))
        for tk in fila.nsmallest(k).index:
            out[tk].append(dia)
    _EST["marcas"] = out
    return out


# --------------------------------------------------------- hipotesis ----
def instantes(ticker: str, diario: pd.DataFrame, cargar_minutos) -> list:
    if ticker == "SPY":
        return []
    return list(_marcas().get(ticker, []))
```
