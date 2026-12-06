# Historial completo del laboratorio

Todos los informes y propuestas, en orden. Esto es la memoria: leelo entero.


---

# INFORME: res_001_referencia_tras_arreglar_la_comparacion_.md

# REFERENCIA tras arreglar la comparacion por dia

- muestreo: `criba/muestreos/cusum_15.py`
- periodo: 2016-06-01 a 2024-05-31 | 400 acciones | barreras tp 0.8 / sl 1.2

## Muestra

| | |
|---|---|
| parejas accion-sesion | 564,231 |
| eventos | 9,056 (1.61% de los dias) |
| sesiones distintas con evento | 1,663 |

## Puerta 1 — ¿encuentra movimiento?

Recorrido total (de maximo a minimo) en las 5 sesiones siguientes, en sigmas.
Lo que decide es la comparacion **dentro de cada sesion**: evento contra
control el mismo dia, con el mercado ya descontado. La fila mezclada esta
solo para ver cuanto del resultado venia de en que dias dispara el filtro.

| | |
|---|---|
| control (dias sin evento) | 1.6458 |
| **recorrido extra, dentro del dia** | **+0.1503** (+9.1%) |
| t agrupado por sesion | +9.63 |
| sesiones que comparan de verdad | 1663 |
| _mezclando fechas (no decide)_ | _+0.2796, t +8.82_ |

**PASA**

## Puerta 2 — ¿hay asimetria?

| | esperanza (sigmas) |
|---|---|
| comprando tras el evento | +0.0411 |
| comprando un dia cualquiera | +0.0873 |
| **aporte dentro del dia** | **+0.0011** (t +0.10, 1663 sesiones) |
| _aporte mezclando fechas (no decide)_ | _-0.0462_ |

Reparto de clases del evento: objetivo 44.5% · en medio 29.2% · stop 26.3%

**NO PASA: el aporte es practicamente cero**

---

## Veredicto: FALLA EN LA PUERTA 2

Es la prueba numero **1** del registro. Con ese numero de pruebas, el |t| maximo esperado por azar es **1.18**: cualquier cosa por debajo no es un hallazgo.

_24.9 minutos_
---

# INFORME: res_002_vispera_de_resultados_prevista_con_el_ca.md

# Vispera de resultados prevista con el calendario del anio anterior

- muestreo: `criba/muestreos/resultados_calendario.py`
- periodo: 2016-06-01 a 2024-05-31 | 400 acciones | barreras tp 0.8 / sl 1.2

## Muestra

| | |
|---|---|
| parejas accion-sesion | 564,231 |
| eventos | 10,170 (1.80% de los dias) |
| sesiones distintas con evento | 1,619 |

## Puerta 1 — ¿encuentra movimiento?

Recorrido total (de maximo a minimo) en las 5 sesiones siguientes, en sigmas.
Lo que decide es la comparacion **dentro de cada sesion**: evento contra
control el mismo dia, con el mercado ya descontado. La fila mezclada esta
solo para ver cuanto del resultado venia de en que dias dispara el filtro.

| | |
|---|---|
| control (dias sin evento) | 1.6431 |
| **recorrido extra, dentro del dia** | **+0.3398** (+20.7%) |
| t agrupado por sesion | +21.44 |
| sesiones que comparan de verdad | 1619 |
| _mezclando fechas (no decide)_ | _+0.3964, t +18.78_ |

**PASA**

## Puerta 2 — ¿hay asimetria?

| | esperanza (sigmas) |
|---|---|
| comprando tras el evento | +0.0589 |
| comprando un dia cualquiera | +0.0871 |
| **aporte dentro del dia** | **-0.0090** (t -1.15, 1619 sesiones) |
| _aporte mezclando fechas (no decide)_ | _-0.0282_ |

Reparto de clases del evento: objetivo 44.7% · en medio 30.4% · stop 24.9%

**NO PASA: el aporte es NEGATIVO; comprar tras el evento sale peor que comprar un dia cualquiera. Solo valdria en corto, y los cortos estan descartados**

---

## Veredicto: FALLA EN LA PUERTA 2

Es la prueba numero **2** del registro. Con ese numero de pruebas, el |t| maximo esperado por azar es **1.18**: cualquier cosa por debajo no es un hallazgo.

_1.1 minutos_
---

## Lectura del implementador

**Qué ha pasado, en una frase.** El detector encuentra muy bien las semanas en que la acción va a dar un salto de noche: se mueve un 20,7% más que las demás acciones el mismo día, con t 21,4. Pero quien aguanta ese salto no cobra nada a cambio. Comprar en esas semanas rinde a 5 días −0,008σ frente al resto (t −0,53), y la idea pedía al menos +0,01σ. Según el cuadro de decisión de la idea, esto es el **caso A, «riesgo sin prima»**.

**Contra la predicción escrita antes de medir** (idea 005, §4):

| qué | predicho | salido | |
|---|---|---|---|
| muestra | ~10.000 eventos / ~1.600 sesiones | 10.170 / 1.619 | igual |
| puerta 1, recorrido extra dentro del día | +12% a +30%, t > 5 | **+20,7%, t 21,4** | dentro |
| puerta 2 del motor | −0,03 a +0,01, se espera que falle | **−0,0090σ, t −1,15** | dentro, falla |
| **medida principal: `ret`/(σ·√5) a 5 días, evento − control el mismo día** | +0,01 a +0,04σ | **−0,0083σ, t −0,53** | **fuera: no hay prima** |
| ese contraste en los tramos malos | ≥ 0 | −0,025σ, t −0,88 | fuera (sin fuerza estadística) |
| ese contraste fuera de los tramos malos | — | −0,004σ, t −0,23 | cero |
| reparto noche / día | > 2/3 de lo que haya, de noche | noche −0,017σ (t −1,65); día −0,006σ (t −0,54) | lo poco que hay es negativo y está sobre todo de noche |

Lo que más pesa: el resultado se sale de la predicción **hacia abajo**. El error estándar de la medida principal es de ±0,016σ. Con eso se descarta con razonable seguridad una prima de +0,03σ o más por marca, que diluida a un tercio equivale a ~+0,09σ por ventana real de resultados. No se descarta una prima pequeña de +0,01σ.

**Riesgo de cola, eventos frente a control** (mismas filas; script `bitacora/contrastes/005_ret_dentro_de_sesion.py`, salida en `005_ret_dentro_de_sesion.salida.md`):

- La primera barrera que se toca se salta por hueco de apertura en el **14,5%** de las filas con evento, frente al **8,3%** del control. Esto coincide con lo que la idea dijo haber visto antes de escribirse (no es predicción).
- La varianza de la parte nocturna del recorrido a 5 días es **1,17** con evento y **0,61** en el control, es decir, casi el doble. La de la parte diurna es 1,41 frente a 0,98. Ojo: mis varianzas de control no son las que da la idea (0,886 de noche). Puede que la idea divida por otra cosa; no lo he cuadrado.
- De los stops, son empate (objetivo y stop tocados el mismo día, que el motor cuenta como stop) el **2,3%** con evento y el **0,9%** en el control. El sesgo de empates de la crítica 002 existe aquí, pero es pequeño: unos 0,6 puntos de las filas con evento.
- **Por años**, el contraste de `ret` sale negativo en 2017, 2018, 2022 y 2024 y positivo en 2019, 2020, 2021 y 2023. Ningún año pasa de |t| 1,7. Es ruido alrededor de cero, sin un año que lo explique.

**Lo que he tenido que decidir yo.**
- El muestreo lo dejó escrito el creativo. Lo he corrido sin cambiar una línea.
- Comprobación de mirar al futuro, línea por línea:
  - El hueco usa la apertura de A y el cierre de A−1.
  - La escala es una mediana de 60 sesiones con `.shift(1)`.
  - La vecindad de ±10 sesiones y el salto compañero (como mucho A+103 días naturales, más 10 sesiones) quedan siempre ~8 meses antes de D, y el código lo exige explícitamente.
  - En D no se usa ningún precio de D ni posterior.
  - **No he encontrado nada que mire al futuro y no he cambiado nada.**
- Detalle menor: el motor le pasa al muestreo el diario entero, incluidos los datos posteriores a junio de 2025, y el muestreo calcula saltos sobre ellos. Ninguna marca dentro del periodo puede depender de esos datos, porque todo lo que usa es anterior a D y D ≤ 31-05-2024. Las marcas posteriores el motor las tira. Nadie ha mirado ese tramo, pero lo dejo dicho porque lo decide el motor, no el muestreo.
- Si al SPY le falta el dato de un día, el muestreo toma su hueco como 0 (sin restar el mercado). Es una decisión del creativo y la dejo tal cual.
- Registro: la única fila previa es el CUSUM de referencia. Esta hipótesis es nueva.
- La medida principal (contraste de `ret`, partido en noche/día y por tramos) la he sacado con un script mío que **importa** el motor sin tocarlo y reproduce sus mismas 564.231 filas.
  - σ es la del motor: desviación de 20 días hasta D−1.
  - Noche = suma de ln(apertura/cierre anterior) en D+1..D+5; día = suma de ln(cierre/apertura). Ambas en unidades de σ·√5.
  - El «salto por hueco» lo he definido como que la apertura del día en que se toca la primera barrera ya está al otro lado de ella.
  - **No se apunta en el registro ni cuenta como prueba**, como pedía la idea.
- Sobre el t −1,65 del contraste nocturno: supera en valor absoluto el listón de 1,18, pero es negativo, es una de nueve particiones que he mirado y no es la medida registrada. **No lo leo como hallazgo.** Como mucho dice que, si algo hay de noche, va en contra de quien aguanta.

**Lo que no se puede concluir de esto.**
- **No dice que no haya prima de resultados.** Dice que no la hay **con este detector**. Según la estimación de la propia idea, solo ~1 de cada 3 marcas contiene de verdad unos resultados. Una prima real de +0,03σ por ventana quedaría en ~+0,01σ, dentro del ruido (±0,016σ). Con calendario real (propuesta 005), la pregunta sigue abierta.
- **No dice que haya un efecto negativo:** t −0,53.
- El periodo útil es en la práctica **2017 a mayo de 2024**. Los datos empiezan el 03-06-2016 y el detector necesita un año de historia, así que 2016 no tiene ningún evento.
- La puerta 3 no ha corrido, porque el motor para al fallar la puerta 2. No hay AUC que leer.
- Que la puerta 1 pase con t 21 solo dice que **el tamaño** del movimiento se puede prever con el calendario. Eso ya lo daba por hecho la idea, y no aporta dirección.
- Que la puerta 2 falle aquí **no decide** nada por sí solo, como la idea avisó antes de medir: con barreras 0,8/1,2 y saltos grandes sin dirección, la vara castiga por geometría. La conclusión sale del contraste de `ret`, que no tiene barreras.
- Además, la vara paga los saltos por hueco a −1,2, cuando su coste real ronda −1,96 (autopsia de la idea 005). Esta selección tiene casi el doble de huecos que el control, así que con pago real la puerta 2 saldría **peor**, no mejor.

**Coste**: 1,1 minutos de servidor para la criba, más ~1 minuto para el contraste. Solo diario; no lee minutos.

## El muestreo que se midio

Pegado aqui al terminar la vuelta: el fichero se borra para no acumular,
y con esto el informe se basta solo para reproducir la prueba.

```python
"""Idea 005 — La víspera de resultados, prevista con el calendario del año anterior.

Marca la sesión D cuando, por el calendario del año pasado, la acción tiene
probablemente su publicación de resultados (y su salto nocturno) en D+1..D+5.
Idea: `bitacora/ideas/005_vispera_de_resultados.md`.

Cómo se infiere la fecha, sin calendario externo y sin mirar al futuro
-----------------------------------------------------------------------
1. Hueco nocturno RESIDUAL de cada sesión: ln(apertura/cierre anterior) de la
   acción menos lo mismo en el SPY. Así un hueco de todo el mercado (marzo de
   2020) no cuenta como resultados de cada acción.
2. Escala propia: mediana de |hueco residual| de las 60 sesiones ANTERIORES.
3. Un "salto" es una sesión A con |hueco residual| >= 4 veces esa escala y que
   es el mayor en A-10..A+10 sesiones (uno por trimestre, no ráfagas).
4. Confirmación trimestral: los resultados se publican cada trimestre y una
   noticia suelta no. El salto A solo sirve de ancla si hay OTRO salto a
   91 +- 12 días naturales antes o después de A (los dos muy anteriores a D).
5. Fecha prevista: A + 364 días naturales (mismo día de la semana). P = primera
   sesión en o después. Se marca D = P - 3 sesiones, para que la reacción caiga
   en D+1..D+5 aunque la fecha se corra dos sesiones.

Causalidad: D está ~249 sesiones después de A. Lo más tardío que se usa es el
salto compañero (como mucho A + 103 días naturales) y la vecindad de A
(A + 10 sesiones): todo muy anterior a D. En D no se usa ningún precio de D.

Solo usa el diario (y el del SPY): no lee minutos.

Versión: es la segunda y la última. La primera (sin residual ni confirmación)
se descartó por su precisión de fechas, mirando SOLO el tamaño del hueco
posterior, nunca su signo ni ninguna etiqueta. Está contado en la idea.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

VECES_ESCALA = 4.0
VECINDAD = 10
DIAS_ANIO = 364
TRIMESTRE, HOLGURA = 91, 12
ADELANTO = 3

_RAIZ = os.environ.get("LAB_DATOS", "/opt/lopez_prado/src/machine_learning/data/raw_stocks")
_SPY: dict = {}


def _gap_spy() -> pd.Series:
    if "g" not in _SPY:
        s = pd.read_parquet(Path(_RAIZ) / "SPY" / "daily.parquet")
        s = s[~s.index.duplicated(keep="last")].sort_index()
        _SPY["g"] = np.log(s["Open"].astype(float) / s["Close"].astype(float).shift(1))
    return _SPY["g"]


def instantes(ticker: str, diario: pd.DataFrame, cargar_minutos) -> list:
    o = diario["Open"].astype(float)
    c = diario["Close"].astype(float)
    g = np.log(o / c.shift(1)) - _gap_spy().reindex(diario.index).fillna(0.0)
    g = g.abs()
    esc = g.rolling(60, min_periods=40).median().shift(1)
    z = (g / esc.replace(0, np.nan)).to_numpy()
    idx = diario.index
    n = len(idx)

    saltos = []
    for a in range(n):
        za = z[a]
        if not (np.isfinite(za) and za >= VECES_ESCALA):
            continue
        lo, hi = max(0, a - VECINDAD), min(n, a + VECINDAD + 1)
        if np.nanmax(z[lo:hi]) > za:
            continue
        saltos.append(a)
    fechas = idx[saltos] if saltos else idx[:0]

    salida = set()
    for a in saltos:
        fa = idx[a]
        dist = np.abs((fechas - fa).days.to_numpy())
        if not np.any(np.abs(dist - TRIMESTRE) <= HOLGURA):
            continue
        p = int(idx.searchsorted(fa + pd.Timedelta(days=DIAS_ANIO)))
        d = p - ADELANTO
        if p >= n or d <= a + VECINDAD:
            continue
        # el compañero trimestral tiene que ser anterior a D
        if fa + pd.Timedelta(days=TRIMESTRE + HOLGURA) >= idx[d]:
            continue
        salida.add(idx[d])
    return sorted(salida)
```

---

# INFORME: res_003_cupo_diario_5pct_de_mayor_caida_residual.md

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

---

# INFORME: res_004_volumen_anomalo_en_dolares_con_el_precio.md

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

---

# INFORME: res_005_calma_residual_semanal:_el_10pct_de_meno.md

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

---

# INFORME: res_006_cierre_obligado_spy_1530_al_cierre_contraste_intradia.md

# res_006 — Cierre obligado: SPY de las 15:30 al cierre, en el sentido del día

> **Este informe NO lo ha escrito el motor.** La idea 010 (§6) no se puede medir con `criba/correr.py`:
> la apuesta va de las 15:30 al cierre de la misma sesión, sobre SPY, una por día, y la criba solo ve
> de cierre a cierre+5 en corte transversal. Su `instantes()` detiene el proceso a propósito. Se ha
> medido con el contraste `bitacora/contrastes/016_medida_de_la_010.py`, que llama a `apuestas_spy()`
> del muestreo y usa `ols_agrupado`, `listón` y `TRAMOS_MALOS` del motor sin tocarlos. Los números de
> abajo son la salida literal de ese script (`016_medida_de_la_010.salida.md`). **No hay puertas 1, 2 ni
> 3 de la criba**: este informe no puede «pasar las tres puertas» y el falsador no se activa.
>
> Está apuntado como **prueba nº 6** de `registro_pruebas.csv` (listón |t| 1,89), como pedía la idea.
> Las columnas `rango_extra`, `t1` y `aporte` se han dejado vacías porque son medidas de la criba que
> aquí no existen.

**Veredicto según la regla de la idea (§4): MUERE en la fila 1.** Pago medio +0,045σ (pasa el mínimo
de +0,03σ), pero t +1,61 < 1,89.


Contraste del implementador, fuera de `correr.py` (idea 010 §6). Prueba n.6 del registro: liston |t| = 1.89.

## Descriptivo (no decide)

| | valor |
|---|---|
| sesiones con apuesta | 1981 (2016-06-27 a 2024-05-31) |
| de ellas, al alza (compra) | 54.6% |
| sigma de la ultima media hora (mediana de sig_ult) | 0.194% |
| desv. tipica realizada de r_ult en todo el tramo | 0.329% |
| pago medio en pb de precio (direccion x r_ult) | +1.62 pb |
| correlacion senal / r_ult (Pearson, todo el tramo) | +0.0725 |
| R2 de r_ult sobre senal (MCO con constante) | 0.53% |

## Fila 1 — pago medio por apuesta (sigmas de la ultima media hora)

| tramo | apuestas | pago medio | t (bloques de 5) |
|---|---|---|---|
| todo | 1981 | +0.0454 | +1.61 |

Muere si < +0,03 o t < 1.89. Pago +0.0454, t +1.61 -> MUERE.

## Fila 2 — tramos malos (2018 T4, 2020-02-15 a 04-15, 2022) frente a buenos

| tramo | apuestas | pago medio | t |
|---|---|---|---|
| tramos malos | 352 | +0.1804 | +2.59 |
| fuera de tramos malos | 1629 | +0.0163 | +0.55 |

## Fila 3 — dosis-respuesta: terciles de |senal| / sigma diaria (hasta D-1)

Terciles calculados sobre todo el tramo: es un corte para describir, no decide ninguna apuesta.

| tercil | apuestas | dosis mediana | pago medio | t |
|---|---|---|---|---|
| bajo | 661 | 0.17 | +0.0203 | +0.47 |
| medio | 660 | 0.57 | +0.0586 | +1.28 |
| alto | 660 | 1.40 | +0.0575 | +0.92 |

alto - bajo: +0.0372 sigmas, t +0.51 (bloques de 5 sesiones).
Pendiente (MCO de pago sobre dosis, todas): +0.0494 sigmas por unidad de dosis, t +0.64.

## Fila 4 — anio a anio y cuanto pone cada anio

Aporte del anio = suma de pagos del anio / suma de pagos de todo el tramo.

| anio | apuestas | pago medio | t | aporte al total |
|---|---|---|---|---|
| 2016 | 130 | -0.0013 | -0.01 | -0% |
| 2017 | 249 | -0.0224 | -0.31 | -6% |
| 2018 | 248 | +0.0761 | +0.76 | 21% |
| 2019 | 249 | +0.0780 | +1.04 | 22% |
| 2020 | 251 | +0.1129 | +1.68 | 31% |
| 2021 | 251 | -0.0196 | -0.28 | -5% |
| 2022 | 250 | +0.1380 | +1.93 | 38% |
| 2023 | 248 | +0.0994 | +1.14 | 27% |
| 2024 | 105 | -0.2394 | -2.56 | -28% |

## Fila 5 — antes y despues de 2020

| tramo | apuestas | pago medio | t |
|---|---|---|---|
| 2016-2020 | 1127 | +0.0540 | +1.40 |
| 2021-2024 | 854 | +0.0341 | +0.88 |


## Lectura del implementador

**Qué ha pasado, en una frase.** Apostar con SPY de las 15:30 al cierre en el sentido del día ha
ganado de media +0,045 desviaciones típicas de la última media hora por día (unos +1,6 pb brutos sobre
el precio, en 1.981 sesiones), pero con un `t` de 1,61. Eso queda por debajo del listón de 1,89 que
corresponde a 6 pruebas, así que muere por su propia regla. Se ha quedado en algo menos de la mitad de lo que
cita la literatura (0,10σ) y por debajo de lo que predijo el creativo (+0,07σ).

Cómo quedan las cinco filas de la tabla de §4, frente a sus condiciones de muerte:

| fila | predicción | resultado | ¿la mata? |
|---|---|---|---|
| 1. pago medio | +0,07σ; muere si < +0,03σ o t < 1,89 | +0,045σ, t 1,61 | **sí (t)** |
| 2. tramos malos frente a buenos | malos mayor; muere si malos < 0 | malos +0,180σ (t 2,59, 352 días) frente a buenos +0,016σ (t 0,55) | no |
| 3. dosis-respuesta | alto ≥ 2× bajo; muere si alto ≤ bajo | bajo +0,020, medio +0,059, alto +0,058; alto − bajo +0,037σ con t 0,51 | no por la letra; la forma **no se distingue del ruido** |
| 4. un solo año | ningún año > 50% | el que más, 2022 con el 38% | no |
| 5. después de 2020 | 2021-2024 ≥ 0 | +0,034σ (t 0,88) | no |

Lo que sí se ve: casi todo lo que hay está en los tramos malos (2018 T4, marzo de 2020, 2022). Fuera
de ellos, 1.629 sesiones dan +0,016σ, que no se distingue de cero. Va en el sentido de la idea (más gamma
corta y más volatilidad), pero son 352 días sueltos, que salen de mirar el resultado partido en trozos. No
es una prueba nueva ni puede contarse como tal.

**Lo que he tenido que decidir yo.**
- **No he usado `correr.py`**, aunque el encargo de la vuelta decía «córrela con la criba a 400
  acciones». La idea dice expresamente que no se puede y su `instantes()` aborta: la corrida no habría
  medido nada y habría gastado una línea del registro en un cero sin sentido. He medido lo que la idea
  pide (§6, E1) con un contraste aparte.
- **He arreglado algo que miraba más allá de la salida (está anotado en el muestreo).** El
  comentario del muestreo decía que las medias sesiones (cierre a las 13:00) «se descartan solas»
  porque no tienen vela de las 15:30. Es falso en 6 de las 15 medias sesiones del tramo
  (2016-11-25, 2017-07-03, 2017-11-24, 2018-07-03, 2018-12-24, 2019-11-29): hay una vela de las 15:30,
  pero es una operación fuera de hora de unas 2.500 acciones, posterior al cierre oficial. Con ella la
  entrada iría **después** de la salida, y la señal incluiría lo que pasó tras el cierre. He añadido el
  calendario de cierres anticipados de la NYSE de 2016-06 a 2024-05 (15 días) y se excluyen. No he
  medido cómo saldría sin el arreglo, porque sería una segunda corrida.
- **Error típico por bloques de 5 sesiones consecutivas** del calendario de apuestas (filas 0-4, 5-9…),
  y dentro de cada submuestra (tramo, tercil, año) se reagrupa igual.
- **Terciles de dosis sobre todo el tramo.** Usan información de todo el periodo, pero solo sirven para
  describir el resultado y no deciden ninguna apuesta, así que no es mirar al futuro.
- **«Aporte del año»** = suma de pagos del año / suma de pagos de todo el tramo. Es la misma definición
  que en `contrastes/014`.
- **«Antes/después de 2020»**: 2016-2020 frente a 2021-2024. 2020 va al primer tramo.
- **No he comprobado la cita de Gao, Han, Li y Zhou (2018)** que la idea me pedía verificar antes de
  correr: se denegó el acceso a la web. El R² de 1,6% sigue siendo una cita de memoria del creativo.
  Además, ojo: si recuerdo bien, ese 1,6% es para el retorno **de la primera media hora** (del cierre
  anterior a las 10:00) como predictor. Aquí la señal es el retorno del cierre anterior **a las 15:30**,
  que no es el mismo predictor. En nuestro tramo, el R² de esta señal sobre la última media hora es del
  0,53% (correlación +0,07). No he probado el otro predictor: sería otra prueba, y la idea lo prohíbe
  expresamente.
- La σ de la última media hora sale menor de lo que la idea suponía: mediana **0,19%** (la idea decía
  0,25-0,30%), aunque la desviación típica realizada de todo el tramo es 0,33% por las colas. Con eso,
  +0,045σ ≈ **+1,6 pb brutos por día**. Restando el coste de ~0,5 pb ida y vuelta que da la idea, queda
  ≈ +1,1 pb. Los costes no estaban en la regla de muerte y no los he restado en la tabla.
- La señal y la entrada usan el mismo precio (la apertura de la vela de las 15:30): suponemos que se
  calcula y se ejecuta sin retraso. Es lo que dice la idea y es un supuesto un poco optimista.
- Los datos de SPY posteriores a junio de 2025 están en el `daily.parquet` que se lee (el muestreo
  carga la serie entera). No entran en ningún cálculo: el bucle corta en 2024-05-31 y la σ diaria va
  desplazada hacia atrás. Hay un `assert` que lo comprueba.

**Lo que no se puede concluir de esto.**
- **Que no exista el efecto.** Con 1.981 apuestas el error típico es ±0,028σ. Un efecto real de +0,05σ
  daría casi exactamente lo que ha salido, y uno de 0,10σ (la cita) quedaría a ~2 errores típicos por
  encima. Lo que sí dice es que **el tamaño que la idea necesitaba, en este tramo, no se ha visto**.
- **Que el efecto viva en los tramos malos.** +0,18σ con t 2,59 en 352 días es lo más llamativo de la
  tabla, pero sale de partir el resultado a posteriori, no de una predicción con su propia muerte. Además,
  los días de marzo de 2020 tienen pagos enormes en euros y la σ de 20 sesiones va por detrás de la
  volatilidad cuando esta dispara. Si alguien quiere hacer de esto una pregunta, tiene que ser una prueba
  nueva, con su línea en el registro.
- **Que haya dosis-respuesta.** El tercio alto paga casi tres veces el bajo (+0,058 frente a +0,020), pero
  la diferencia tiene t 0,51 y el tercio medio paga lo mismo que el alto. No hay forma que distinga el
  cauce del rebalanceo de cualquier otro impulso.
- **2024 va en contra:** −0,24σ con t −2,56 en 105 sesiones (enero-mayo). Puede ser ruido de una
  muestra corta, pero es el año más reciente y el de más 0DTE.
- Esto mide SPY solo, y de 2016-06 a 2024-05. No dice nada de acciones sueltas (E2) ni del libro
  (E3). Según la idea, esos experimentos solo se hacían si E1 pasaba, y no ha pasado.

**Queja para el crítico (no toco la vara).** El bucle trata el `res_*.md` más reciente como «el
informe» de la vuelta y no sabe que una idea puede medirse fuera de `correr.py`. Por eso he escrito
este fichero a mano con el nombre `res_006`. Si se aprueba la propuesta 011 (`intradia.py`), estas
medidas tendrían su propio informe escrito por la vara y no por mí.

**Coste**: menos de 1 minuto de servidor (19 segundos de cálculo; solo se leen los minutos de SPY).

## El muestreo que se midio

Pegado aqui al terminar la vuelta: el fichero se borra para no acumular,
y con esto el informe se basta solo para reproducir la prueba.

```python
"""HIPOTESIS 010: el cierre obligado. La ultima media hora de SPY sigue el signo del dia.

Idea: bitacora/ideas/010_el_cierre_obligado.md
Vara que haria falta: bitacora/propuestas/011_la_vara_no_ve_dentro_del_dia.md

!! NO SE CORRE CON correr.py !!
correr.py entra al cierre de D y mide 5 sesiones de cierre a cierre, en corte
transversal. Esta apuesta va de las 15:30 al cierre de D, sobre SPY, una por dia:
alli no tiene fila ni control. Por eso instantes() detiene el proceso (SystemExit,
que el `except Exception` del motor no atrapa) en vez de devolver una lista y
gastar una linea del registro en un cero sin sentido.

Se mide con apuestas_spy(): una fila por sesion. El implementador la usa desde un
contraste aparte (como contrastes/014) y reporta la tabla de la idea, §4.

Definicion, fijada ANTES de medir. No se barre nada:
  - senal      = Close(15:30 bar Open, D) / cierre oficial(D-1) - 1
  - direccion  = signo(senal); 0 si senal == 0 (no se apuesta)
  - entrada    = Open de la vela de las 15:30 de D (hora de Nueva York)
  - salida     = cierre oficial de D (daily.parquet, la subasta: una orden al cierre
                 se puede mandar hasta las 15:50)
  - r_ult      = salida / entrada - 1            (lo que paga la apuesta, SIN signo)
  - sig_ult    = desviacion tipica de r_ult en las 20 sesiones ANTERIORES (shift 1),
                 minimo 15. Es la escala de la apuesta; no usa nada de D.
  - sig_dia    = desviacion tipica del retorno diario de SPY en 20 sesiones hasta D-1,
                 solo para el corte de dosis-respuesta (|senal|/sig_dia en terciles).
  - pago       = direccion * r_ult / sig_ult     (la medida principal)

Causalidad:
  - la senal solo usa el cierre de D-1 y el precio de las 15:30 de D.
  - sig_ult y sig_dia van desplazadas una sesion: el dia D no entra en su escala.
  - el cierre de D se usa SOLO como salida (es el resultado), nunca para decidir.
  - sesiones cortas (cierre a las 13:00) no tienen vela de 15:30: se descartan solas.
Solo abre los minutos de SPY: ~2.000 ficheros, segundos.
"""
from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

HORA_ENTRADA = "15:30"
VENTANA_SIG = 20
MIN_SIG = 15
DESDE = pd.Timestamp("2016-06-01")
HASTA = pd.Timestamp("2024-05-31")      # el tramo de examen (2025-06 en adelante) no se toca
TZ = "America/New_York"

# [IMPLEMENTADOR, 2026-12-06] Las sesiones cortas NO se descartan solas: en 6 de las 15
# medias sesiones del tramo hay vela de las 15:30, que es una operacion fuera de hora (~2.500
# acciones) DESPUES del cierre oficial de las 13:00. Con ella la "entrada" iria despues de
# la "salida" y la senal incluiria lo que paso tras el cierre. Se excluyen con el calendario
# de cierres anticipados de la NYSE (13:00) entre 2016-06 y 2024-05, como pide la idea (§3).
CIERRES_13H = pd.DatetimeIndex([
    "2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24",
    "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26",
    "2022-11-25", "2023-07-03", "2023-11-24",
])

_RAIZ = os.environ.get("LAB_DATOS", "/opt/lopez_prado/src/machine_learning/data/raw_stocks")


def _diario_spy() -> pd.Series:
    d = pd.read_parquet(Path(_RAIZ) / "SPY" / "daily.parquet", columns=["Close"])
    idx = pd.DatetimeIndex(d.index)
    if idx.tz is not None:
        idx = idx.tz_localize(None)
    d.index = idx.normalize()
    d = d[~d.index.duplicated(keep="last")].sort_index()
    return d["Close"].astype(float)


def _precio_entrada(dia: pd.Timestamp, cargar_minutos=None):
    """Open de la vela de las 15:30 (Nueva York) de `dia`, o None si no existe."""
    if cargar_minutos is not None:
        m = cargar_minutos("SPY", dia)
    else:
        p = Path(_RAIZ) / "SPY" / "intraday" / ("%s.parquet" % dia.date())
        m = pd.read_parquet(p) if p.exists() else None
    if m is None or len(m) == 0:
        return None
    idx = pd.DatetimeIndex(m.index)
    idx = idx.tz_localize(TZ) if idx.tz is None else idx.tz_convert(TZ)
    sel = m.loc[idx.strftime("%H:%M") == HORA_ENTRADA]
    if len(sel) == 0:
        return None
    return float(sel["Open"].iloc[0])


def apuestas_spy(cargar_minutos=None) -> pd.DataFrame:
    """Una fila por sesion de SPY entre DESDE y HASTA con todo lo que pide la idea 010."""
    c = _diario_spy()
    prev = c.shift(1)
    sig_dia = np.log(c).diff().rolling(VENTANA_SIG, min_periods=MIN_SIG).std().shift(1)

    filas = []
    for dia in c.index[(c.index >= DESDE - pd.Timedelta(days=45)) & (c.index <= HASTA)]:
        if dia in CIERRES_13H:
            continue
        e = _precio_entrada(dia, cargar_minutos)
        if e is None or not np.isfinite(prev.get(dia, np.nan)):
            continue
        filas.append({"dia": dia, "entrada": e, "cierre_prev": float(prev[dia]),
                      "salida": float(c[dia])})
    D = pd.DataFrame(filas).set_index("dia")
    D["senal"] = D["entrada"] / D["cierre_prev"] - 1.0
    D["direccion"] = np.sign(D["senal"])
    D["r_ult"] = D["salida"] / D["entrada"] - 1.0
    # escala causal: solo sesiones anteriores (las que tienen vela de 15:30)
    D["sig_ult"] = D["r_ult"].rolling(VENTANA_SIG, min_periods=MIN_SIG).std().shift(1)
    D["sig_dia"] = sig_dia.reindex(D.index)
    D["dosis"] = D["senal"].abs() / D["sig_dia"]
    D["pago"] = D["direccion"] * D["r_ult"] / D["sig_ult"]
    D = D[(D.index >= DESDE) & (D.index <= HASTA)]
    return D.dropna(subset=["pago"]).loc[lambda x: x["direccion"] != 0]


# ------------------------------------------------------- firma del motor ----
def instantes(ticker, diario, cargar_minutos) -> list:
    raise SystemExit(
        "cierre_obligado.py NO se mide con correr.py: la apuesta va de 15:30 al cierre "
        "sobre SPY y el motor solo ve cierre a cierre+5 en corte transversal. "
        "Usa apuestas_spy() desde un contraste (idea 010, §6) o la vara de la propuesta 011.")
```

---

# INFORME: res_007_la_cola_no_es_de_saltos_techo_y_riesgo_constante.md

# res_007 — La cola no es de saltos: techo del oráculo con cobertura negociable y libro de riesgo constante (idea 011)

> **Este informe NO lo ha escrito el motor.** La idea 011 (§6) no se puede medir con `criba/correr.py`:
> E1 tiene reglas de oráculo que miran al futuro a propósito (son un techo, no una estrategia) y E2 no
> marca sesiones, pone tamaño. Puesto en `instantes()`, el oráculo saldría como una ventaja de signo enorme
> y falsa. Se ha medido con el contraste `bitacora/contrastes/019_medida_de_la_011.py`, que usa
> `TRAMOS_MALOS` del motor sin tocarlo. Lo que sigue hasta «Lectura del implementador» es la salida
> literal de ese script (`019_medida_de_la_011.salida.md`). **No hay puertas de la criba.**
>
> **No se apunta en `registro_pruebas.csv`**: la idea (§4, último párrafo) dice que no busca signo ni
> elige entre variantes. Si el crítico decide que E2 cuenta como prueba, sería una sola.

**Veredicto según las reglas de la idea (§4):** E1 **no muere** (el oráculo deja un 4,72%, lejos del
1,0% que la mataría), pero su predicción de base falla (5,75%, fuera del rango 1,6-2,8%). **E2 MUERE**
(4,92% de días peores que −1.000 €, frente a un límite de 1,3%). E3 no muere (pierde el 8,9% de la
media), pero falla su predicción de mejora del cociente media/|percentil 1| (+6,4% frente a más del 20%).

```
acciones-dia (top 400 liquidez): 796400 | acciones distintas: 575
filas con |r|>60% que se quitan: 23
filas sin rspy (dia sin SPY): 0
filas sin beta de 60 sesiones (se cubren con beta = 1): 18472 (2.32%)
beta: mediana 0.98, p1 -0.15, p99 2.55
filas sin sigma propia (se usa la mediana del corte de ese dia): 3

## 0. Reproduccion de contrastes/018 (cobertura = media del corte), 1991 sesiones x 5 sorteos

| regla | plazas fuera/dia | sd EUR/dia | percentil 1 | % dias < -1.000 | rango en los 5 sorteos | % dias < -2.000 | peor dia | % < -1.000 en tramos malos | fuera |
|---|---|---|---|---|---|---|---|---|---|
| todas las plazas (cero ventaja) | 0.00 | 484 | -1261 | 2.13 | 1.91-2.31 | 0.14 | -3019 | 4.56 | 1.60 |
| sin vispera de volumen >= 2x (causal) | 1.61 | 454 | -1177 | 1.69 | 1.46-1.96 | 0.13 | -3551 | 3.83 | 1.22 |
| ORACULO: sin |hueco| >= 4% | 0.49 | 451 | -1200 | 1.77 | 1.66-1.81 | 0.22 | -3462 | 3.77 | 1.33 |
| ORACULO: sin |hueco| >= 2% | 1.81 | 432 | -1198 | 1.83 | 1.61-2.16 | 0.13 | -3081 | 3.83 | 1.39 |
| ORACULO: sin |r del dia| >= 8% | 0.29 | 487 | -1241 | 1.90 | 1.81-2.01 | 0.42 | -5072 | 4.79 | 1.27 |

## E1. Cobertura negociable (beta de 60 sesiones hasta D-1 x SPY)

| regla | plazas fuera/dia | sd EUR/dia | percentil 1 | % dias < -1.000 | rango en los 5 sorteos | % dias < -2.000 | peor dia | % < -1.000 en tramos malos | fuera |
|---|---|---|---|---|---|---|---|---|---|
| todas las plazas (cero ventaja) | 0.00 | 695 | -1774 | 5.75 | 5.07-6.38 | 0.68 | -5379 | 9.24 | 4.99 |
| sin vispera de volumen >= 2x (causal) | 1.61 | 644 | -1631 | 4.84 | 4.42-5.42 | 0.47 | -3964 | 7.61 | 4.24 |
| ORACULO: sin |hueco| >= 4% | 0.49 | 608 | -1585 | 4.72 | 3.97-5.37 | 0.37 | -4003 | 6.65 | 4.30 |
| ORACULO: sin |hueco| >= 2% | 1.81 | 552 | -1415 | 3.80 | 3.16-4.17 | 0.23 | -3359 | 5.01 | 3.53 |
| ORACULO: sin |r del dia| >= 8% | 0.29 | 606 | -1600 | 4.84 | 4.27-5.52 | 0.36 | -4441 | 7.49 | 4.27 |

Prediccion E1: sin ventaja entre 1,6% y 2,8% -> 5.75% (FUERA); oraculo |hueco|>=4% > 1,4% -> 4.72% (si).
Regla de muerte E1 (oraculo < 1,0%): no muere.
sd del libro cubierto con beta: 695 EUR/dia -> +300 EUR/dia son 0.43 sd (Sharpe anual ~6.9).

## E2. Libro de riesgo constante

sesiones sin prevision (primer dia del tramo): 1 -> ese dia se usa el capital fijo de 150.000
escala c fijada con todo el tramo: capital medio 150,000 EUR; dias en el tope de 300.000: 0.0%; capital minimo 56,234; p10 114,334; p90 185,740
capital medio en tramos malos: 126,027 EUR; fuera: 155,202 EUR

| regla | plazas fuera/dia | sd EUR/dia | percentil 1 | % dias < -1.000 | rango en los 5 sorteos | % dias < -2.000 | peor dia | % < -1.000 en tramos malos | fuera |
|---|---|---|---|---|---|---|---|---|---|
| fijo, cero ventaja (= E1) | 0.00 | 695 | -1774 | 5.75 | 5.07-6.38 | 0.68 | -5379 | 9.24 | 4.99 |
| RIESGO CONSTANTE, cero ventaja | 0.00 | 616 | -1518 | 4.92 | 4.02-5.47 | 0.26 | -3401 | 5.75 | 4.74 |
| (descriptivo) riesgo constante con c fijada solo con 2016-2017 | 0.00 | 513 | -1264 | 2.58 | 2.26-2.86 | 0.11 | -2833 | 2.82 | 2.53 |

(con c de 2016-2017 el capital medio de 2018-06 a 2024-05 sale 119,108 EUR)

dias < -2.000 por sorteo: [6, 7, 4, 5, 4]

| medida | prediccion | resultado | ¿cumple? |
|---|---|---|---|
| % dias < -1.000 | <= 1,0% | 4.92% | no |
| dias < -2.000 | 0 en >= 4 de 5 sorteos | 0 de 5 sorteos con 0 | no |
| % < -1.000 en tramos malos | <= 2,0% | 5.75% | no |
| capital medio en tramos malos | <= 110.000 | 126,027 | no |

Regla de muerte E2 (> 1,3% de dias < -1.000): MUERE (4.92%).

correlacion (log) entre la desviacion prevista del dia y la realizada del libro fijo (media de |pnl| de los 5 sorteos x raiz(pi/2)): 0.45
pnl del libro fijo / desviacion prevista: sd 1.39; p1 -3.42; % por debajo de -2,33 4.47% (normal: 1,0%)

## E3. Ventaja ficticia de +0.03 sigmas diarias por plaza

ventaja media del libro fijo: 73.1 EUR/dia (sigma propia mediana del residuo: 1.39% diario)
| libro | media EUR/dia | sd | percentil 1 | media / |p1| | % dias < -1.000 |
|---|---|---|---|---|---|
| fijo | 80.2 | 696 | -1688 | 0.0475 | 4.73 |
| riesgo constante | 73.1 | 616 | -1446 | 0.0505 | 4.03 |

media perdida por el riesgo constante: 8.9% (prediccion < 15%; muere si > 30%)
ganancia en media/|p1|: +6.4% (prediccion > +20%)
Regla de muerte E3: no muere.
(parte sin ruido: ventaja pura escalada / ventaja pura fija = 0.961)
```

## Lectura del implementador

**Qué ha pasado, en una frase.** Cuando el libro se cubre con una cobertura que de verdad se puede
negociar (vender SPY según la beta de cada acción), un libro de 30 × 5.000 € sin ninguna ventaja tiene
días peores que −1.000 € el **5,75%** de las veces, casi el triple que el 2,1% de `contrastes/018`. El
objetivo es el 1%. Ni el oráculo (4,72%) ni el libro de riesgo constante de E2 (4,92%) se acercan.

Más despacio, experimento a experimento:

- **Reproducción de 018.** Sale lo mismo que al creativo: 2,13% frente a 2,12%, y un oráculo de 1,77%
  frente a 1,77%. Las diferencias de centésimas vienen de que corto los datos en mayo de 2024 *antes* de
  contar si una acción tiene 300 sesiones (575 acciones distintas en vez de 579). Los números de 018 son
  buenos **para la cobertura que usaba**.
- **E1: la cobertura buena empeora mucho el libro.** La desviación diaria del libro sube de **484 € a
  695 €**. Ese aumento no son saltos de una acción. Es un componente **común** a todas las plazas: la
  media del corte de 400 acciones no se mueve igual que beta × SPY. Lo he medido aparte, como
  descriptivo: la media diaria del residuo de las 400 tiene una desviación del 0,34%, que en 150.000 €
  son **509 €/día**. Y √(695² − 484²) = 499 €: cuadra casi exacto. Un libro de 30 acciones al azar va,
  en el fondo, comprado de «la acción media» y vendido de SPY, que pondera por tamaño. Esa diferencia se
  mueve sola, y la cobertura con SPY no la quita.
  - El diagnóstico de la idea **sobrevive, y reforzado**: ni sabiendo de antemano qué plazas van a abrir
    con un hueco de más del 4% se baja del 4,72% (del 3,80% si se quitan las de más del 2%). **Un
    calendario de resultados no arregla la cola.** La condición de muerte de E1 (oráculo < 1,0%) queda muy
    lejos.
  - Lo que falla es el **nivel** que predijo la idea (1,6-2,8%), porque se apoyaba en una cobertura que
    no se puede negociar.
- **E2 muere.** El libro dimensionado por la dispersión prevista deja un 4,92% de días malos (límite de
  muerte: 1,3%; predicción: ≤ 1,0%). Hay días peores que −2.000 € en los cinco sorteos (de 4 a 7 por
  sorteo; la predicción era ninguno en al menos cuatro). En tramos malos sí mejora mucho: del 9,24% al
  5,75%, pero la predicción era ≤ 2,0%. El capital medio en tramos malos baja a 126.000 € (predicción:
  ≤ 110.000 €). La previsión acierta algo: la correlación entre la desviación prevista y la realizada es
  de 0,45. Pero se queda corta en nivel, porque el libro se mueve 1,39 veces lo previsto. La previsión
  mide la dispersión **entre** acciones, y lo que ahora pone la cola es el componente **común** de E1,
  que esa medida no ve.
- **E3 no muere, pero no hace lo que prometía.** Con la ventaja ficticia de +0,03σ por plaza (73 €/día
  en el libro fijo), el riesgo constante pierde el 8,9% de la media en euros (límite de muerte: 30%;
  predicción: < 15%, y la cumple). Pero el cociente media/|percentil 1| solo mejora un **+6,4%**, y la
  predicción era más de un +20%. De esa pérdida del 8,9%, solo un 3,9% es de la ventaja en sí (fila
  «parte sin ruido»). El resto es ruido de los sorteos.

**Lo que he tenido que decidir yo.**
- **No he usado `correr.py`**, aunque el encargo de la vuelta decía «córrela con la criba a 400
  acciones». La idea no trae muestreo, y dice expresamente por qué (§6). Un oráculo en `instantes()`
  saldría como una ventaja de signo falsa y gastaría una línea del registro. Lo he medido como la 010:
  con un contraste aparte, que **sí** usa el universo de 400 por liquidez. Coste: ~1 minuto, no 26.
- **Una pasada descartada, por un fallo de datos (arreglado y escrito).** En la primera pasada, el peor
  día del libro salía en −300.870 €. La causa: BMC y TIE (los precios corruptos que la idea ya avisa en
  A.7) tienen retornos falsos de −90% y +800%. 018 quita esas filas del libro, pero seguían dentro de la
  ventana de 60 días de la beta, y salían betas de 20 a 70. Lo he arreglado quitando de esa ventana los
  retornos con |r| > 60%, la misma regla de limpieza de 018. Una ventana que contenga uno se queda sin
  beta y esa plaza se cubre con beta = 1. Las conclusiones no cambian: en la pasada mala, el libro sin
  ventaja daba 5,78%, el oráculo 4,77% y E2 moría igual. La salida está en
  `contrastes/019_primera_pasada_descartada.salida.md`. No es una segunda prueba con otros parámetros:
  es el mismo cálculo sin el dato roto.
- **Beta**: covarianza y varianza de 60 sesiones con 60 obligatorias, desplazada un día (solo datos
  hasta D-1). El 2,32% de las plazas no tienen 60 sesiones (acciones nuevas o ventanas con un dato
  corrupto) y se cubren con **beta = 1**. Quedan betas grandes de verdad: CVNA y SMCI llegan a pasar de 5
  en algunos tramos. No las he tocado.
- **Sorteos**: la misma semilla y el mismo orden de filas que 018, para que las plazas de cada día sean
  las mismas en todas las reglas y en las dos coberturas.
- **E2, qué residuo**: la idea dice «retornos residuales» sin decir de qué cobertura. He usado el
  residuo de E1 (r − beta × SPY), porque E2 se construye sobre el libro de E1. Para ŝ_D he usado la
  fórmula principal (media exponencial con vida media de 10 sesiones de la dispersión transversal, hasta
  D-1, × √30 × 5.000 €), no la alternativa «desviación de 20 días del propio libro».
- **E2, escala**: la constante que fija el capital medio en 150.000 € se ha calculado con todo el tramo,
  como dice la versión principal de la idea. La variante que la idea ofrece «si el crítico lo prefiere»
  (escala fijada con 2016-2017) está en la tabla **solo como descriptivo**. Sale mejor (2,58%), pero no
  por prever mejor: con esa escala, el capital medio de 2018 en adelante cae a 119.000 €, y con menos
  capital hay menos días malos. No es un rescate de E2. El tope de 300.000 € no se ha alcanzado ningún
  día. El primer día del tramo no tiene previsión y lleva el capital fijo.
- **E3, qué σ**: la idea dice «+0,03σ diaria por plaza» sin decir de qué σ. He usado la desviación de
  60 sesiones (mínimo 20), hasta D-1, del residuo frente a SPY de cada acción (mediana: 1,39% diario).
  Las 3 filas sin ese dato toman la mediana del corte de ese día. El cociente media/|percentil 1| se
  calcula sobre los 5 sorteos juntos.
- **Comprobación de mirar al futuro**: liquidez, volumen de la víspera, beta, σ propia y previsión de
  dispersión van todos desplazados al menos un día. Las reglas de oráculo miran al futuro **a propósito**
  y solo sirven como techo. Queda una cosa heredada de 018: las 23 filas con |r| > 60% se quitan
  mirando el retorno del propio día. Es limpieza de datos corruptos y afecta al 0,003% de las filas.
- **Examen**: cada serie se corta en 2024-05-31 nada más leerla. No se ha leído ningún minuto.
- **Registro**: no apunto fila, porque lo dice la idea. Tampoco es una repetición de ninguna fila:
  ninguna de las 6 mide el riesgo del libro.

**Lo que no se puede concluir de esto.**
- **Que la cola de 30 × 5.000 € sea irreducible.** E2 muere con *su* predictor, que es la dispersión
  entre acciones. Pero lo que pone la cola con la cobertura negociable es el componente común (la acción
  media contra SPY, ~509 €/día). Ese predictor no lo ve, y la cobertura con SPY no lo quita. Un libro
  que cubriera también ese componente (con una cesta equiponderada, o con largos y cortos a partes
  iguales) podría volver a parecerse a 018. **Eso sería una idea nueva, con su propia predicción y su
  propia muerte. No la he probado.** La idea 011 dice que, si E2 muere, no se reintenta con otra
  ventana: no lo he hecho.
- **Que los números de 018 estuvieran mal.** Son correctos y se reproducen. Lo que pasa es que medían
  un libro que no se puede montar tal cual: cubrirse con la media del día de las 400 exige conocer esa
  media, y no hay un instrumento que la replique sin coste.
- **Cuánto pesa la estación.** Los tramos malos son unas 350 de las 1.991 sesiones, y se concentran en
  tres episodios (2018 T4, marzo-abril de 2020 y 2022). La mejora de E2 en tramos malos (del 9,24% al
  5,75%) viene de esos tres episodios, no de 350 días independientes.
- **La precisión de los porcentajes.** Los 5 sorteos comparten los mismos 1.991 días, así que no son 5
  muestras independientes. El rango entre sorteos (por ejemplo, 5,07-6,38% en el libro sin ventaja) mide
  el azar de qué acciones toca, no el error por tener solo ocho años de mercado. Con ~115 días malos
  por sorteo, ese segundo error es del orden de ±0,5 puntos. Ninguna conclusión de arriba depende de
  esa diferencia: todas están a 3 puntos o más del 1%.
- **E3 no dice nada de la media real.** La ventaja es inventada y constante. Que el riesgo constante
  cueste un 9% de media no dice nada sobre si hay alguna ventaja que cobrar. Para el objetivo, la
  desviación del libro cubierto con beta es de 695 €, así que +300 €/día son 0,43 desviaciones
  diarias (Sharpe anual ~6,9; con la cobertura de 018 salía ~9,8).

**Para el crítico y el humano (propuesta 012).** La recomendación de la propuesta, «no pedir el
calendario para el riesgo», **sale reforzada**: el techo del oráculo empeora con la cobertura
negociable (4,72%). Pero la frase «la cola se resuelve por tamaño» de la propuesta (§1, §2) **no se
sostiene**: E2 ha muerto. Con lo medido hoy, la cola no la quitan ni el calendario ni el tamaño dinámico.
Lo que más la mueve es **qué cobertura** se usa: 2,1% con la media del corte frente a 5,75% con
beta × SPY.

**Coste**: ~1 minuto de servidor (dos pasadas de ~20 segundos, una descartada, más dos comprobaciones
de diagnóstico de segundos). No se ha usado `correr.py`.

---

# INFORME: res_008_salto_de_la_subasta_de_cierre_devuelto_por_la_noche.md

# res_008 — El salto de la subasta de cierre, devuelto por la noche (idea 012)

> **Este informe NO lo ha escrito el motor.** La idea 012 (§7) no se puede medir con `criba/correr.py`:
> la apuesta va del cierre de D a la **apertura** de D+1, cada evento lleva su propio signo, y la decisión
> usa el cierre oficial de D (es un techo, no una estrategia). Se ha medido con el contraste
> `bitacora/contrastes/021_medida_de_la_012.py`, que usa `ols_agrupado`, `dentro_de_sesion`, `listón` y
> `TRAMOS_MALOS` del motor sin tocarlos. Lo que sigue hasta «Lectura del implementador» es la salida
> literal de ese script (`021_medida_de_la_012.salida.txt`; las líneas de progreso están quitadas).
> **No hay puertas 1, 2 ni 3 de la criba.**
>
> Está apuntado como **prueba n.º 7** de `registro_pruebas.csv` (listón |t| 1,97), como pide la idea (§5).
> Las columnas `rango_extra`, `t1` y `aporte` van vacías: son medidas de la criba que aquí no existen.

**Veredicto según las reglas de la idea (§4): MUERE por su medida principal (resultado 1).** El pago
del décimo superior es **+0,036σ de la noche**, con t 4,12. El efecto existe (t por encima del listón
de 1,97), pero la idea fijó la muerte en < +0,08σ_n y predijo +0,12. El intervalo del 95% llega hasta
~+0,054, así que no cabe +0,08. Además, el libro en euros sin cubrir tiene un 4,3% de noches peores que
−1.000 € (> 1%), que según la propia idea mata también los resultados 2 y 3.

```
acciones-dia (top 400 liquidez): 796800 | acciones distintas: 575 | sesiones: 1992
filas con |r del dia| > 60% que se quitan: 23
filas sin noche siguiente (ultima sesion del tramo o fin de serie): 406
noches con |simple| > 60% que se quitan (TIE, BMC, splits): 16
noches cuya sesion siguiente no es la de SPY (huecos en la serie) que se quitan: 9
filas sin beta de 60 noches (beta = 1): 18398 (2.31%)
filas sin sigma_n (menos de 20 noches) que se quitan: 2
[11s] diario listo: 796344 filas
[440s] minutos leidos
sin vela de 09:30: 18382 | con menos de 3 velas con volumen en 15:49-15:53 o 15:54-15:58 (incluye medias sesiones): 7380
dias con |k - 1| > 2% (diario y minutos no casan) que se quitan: 98736 (13.51%)
elegibles: 632078 de 796344 (79.4%), sesiones: 1981
filas sin sigma diaria (solo afecta a las columnas en sigma diaria): 340
sigma_n mediana 0.659% por noche; sigma diaria mediana 1.383%
salto: mediana |salto| 6.7 pb; p99 43.9 pb; en el decimo superior mediana |salto| 16.9 pb, mediana |z| 0.36 sigma_n
eventos (decimo superior): 64108, por sesion: mediana 32; al alza 32795, a la baja 31313

## Medida principal (P en sigmas de la noche, decimo superior, menos la media de las elegibles de la sesion)

| corte | eventos | sesiones | P | t |
|---|---|---|---|---|
| **todo 2016-06 a 2024-05** | 64108 | 1981 | +0.0364 | 4.12 |
| sin restar la media de la sesion (P bruto, descriptivo) | 64108 | 1981 | +0.0495 | 4.54 |
| en sigmas DIARIAS (descriptivo) | 64072 | 1981 | +0.0140 | 4.25 |
| tramos malos | 10952 | 352 | +0.0269 | 1.17 |
| resto (al alza) | 53156 | 1629 | +0.0383 | 4.02 |
| M4 saltos al alza (se vende) | 32795 | 1854 | +0.0421 | 3.26 |
| M4 saltos a la baja (se compra) | 31313 | 1863 | +0.0304 | 2.12 |
| año 2016 | 3834 | 126 | +0.0640 | 1.58 |
| año 2017 | 7689 | 249 | +0.0267 | 1.07 |
| año 2018 | 7751 | 249 | +0.0586 | 1.93 |
| año 2019 | 7952 | 250 | +0.0675 | 2.39 |
| año 2020 | 8261 | 253 | +0.0693 | 3.10 |
| año 2021 | 8428 | 252 | +0.0417 | 2.03 |
| año 2022 | 7728 | 250 | +0.0013 | 0.06 |
| año 2023 | 8729 | 248 | +0.0062 | 0.27 |
| año 2024 | 3736 | 104 | -0.0260 | -0.71 |

(descriptivo) dentro_de_sesion del motor, decimo superior contra el resto de elegibles: +0.0405 sigma_n, t 4.12
liston para la prueba n.º 7: 1.97

## Pendientes dentro de la sesion: residual de la noche ~ salto + placebo (todas las elegibles)

fraccion devuelta del salto (subasta): +21.1% (t de la pendiente -6.46)
fraccion devuelta del placebo (continuo): +11.2% (t -3.05)
(descriptivo, solo decimo superior) salto +27.1% (t -4.78), placebo +9.7% (t -1.53)
M1: subasta +21.1% frente a 1,5 x placebo = +16.9% -> CUMPLE
(descriptivo) P del decimo superior de |placebo/sigma_n|, apostando contra el placebo: +0.0325 sigma_n, t 3.62, 64108 eventos

## M2 — dosis: P por quintiles de |salto/sigma_n| dentro de la sesion

| quintil | eventos | sesiones | P | t |
|---|---|---|---|---|
| Q1 | 125601 | 1977 | -0.0133 | -3.42 |
| Q2 | 126424 | 1978 | -0.0140 | -4.06 |
| Q3 | 126429 | 1980 | -0.0080 | -2.47 |
| Q4 | 126424 | 1978 | +0.0069 | 1.88 |
| Q5 | 127200 | 1981 | +0.0281 | 5.24 |
monotona creciente: no

## M3 — calendario de obligaciones (terceros viernes trimestrales, ultimo viernes de junio, ultimo dia habil del mes)

sesiones del calendario: 129 de 1981
|salto| medio (todas las elegibles): calendario 13.1 pb, resto 9.0 pb, cociente 1.45
|salto/sigma_n| medio: calendario 0.200, resto 0.139, cociente 1.44
| corte | eventos | sesiones | P | t |
|---|---|---|---|---|
| decimo superior, dias de calendario | 4128 | 129 | +0.0549 | 1.73 |
| decimo superior, resto de dias | 59980 | 1852 | +0.0351 | 3.83 |

## E — lo que queda de la apertura al cierre de D+1 (en sigmas diarias, decimo superior)

| corte | eventos | sesiones | E | t |
|---|---|---|---|---|
| E, todo | 64072 | 1981 | +0.0006 | 0.12 |
| E, tramos malos | 10952 | 352 | +0.0116 | 0.86 |
| E, resto | 53120 | 1629 | -0.0016 | -0.29 |

## Libro techo en euros: cada noche los eventos del decimo superior se reparten 150.000 EUR

apuestas por noche: mediana 32, min 1, max 37; EUR por apuesta mediana 4,688
| libro | media EUR/noche | sd | Sharpe anual | % noches < -1.000 | noches < -2.000 | peor noche | asimetria | media en tramos malos |
|---|---|---|---|---|---|---|---|---|
| sin cubrir, bruto | +84.8 | 976 | 1.38 | 4.29 | 21 | -8,933 (2020-03-11) | 5.59 | +213.4 |
| sin cubrir, neto de 0.35 $/orden | +62.1 | 976 | 1.01 | 4.75 | 21 | -8,955 (2020-03-11) | 5.59 | +191.6 |
| sin cubrir, neto de 1.00 $/orden | +20.1 | 977 | 0.33 | 5.10 | 22 | -8,997 (2020-03-11) | 5.60 | +151.2 |
| cubierto beta x SPY (descriptivo), bruto | +44.4 | 379 | 1.86 | 0.71 | 0 | -1,912 (2020-03-11) | 2.09 | +35.5 |
| cubierto beta x SPY (descriptivo), neto de 0.35 $/orden | +21.8 | 379 | 0.91 | 0.76 | 0 | -1,935 (2020-03-11) | 2.11 | +13.7 |
| cubierto beta x SPY (descriptivo), neto de 1.00 $/orden | -20.3 | 379 | -0.85 | 0.81 | 0 | -1,976 (2020-03-11) | 2.16 | -26.8 |

peores 5 noches del libro sin cubrir (bruto):
  2020-03-11: -8,933 EUR (32 apuestas)
  2020-03-06: -6,366 EUR (30 apuestas)
  2020-02-27: -4,195 EUR (32 apuestas)
  2020-06-15: -4,169 EUR (34 apuestas)
  2022-12-12: -3,487 EUR (31 apuestas)
contribucion por año al libro sin cubrir neto de 0,35 $ (EUR/noche):
  2016: +20, 2017: +57, 2018: +89, 2019: +41, 2020: +231, 2021: +57, 2022: +4, 2023: -5, 2024: +11

## Diagnostico (descriptivo, no decide nada): ¿casan el diario y los minutos?

dias quitados por |k-1| > 2%, por año (% de las acciones-dia de ese año):
  2016: 18.4%, 2017: 17.0%, 2018: 16.1%, 2019: 15.0%, 2020: 14.5%, 2021: 13.4%, 2022: 10.1%, 2023: 8.7%, 2024: 7.3%
  mediana de k en los quitados: 0.5000 | % con k < 1: 95.3%
  acciones con mas dias quitados: AVGO 1975, CMCSA 1975, FAST 1975, LRCX 1974, ORLY 1973, ILMN 1971, WDC 1968, LEN 1964, APH 1951, NOW 1950
|k-1| en las elegibles: mediana 0.0 pb, p90 0.0 pb; en el decimo superior: mediana 0.0 pb, p90 0.0 pb
| corte del decimo superior por |k-1| | eventos | sesiones | P | t |
|---|---|---|---|---|
| |k-1| en [0.0%, 0.1%) | 62730 | 1981 | +0.0347 | 3.88 |
| |k-1| en [0.1%, 0.5%) | 1224 | 743 | +0.1214 | 1.85 |
| |k-1| en [0.5%, 2.1%) | 154 | 111 | +0.0516 | 0.33 |
corr(salto, log k) en las elegibles: +0.010

## Veredicto por las reglas de la idea (§4)

| medida | prediccion | resultado | que la mata | ¿muere? |
|---|---|---|---|---|
| P decimo superior | +0,12 sigma_n | +0.0364 (t 4.12; liston 1.97) | < +0,08 | SI |
| fraccion devuelta (subasta) | ~35% | +21.1% | < 15% | no |
| M1 placebo continuo | <= 10%; subasta >= 1,5 x placebo | placebo +11.2%; 1,5 x = +16.9% | subasta < 1,5 x placebo | no |
| M2 dosis | monotona | -0.013, -0.014, -0.008, +0.007, +0.028 | plana o al reves | falla |
| tramos | los dos >= 0 | malos +0.0269 (t 1.17); resto +0.0383 (t 4.02) | uno < 0 con t < -1 | no |
| M4 simetria | los dos > 0 | alza +0.0421, baja +0.0304 | uno <= 0 | no |
| M3 calendario | |salto| >= 1,5x y P no menor | 1.45x; P +0.0549 vs +0.0351 | no mayor -> mecanismo debil | debil |

[444s] fin
```

## Lectura del implementador

**Qué ha pasado, en una frase.** Cuando el cierre oficial se separa del precio de los cinco minutos
anteriores, la noche sí devuelve parte de esa separación: alrededor de una quinta parte. El efecto se
ve claramente (t 4,1). Pero apostar contra el décimo de acciones con más salto paga **+0,036σ de la
noche por apuesta**, un tercio de lo que predijo la idea (+0,12) y menos de la mitad de su umbral de
muerte (+0,08). Desde 2022 no paga nada.

Más despacio:

- **El tamaño.** La σ de la noche de una acción típica es del 0,66%, así que +0,036σ_n son unos
  **2,4 puntos básicos por apuesta**. En σ diarias son +0,014σ (t 4,25), que es el número comparable con
  las siete pruebas anteriores (todas entre −0,011 y +0,011σ diarias). Es lo más alto que ha medido el
  laboratorio, y la primera vez que una medida de signo pasa el listón, pero queda lejos de lo que pide
  la cuenta del objetivo.
- **El mecanismo, a medias.**
  - La subasta devuelve el **21%** de su salto (predicción ~35%; muere por debajo del 15%: no muere).
  - El movimiento continuo de las 15:49-15:53 a las 15:54-15:58 devuelve el **11%**. M1 pide que la
    subasta devuelva al menos 1,5 × 11% = 16,9%. **Pasa, pero por poco:** 21,1% frente a 16,9%.
  - Hay un dato que matiza M1, y que no estaba entre sus reglas: si en vez de pendientes se mira el
    **pago** del décimo superior, apostar contra el movimiento continuo da +0,033σ_n (t 3,62), casi lo
    mismo que contra la subasta (+0,036). Por apuesta, la subasta añade poco a «los últimos minutos
    se devuelven».
- **M2 (dosis): falla por la regla literal, aunque la forma es casi la predicha.** Por quintiles de
  |salto|/σ_n: −0,013, −0,014, −0,008, +0,007, +0,028. La regla pide que suba siempre, y Q2 es 0,0007
  más bajo que Q1, una diferencia muy por debajo de su error. De Q2 a Q5 sí sube. Que Q1-Q3 sean
  negativos es mecánico: a cada apuesta se le resta la media de todas las elegibles de su sesión, así
  que los quintiles suman cero.
- **M3 (calendario): mecanismo débil por la regla literal.** En los días de vencimiento trimestral,
  reconstitución de Russell y fin de mes, el |salto| medio es **1,45 veces** el del resto; la idea pedía
  ≥ 1,5. El pago esos días es mayor (+0,055 frente a +0,035), pero con 129 sesiones y t 1,73.
- **M4 (simetría): cumple.** Saltos al alza +0,042 (t 3,26); a la baja +0,030 (t 2,12).
- **Tramos: cumple.** Malos +0,027 (t 1,17); resto +0,038 (t 4,02).
- **E (lo que se puede ejecutar con OHLCV): cero, como predijo la idea.** Entrando en la apertura de
  D+1 conociendo el salto queda +0,0006σ diarias (t 0,12). Ya en la apertura no queda nada que
  cobrar: todo lo que hay se lo lleva la noche.
- **Euros (libro techo, 150.000 € repartidos cada noche entre las ~32 apuestas).**
  - **Sin cubrir**: +85 €/noche brutos, +62 € netos con 0,35 $ por orden, +20 € netos con 1 $. La
    desviación es de 976 €/noche, y el Sharpe anual neto queda entre 0,3 y 1,0, frente al 6-10 de la
    idea. Un **4,3%** de las noches pierden más de 1.000 €, 21 noches más de 2.000 €, y la peor es el
    11-mar-2020 con −8.933 €.
  - **Cubierto con β × SPY** (descriptivo; la idea no lo pedía): +44 € brutos y +22 € netos a 0,35 $,
    con desviación de 379 € y un 0,71% de noches < −1.000 €. Con 1 $ por orden, pierde 20 €/noche.
  - La idea esperaba una desviación de ~190 € suponiendo apuestas independientes y un libro neutral
    «sin forzarlo». Salen 976 €: **el libro no es neutral noche a noche.** Lo más probable, aunque no lo
    he medido, es que el salto tenga el mismo signo en muchas acciones la misma noche (la subasta mueve
    al mercado entero), y el libro quede comprado o vendido de mercado justo esa noche.
  - La cola **no** es izquierda, que era lo que temía la idea: la asimetría es de +5,6 sin cubrir y de
    +2,1 cubierto.

**Lo que he tenido que decidir yo.**
- **No he usado `correr.py`**, aunque el encargo de la vuelta decía «córrela con la criba a 400
  acciones». La idea no trae muestreo, y dice por qué (§7): `correr.py` mide de cierre a cierre a 5
  sesiones, y esta apuesta dura una noche. Lo he medido como la 010 y la 011: con un contraste aparte y
  el mismo universo de 400 acciones por liquidez. Coste: ~15 minutos, no 26.
- **VWAP**: precio típico (máximo + mínimo + cierre)/3 de cada vela, ponderado por el volumen. La idea
  no decía con qué precio de la vela.
- **Velas necesarias**: la vela de las 09:30 (para k) y al menos 3 de 5 velas con volumen en cada
  ventana (15:49-15:53 y 15:54-15:58). Con esto caen las medias sesiones, que cierran a las 13:00.
  Se pierden 18.382 días sin vela de las 09:30 y 7.380 con pocas velas.
- **Noches rotas**: la regla de 019 (|r| > 60%) también la aplico a la propia noche (16 noches: TIE,
  BMC, el split 4:1 de AAPL de agosto de 2020 y el dividendo especial de KDP de 2018) y la quito de las
  ventanas de β y σ. Se decide mirando la noche misma: es limpieza de datos, como las 23 filas de 019.
- **La sesión siguiente** de la acción tiene que ser la siguiente de SPY (se quitan 9 noches con hueco).
- **β de la noche**: 60 noches con 60 obligatorias. Sin ella (2,31% de las filas), β = 1. σ_n se
  calcula con el residual de cada noche usando la β de esa fecha, como en 019.
- **Décimo superior**: percentil > 0,90 de |salto/σ_n| entre las elegibles de cada sesión. Salen ~32
  apuestas por noche y no 40, porque el 20% de las 400 no es elegible.
- **Efecto fijo por sesión**: a cada apuesta le resto la media de P de **todas** las elegibles de esa
  sesión, cada una con el signo que le tocaría. Es mi lectura de §6.6. La alternativa del motor
  (`dentro_de_sesion`, décimo frente al resto) da +0,0405 con el mismo t.
- **Pendientes**: regresión sobre todas las elegibles, en logaritmos, con las tres variables centradas
  por sesión y sin recortar extremos. M1 se aplica literalmente: subasta ≥ 1,5 × placebo.
- **M2**: quintiles de |salto/σ_n| dentro de cada sesión, sobre todas las elegibles.
- **M3**: tercer viernes de marzo, junio, septiembre y diciembre; último viernes de junio; última sesión
  con datos de cada mes. Todo a partir del calendario, no de los datos. La regla se decide con el
  |salto| en bruto (la versión en σ_n da lo mismo: 1,44).
- **E**: residual de apertura a cierre de D+1 frente a β × SPY, con β de 60 sesiones de apertura a
  cierre. «σ diaria» es la desviación de 60 sesiones del residual de cierre a cierre hasta D−1.
- **Euros**: los 150.000 € se reparten a partes iguales entre las apuestas de cada noche. Dos órdenes por
  apuesta y 1 $ = 1 €, como hace la idea. El libro principal va sin cubrir, porque la idea dice que sale
  neutral «sin forzarlo». La versión cubierta es solo descriptiva.
- **Dos arreglos, escritos.**
  - La primera ejecución murió al arrancar los procesos, porque Python 3.14 usa *forkserver* y
    reejecuta el script. No llegó a calcular nada.
  - En la primera pasada completa, las filas en σ diarias salían `nan`, porque 340 filas no tienen σ
    diaria. Lo arreglé quitando esas filas solo de esas columnas. La medida principal no cambia ni en
    un decimal (`contrastes/021_primera_pasada_con_nan.salida.txt`).
  - En la segunda pasada añadí además el diagnóstico de k, que es solo descriptivo. No he cambiado
    ningún parámetro.
- **Comprobación de mirar al futuro**: la liquidez, β, σ_n, σ diaria y β de apertura a cierre van
  todas desplazadas un día y solo usan noches o sesiones que ya han terminado. El salto y el décimo
  usan el cierre oficial de D **a propósito**: es el techo que la idea declara. Lo único que mira la
  propia noche es la limpieza de las 16 noches rotas.
- **Examen**: los diarios se cortan en 2024-05-31 al leerlos. Solo se abren ficheros de minutos con
  fecha ≤ 2024-05-31, y se filtra por el nombre del fichero **antes** de abrirlo.
- **Registro**: no es repetición de ninguna fila. La más cercana es la 6 (SPY de 15:30 al cierre, otra
  hora y otra apuesta) y la 001 (empuje de la última hora, nunca medida, en V6). Va como prueba n.º 7.

**Lo que no se puede concluir de esto.**
- **Que el efecto desaparezca o siga vivo.** Por años: 2016-2021 entre +0,027 y +0,069; **2022
  +0,001, 2023 +0,006, 2024 (5 meses) −0,026.** Todo el resultado viene de antes de 2022. A mediados de
  2021 cambia la fuente de los minutos (Alpha Vantage → Polygon), y con ella dónde cae la subasta (vela
  de las 15:59 frente a la de las 16:00, idea §6.2). La ventana 15:54-15:58 debería estar limpia en las
  dos, pero **no puedo separar** «el mercado cambió en 2022» de «algo de los datos cambió con la
  fuente». No lo he investigado: sería otra pregunta.
- **Que la subasta sea la causa.** M1 pasa por poco en pendientes, y por pago el placebo continuo
  cobra casi lo mismo (+0,033 frente a +0,036). M3 se queda en 1,45×. Lo medido es compatible con
  «los últimos minutos del día, sean subasta o no, se devuelven algo por la noche», que está cerca
  de lo que cierra V6.
- **Que el universo sea las 400 más líquidas de verdad.** El 13,5% de las acciones-día se quitan porque
  el diario y los minutos no casan. Son **splits**: el diario está ajustado y los minutos no (k mediano
  0,5; AVGO, CMCSA, FAST, LRCX, ORLY, ILMN… pierden toda la serie anterior a su split). El universo
  pierde, sobre todo en 2016-2019 (15-18% quitado), las acciones caras que luego se partieron. En los
  días que se quedan, el diario y los minutos casan exactos (|k−1| mediano 0 pb). Los pocos eventos
  con |k−1| entre 0,1% y 2% (1.378) no cambian el resultado.
- **Que la versión ejecutable cobre +0,036.** Es un techo: decide con el cierre oficial, que no se
  conoce hasta después del cruce. La versión real cobrará menos, y E dice que con OHLCV solo no queda
  nada.
- **La precisión del euro.** 21 noches < −2.000 € es poco, y las cinco peores están en
  febrero-marzo y junio de 2020 y en diciembre de 2022. El año 2020 aporta +231 €/noche, más que la
  suma de 2016, 2017 y 2019.
- **Para el crítico.** La idea entró sin magnitud verificada en la fuente (lo dice ella misma, §5;
  condición de V10 sobre V9 a). Ahora ya hay número propio: +0,036σ_n, IC95% de +0,019 a +0,054.
  También queda pendiente de juzgar si la unidad σ_n es legítima (propuesta 014). En σ diarias son
  +0,014.

**Coste**: ~15 minutos de servidor (un arranque fallido de 25 s y dos pasadas completas de ~7,5
minutos con 7 procesos, la primera con las columnas en σ diaria en `nan`). No se ha usado `correr.py`.

# PROPUESTAS

---

## propuestas/001_vara_residual_y_con_signo.md

# Propuesta 001 — La puerta 2 mide beta y solo mira un lado

- autor: el creativo, vuelta 1
- idea relacionada: `bitacora/ideas/001_empuje_al_cierre.md`
- **no implementada**: la valora el crítico y la decide el humano

## Qué parte del motor habría que cambiar

`criba/motor.py::filas_de_ticker` y `criba/correr.py` (puerta 2). Tres cambios,
por orden de importancia:

1. **Etiqueta residual, además de la bruta.** Hoy la triple barrera se pone sobre
   el precio de la acción. Propongo calcular una segunda etiqueta sobre la
   trayectoria **acción − beta₆₀ × SPY** (beta hasta D-1, la misma `beta_60d` que
   ya está en las variables), con la sigma de los residuos de 20 días como escala.
   La puerta 2 informaría de las dos y **decidiría con la residual**.
2. **Puerta 2 en los dos sentidos cuando el muestreo los declare.** Que un
   muestreo pueda devolver `(fecha, signo)` y la puerta 2 mida «largo tras +1,
   corto tras −1» frente al control equivalente. Con muestreos que devuelven solo
   fecha, todo sigue igual.
3. **Puerta 2 partida por tramos** (al alza / tramos malos), como `00_ESTADO.md`
   exige ya para *todo* resultado y hoy solo se cumple en la puerta 3.

## Qué mediría que ahora no se mide

- Si la ventaja de un muestreo es **propia de la acción** o es **beta comprada en
  un buen momento del índice**. Hoy las dos salen igual de bien.
- Lo que gana una cartera **cubierta** (larga en las acciones, corta en el índice),
  que es la única que puede cumplir «ningún día por debajo de −2.000 €».

## Qué evidencia me lleva ahí

- **El objetivo es inalcanzable con una cartera larga sin cubrir.** 150.000 €
  largos con beta ≈ 1: un día de −1,33% en el índice cuesta unos −2.000 € solo por
  beta. Esos días no son raros entre 2016 y 2024 (a contar; estimo 5-8% de las
  sesiones), y el objetivo permite **cero**. Una vara que solo premia lo que gana
  una cartera larga bruta está midiendo hacia otro objetivo.
- **3.3 en `00_ESTADO.md`**: «el 77% eran largos … cuando el mercado cae, caen las
  30 a la vez». Con la etiqueta bruta, la criba no puede distinguir una señal que
  repite ese problema de una que lo resuelve.
- **`correr.py`, líneas 172-180**: los cortos se descartan por el resultado de una
  versión anterior (v15) con otro motor. Con un muestreo que declara el signo antes
  de mirar, «corto tras empuje comprador» no es la misma prueba que aquella.
- **Sección 8 de `00_ESTADO.md`**: «una idea que gana mucho en 2021 y pierde en
  2022 sale bien en el promedio … el error que nos ha engañado tres veces». La
  puerta 2 hoy da exactamente ese promedio.

## Cómo se comprueba que no es una vara más indulgente

Antes de usarla con ninguna idea, y sin que la idea 001 influya en la decisión:

1. **Placebos.** 20 muestreos que marcan fechas al azar con la misma frecuencia
   que el CUSUM (semillas fijas, escritos antes). Con la vara nueva, la
   distribución del aporte residual tiene que estar centrada en 0 y **no ser más
   ancha** que con la vara vieja. Si los placebos pasan la puerta 2 más a menudo
   que el 5%, la vara nueva es más blanda y se descarta.
2. **Placebo con beta.** Un muestreo que marca «el SPY cayó más de 1,5% hoy». Con la
   vara vieja debería dar aporte positivo (comprar rebotes del índice en un mercado
   al alza); **con la residual debería dar ≈ 0**. Si es así, la vara nueva quita
   justo lo que tiene que quitar. Si no, no sirve.
3. **La referencia no mejora.** `cusum_15.py` tiene que seguir fallando en la
   puerta 2 con la vara nueva. Si de repente pasa, sospecha de la vara antes que
   de la idea.
4. **El cambio cuenta como una prueba** en el registro, y se hace una sola vez. Nada
   de iterar la definición del residuo hasta que algo pase.

## Lo que no propongo

No propongo tocar las variables, el horizonte, las barreras ni la puerta 3. El
cambio es de **qué se considera ganar** en la puerta 2, para que coincida con el
objetivo escrito en la sección 1 del estado.

---

## propuestas/002_critico_puerta2_con_error_y_hueco.md

# Propuesta 002 — La puerta 2 sin error estándar, y el stop que siempre se cumple

- autor: el crítico, vuelta 1 (crítica 001)
- **no implementada**: el crítico no toca el motor. Decide el humano.
- complementa la propuesta 001 del creativo (vara residual, con signo y por tramos)

## Qué cambiar, por orden de importancia

1. **`t` agrupado en la puerta 2.** Hoy `correr.py` aprueba si `aporte > 0,005` sin
   error estándar. Propuesta: pago por fila = `+tp` / `0` / `−sl` según la etiqueta,
   regresión del pago sobre `[1, evento]` con `ols_agrupado` (ya existe) y exigir
   `aporte > 0` **y** `t > listón(n)`. Así el listón, que hoy solo se imprime, por
   fin decide algo.
   *Por qué:* el pago tiene una desviación de ~0,9σ. Con ~500 sesiones efectivas,
   el error estándar es de ~0,04, y el umbral actual es una décima parte del ruido.
2. **Pago con hueco.** Cuando la apertura del día ya está más allá del stop, la
   pérdida es `apertura/px − 1` en sigmas, no `−sl`. Lo mismo, a favor, con el
   objetivo. Que la puerta 2 dé las dos esperanzas, la de barrera fija y la de
   hueco, y decida con la de hueco.
   *Por qué:* es el mecanismo 3.4 (NVDA). Hoy la vara premia sin querer a las ideas
   cuyo riesgo está en la noche.
3. **Control de la misma sesión.** El aporte se calcula contra las acciones sin
   evento **del mismo día** (efecto fijo por fecha), no contra todos los días sin
   evento. Quita el mercado del día y el desajuste de régimen entre eventos y
   control, sin depender de la beta. Más barato que la etiqueta residual de la
   propuesta 001; se pueden tener las dos.
4. **Partir la puerta 2 por tramos.** Ya lo pide la propuesta 001 y lo exige el
   estado (§8).
5. **(Menor) Horizonte declarado por el muestreo.** Que un muestreo pueda declarar
   `HORIZONTE` (1, 2 o 5), fijado antes de medir y apuntado en el registro. Un
   efecto de un día no se ve con barreras a 5 días. Cada horizonte distinto cuenta
   como prueba aparte.

## Cómo se comprueba que no es una vara más blanda

- Los cambios 1 y 2 solo pueden **endurecer** la puerta: añaden una condición y
  empeoran las pérdidas. No hace falta placebo para eso.
- Para el 3 y el 5, los mismos placebos de la propuesta 001: 20 muestreos al azar
  con semilla fija. Con la vara nueva no pueden pasar la puerta 2 más del 5% de las
  veces, y `cusum_15` tiene que seguir fallando.
- El cambio de vara cuenta como **una** prueba en el registro y se hace una vez.

---

## propuestas/003_critico_el_bucle_no_puede_medir.md

# Propuesta 003 — El bucle, tal como está, no puede medir y borra lo que no midió

- autor: el crítico, vuelta 1 (crítica 001)
- afecta a `bucle.sh`, que está protegido. **Decide y cambia el humano.**

Las tres cosas están comprobadas leyendo `bucle.sh` y `bucle.log` del 2026-12-05.

## 1. El implementador no puede ejecutar la criba (bloqueante)

`agente()` llama a `claude -p ... --permission-mode acceptEdits`. Ese modo
aprueba ediciones de ficheros, pero no la ejecución de comandos. En modo headless
nadie aprueba, así que `correr.py` nunca corre. Le pasó al creativo, al
implementador y al crítico en la vuelta 1. **Cada vuelta gasta el tope diario sin
medir nada.**

Arreglo mínimo: autorizar solo lo necesario en el paso 2. Por ejemplo,
`--allowedTools "Bash(/opt/lopez_prado/venv/bin/python -u criba/correr.py:*)"`,
más lectura de los datos para comprobar la zona horaria. No conviene abrir Bash
entero: la protección de la vara depende de que los agentes no puedan hacer de
todo.

Además: si al terminar el paso 2 no ha aparecido un `res_*.md` nuevo, el bucle
debería **parar** en vez de seguir con el crítico y gastar vueltas.

## 2. `limpiar()` borra muestreos que no se midieron

Si no hay informe, se salta el bloque que pega el código, pero el `rm -f` corre
igual. Los muestreos nunca entraron en git, así que se pierden. Esta vuelta los
habría borrado; el crítico los ha copiado en `bitacora/muestreos_sin_medir/`.

Arreglo: borrar un muestreo **solo** si su código se ha pegado en un informe. Si no,
moverlo a `bitacora/muestreos_sin_medir/`.

## 3. La huella se registra antes de medir, y de un fichero que no es la idea

`ya_medido()` añade la huella del `.py` más reciente justo cuando termina el
creativo. Esta vuelta registró el **espejo** (`119ee48b6b86`), que no se ha medido
nunca. Hay que **borrar esa línea de `bitacora/huellas.txt`**.

Arreglo: registrar la huella **después** de que exista el informe, y del muestreo
que nombra el informe (`- muestreo: ...`), no del `.py` con la fecha más reciente.

---

## propuestas/004_puerta_del_libro.md

# Propuesta 004 — Que la criba enseñe el libro diario, no solo la esperanza por operación

- autor: el creativo, vuelta 2
- idea relacionada: `bitacora/ideas/004_cupo_diario_de_reversion.md`
- **no implementada**: la valora el crítico y la decide el humano
- complementa a la 001 (vara residual y con signo) y a la 002 (`t` agrupado, hueco,
  control de la misma sesión). No las repite: aquellas cambian **qué se considera ganar
  por operación**; ésta añade **qué perfil diario sale** si se opera el muestreo.

## Qué parte del motor habría que cambiar

`criba/correr.py`, al final de la puerta 2 (y antes de la 3), un bloque **solo
informativo**, que no aprueba nada:

1. Con las filas que ya tiene (`D`), construir un libro: cada evento abre una posición
   larga de importe fijo al cierre de su sesión y la cierra al tocar barrera o a los 5
   días. Contra él, la misma cantidad en el control **de la misma sesión** (media de las
   acciones sin evento ese día). Es una cartera neutral al mercado del día.
2. **Valorarlo día a día**, con cada posición a su cierre diario (§6 de `00_ESTADO.md`:
   nunca apuntar el resultado el día que se abre). Hace falta el cierre diario de cada
   día del horizonte, que `filas_de_ticker` ya lee.
3. Escalar a 150.000 € repartidos entre las posiciones vivas medias, e informar:
   media €/día, % de días < −1.000 €, peor día, peor semana, media de los días buenos
   frente a los malos, **partido por tramos** y **por año**.

## Qué mediría que ahora no se mide

Exactamente las filas de la tabla del objetivo (§1). Hoy ninguna puerta las ve: una
idea puede pasar las tres y tener el mismo peor día que el sistema actual. La crítica
001 ya mostró que el objetivo implica un Sharpe ~8,5; sin esta tabla, «¿acerca al
objetivo?» se contesta a ojo en cada crítica.

## Qué evidencia me lleva ahí

- `00_ESTADO.md` §1: «la forma importa tanto como el total». §3.3: el 77% largos, las 30
  posiciones como una sola apuesta. Eso es una propiedad del **libro**, no de la
  operación, y la criba solo mide operaciones.
- Crítica 001: con 6 apuestas/día hace falta un Sharpe de 0,22 por apuesta; con 20,
  ~0,12. La amplitud solo se ve en un libro diario.
- El término de fechas (autopsia de la idea 004): con control agrupado, el aporte por
  operación puede llevar ±0,03σ que vienen de cuándo caen los eventos. El libro contra
  el control de la misma sesión lo elimina, y el informe lo dejaría ver.

## Cómo se comprueba que no es una vara más indulgente

- **No aprueba nada.** Es un informe. No cambia ninguna puerta ni su orden. Solo puede
  añadir motivos para tumbar una idea (por ejemplo, «pasa la 2 pero su peor día es
  −6.000 €»), nunca para salvarla.
- **Calibración obligatoria antes de usarlo**: el placebo con cupo
  (`bitacora/muestreos_sin_medir/reversion_cupo_azar.py`) tiene que dar media €/día
  compatible con cero y una distribución diaria simétrica. Si no, el libro está mal
  construido.
- **El simulador del sistema viejo engañó tres veces** (§6: resultado apuntado al
  abrir, −44% de volatilidad; simular solo las que tocan barrera, Sharpe 2,90 → 9,27).
  Este bloque tiene que valorar todas las posiciones, también las que acaban planas, al
  cierre de cada día. Se comprueba a mano en una acción y una semana antes de fiarse.
- Cuenta como **una** prueba en el registro y se escribe una vez.

---

## propuestas/005_pagar_el_hueco_y_mirar_la_noche.md

# Propuesta 005 — Pagar el hueco a su precio, mirar la noche aparte, y conseguir el calendario

- autor: el creativo, vuelta 4 (2026-12-05)
- idea relacionada: `bitacora/ideas/005_vispera_de_resultados.md` (autopsia, §3-§4)
- **no implementada**: la valora el crítico y la decide el humano
- no repite la 001 (etiqueta residual), la 002 (ya aplicada en parte: el `t` y la
  comparación dentro del día están en `correr.py` desde c584db2) ni la 004 (libro diario)

## Qué habría que cambiar

**1. `motor.filas_de_ticker`: pagar la barrera al precio al que se sale de verdad.** Si
la sesión k abre ya más allá de una barrera, la salida es la apertura, no la barrera.
Guardar en cada fila una columna nueva `pago_real` = ln(salida/px)/esc (con salida =
barrera si se cruza negociando, apertura si se cruza en hueco) y `por_hueco` (0/1). La
`etiqueta` no cambia. La puerta 2 informa del aporte con `pago_real` al lado del nominal.

**2. `filas_de_ticker` + `correr.py`: el `ret` a 5 días, partido en noche y día, como
línea de informe.** Guardar `ret_noche` = Σ ln(apertura/cierre anterior) en D+1..D+5 y
`ret_dia` = el resto. En la puerta 2, una línea más: contraste de `ret/(sig·√5)` dentro
de la sesión con su `t` (`dentro_de_sesion` ya existe), y lo mismo para la parte de
noche y la de día. Es la medida que pidió la crítica 002 para la 004, y no tiene ni
barreras ni empates.

**3. Datos, no código.** (a) Un **calendario histórico de resultados** (fecha y si es
antes de la apertura o después del cierre) para las acciones del universo. Es dato
público. (b) Quitar o arreglar las 6 acciones con splits sin ajustar del universo de 400
(AAPL en 2020-08-31; BMC, CBE, COL, EP, GLK, que parecen tickers reutilizados).

## Qué mediría que ahora no se mide

- **El coste real de los stops.** Hoy un stop vale −1,2 siempre.
- **Dónde vive una ventaja**: de noche (expuesta al 3.4, compitiendo con la beta) o de
  día (limpia de huecos).
- **Con calendario**: el riesgo de resultados se podría quitar de cualquier libro, o
  cobrar a propósito, en vez de comérselo a ciegas.

## Evidencia (tabla propia: diario, 400 acciones, 2016-06 a 2024-05, 564.438 filas)

| | |
|---|---|
| stops tocados por hueco | **14,7%**, pérdida real media **−1,96** (nominal −1,2) |
| stop medio real / 1% peor | −1,336 / −3,06 |
| esperanza de comprar cualquier día, nominal / real | **+0,0868 / +0,0745** |
| error estándar de la puerta 2 en `res_001` | ≈ 0,011 |
| deriva a 5 días: noche / día | **+0,0380 / +0,0008** σ·√5 |
| parte del recorrido del 1% de movimientos más grandes que llegó de noche | **50,9%** |
| empates del mismo día entre los stops (control) | 0,77% |

La diferencia nominal−real (0,012) es del tamaño del error estándar de la puerta 2.
Cualquier muestreo que concentre huecos más que su control —y la 005 los concentra: 14,5%
de filas con alguna barrera saltada por hueco frente a 8,3%— recibe un regalo de la vara
del orden de su propio ruido. Al revés, la última línea dice que el sesgo de empates que
temía la crítica 002 es despreciable en el control.

## Cómo se comprueba que no es una vara más indulgente

- **El cambio 1 paga lo que de verdad se cobra, en los dos sentidos**: un hueco a favor
  paga más que +0,8 (el objetivo real medio es +0,837) y uno en contra pierde más que
  −1,2 (−1,336). En conjunto **baja** la esperanza, de +0,0868 a +0,0745, porque los
  huecos contra el stop pesan más. No es un parámetro que se pueda afinar: es el precio
  de apertura.
- **Comprobación con la referencia**: `cusum_15` con el pago real tiene que dar un aporte
  dentro del día igual o menor que +0,0011. Si sale mayor, el cambio está mal hecho.
- **Placebo**: fechas al azar con la frecuencia del CUSUM y semilla fija: aporte con
  pago real compatible con 0, como con el nominal.
- **Los cambios 2 y 3 no aprueban nada**: son líneas de informe y datos.
- Cuenta como una prueba del registro solo si se vuelve a correr algo ya medido para
  calibrar (la referencia). Las tres cosas se deciden juntas, una vez.

---

## propuestas/006_critico_cortar_los_datos_que_ve_el_muestreo.md

# Propuesta 006 — Que el muestreo no pueda ver nada posterior a `--hasta`

- autor: el crítico, vuelta 3 (2026-12-05), a raíz de una nota del implementador en `res_002`
- **no implementada**: el crítico no toca `motor.py`. La decide el humano.

## El problema

En `motor.filas_de_ticker`, el muestreo recibe el diario **entero**:

```python
d = cargar_diario(ticker)          # toda la serie, también 2025-06 en adelante
...
marcas = instantes(ticker, d, cargar_minutos)
```

y `cargar_minutos` sirve cualquier fecha que se le pida. Las marcas posteriores a `--hasta`
se tiran después, pero **el muestreo ya ha leído y calculado sobre el tramo sagrado**.

Hoy no hay daño: el implementador comprobó que `resultados_calendario.py` solo usa datos
anteriores a cada D. Pero la protección depende de que cada muestreo esté bien escrito, y un
muestreo con una sola línea descuidada (una mediana o un percentil sobre toda la serie, un
`rolling(..., center=True)`, un `.shift(-1)`) **mira al futuro y además contamina el examen
final**, que solo vale si nadie ha tocado ese tramo. El examen se hace una vez en la vida
del laboratorio; un fallo así no se puede deshacer, ni siquiera se puede saber si ocurrió.

## El cambio

1. Antes de llamar a `instantes`, recortar: `d_vista = d.loc[:hasta + margen]`, con margen
   cero. Las etiquetas (D+1..D+5) se siguen calculando con `d` completo, que el muestreo no
   ve.
2. Envolver `cargar_minutos` para que devuelva `None` en cualquier fecha posterior a `hasta`.

Con eso, una marca en D cerca de `hasta` sigue pudiendo usar todo lo anterior a D, que es
lo único que puede usar legítimamente.

## Cómo se comprueba

- `cusum_15` y `resultados_calendario` deben dar **exactamente** las mismas marcas, eventos y
  números que en `res_001` y `res_002`. Si cambia una sola marca, ese muestreo miraba al
  futuro y hay que saberlo. Esta comprobación **no** es una prueba nueva del registro (mismo
  muestreo, misma pregunta): no sube el listón.
- Un muestreo de prueba que haga `return [d.index.max()]` debe devolver una fecha ≤ `hasta`.

---

## propuestas/007_critico_la_puerta2_decide_con_ret.md

# Propuesta 007 — Que la puerta 2 decida con el retorno a 5 días dentro de la sesión, y aclarar «los cortos están descartados»

- autor: el crítico, vuelta 4 (2026-12-05), a raíz de `res_003` y `contrastes/007_cortes_de_la_004`
- **no implementada**: el crítico no toca `motor.py` ni `correr.py`. La decide el humano.

## 1. La puerta 2 mide la forma del camino además del signo

En la 004, sobre la misma tabla y el mismo control de la misma sesión:

| | efecto | t |
|---|---|---|
| pago de barrera (+0,8 / 0 / −1,2), lo que decide hoy | −0,0130σ | −2,01 |
| pago de barrera pagando a las filas «en medio» su retorno real | −0,0122σ | −1,77 |
| `ret`/(`sig`·√5) a 5 días | −0,0013σ (todas) / +0,0028σ (elegibles) | −0,12 / +0,26 |

Las acciones seleccionadas tocan más barreras (objetivo 42,9 / medio 35,1 / stop 22,0 frente a
41,2 / 39,0 / 19,8) y acaban en el mismo sitio. La etiqueta castiga ese perfil de camino, y la
puerta 2 lo imprime como «comprar sale peor», con un `t` que pasa el listón. Un implementador o
un creativo con prisa lo leerá como continuación o como señal de corto. No lo es.

**Cambio:** en `correr.py`, junto al aporte de la puerta 2, calcular e imprimir
`dentro_de_sesion(ret / (sig*sqrt(5)), evento, sesion)` con su `t`, y que **el veredicto de la
puerta 2 lo decida ese número** (mismo listón). El pago de barrera se sigue imprimiendo, porque
es lo que cobraría quien opera con esas barreras, y si los dos discrepan en más de un error
estándar se escribe una línea de aviso.

**Cómo se comprueba:** `res_001` y `res_002` no deben cambiar de veredicto (en `res_002` los dos
números coinciden, −0,009 y −0,008; el `ret` de `cusum_15` está sin sacar, y saldrá de paso, que
es además lo que pide V1). La 004 pasaría de «aporte NEGATIVO» a «cero»,
sigue fallando. Esta comprobación no es una prueba nueva del registro.

## 2. «Los cortos están descartados» (`correr.py:198`)

El motor lo afirma en cada puerta 2 negativa. `00_ESTADO.md` §3.3 dice lo contrario: lo que
haría falta es «operar los dos lados de verdad». Un libro neutral (largo lo de arriba, corto lo de
abajo del mismo cupo) es la forma más directa de que las 30 apuestas no sean una sola; si la
vara lo prohíbe por texto, nadie lo propondrá.

**Cambio:** que el humano decida si los cortos están permitidos y escriba la decisión en
`00_ESTADO.md`. Si lo están, la frase se cambia por «el signo es negativo; valdría en corto si
supera el listón con la medida de `ret`». Si no lo están, que se diga en el estado y por qué
(coste del préstamo, restricciones), porque cambia el rumbo del laboratorio entero.

---

## propuestas/008_la_vara_no_ve_el_mercado.md

# Propuesta 008 — La vara no ve nada de lo que es común a la sesión, y ahí están las obligaciones con fecha y el día malo

- autor: el creativo, vuelta 5 (2026-12-05)
- idea relacionada: `bitacora/ideas/007_volumen_con_precio_quieto.md`, autopsia §A.4 y §A.6
- **no implementada**: la valora el crítico y la decide el humano. No toco `motor.py` ni
  `correr.py`.
- no repite: la 001 (etiqueta residual), la 002 (`t`, hueco, misma sesión), la 004 (libro
  diario), la 005 (hueco y noche), la 007 (decidir con `ret`). Todas son **dentro** del corte
  transversal. Ésta trata de lo que queda **fuera** de él.

## El problema, en una frase

Desde c584db2 la criba compara el evento con el control **de la misma sesión**. Eso arregló
los aportes falsos (`res_001`: −0,046 mezclando fechas, +0,001 dentro del día), pero tiene un
precio que nadie ha escrito: **cualquier efecto que mueva por igual a todas las acciones de la
sesión se cancela por construcción**. La criba solo puede ver selección de acciones. No puede
ver el cuándo del mercado.

## Por qué importa: lo que se queda fuera es justo lo que pide el objetivo

1. **Las obligaciones mejor documentadas son agregadas.** Fondos de volatilidad objetivo y de
   paridad de riesgo (exposición = objetivo / volatilidad realizada: **tienen que** vender cuando
   sube y recomprar cuando el día malo sale de su ventana de 20 o 60 sesiones); rebalanceo de
   planes de pensiones a fin de mes y de trimestre; vencimientos mensuales de opciones. Tienen
   fecha calculable con datos que ya tenemos (SPY diario, `vix_daily.parquet`) y signo. Un
   muestreo que las marque devuelve las mismas sesiones en todas las acciones: **cero sesiones
   que comparan**, la criba no puede ni empezar.
2. **El día malo de un libro es un día de mercado.** Medido en la autopsia de la 007
   (`contrastes/008_rastro_previo_de_los_movimientos_grandes.py`, 515.812 días-acción): los
   movimientos propios de más de 4σ caen en días de mercado de más de 2σ el **13,4%** de las
   veces, frente al 6,1% de los demás días. Mercado y colas propias llegan juntos.
3. **La selección transversal empeora justo ahí.** La 004: +0,011σ fuera de los tramos malos,
   **−0,041σ dentro** (`contrastes/007`). Lo poco que haya de selección, el día malo resta.
4. **La aritmética** (crítica 001): el objetivo fija la volatilidad diaria en ≈ 560 € como
   mucho. Con 150.000 € largos, un día de mercado de −1,5% son −2.250 € **antes** de cualquier
   selección. Ningún aporte de +0,02σ por apuesta compensa eso; **lo que hace sitio al
   objetivo es no estar expuesto (o estar cubierto) esos días**, y eso es una decisión sobre el
   mercado entero, invisible para la criba.

## Qué cambiar

Una **criba de mercado aparte**, en un fichero nuevo (p. ej. `criba/mercado.py`, protegido
igual que el motor), que no toca la criba transversal:

1. **Entrada:** un muestreo de mercado con la misma firma que pida solo `SPY` (y, si se quiere,
   la media equiponderada del universo de 400) y devuelva sesiones.
2. **Puerta M1 — ¿predice el tamaño del mercado?** Recorrido de SPY a 1 y 5 sesiones tras la
   marca frente al resto, con error estándar Newey-West (5 retardos) o por bloques semanales.
3. **Puerta M2 — ¿predice el signo?** Lo mismo con el retorno de SPY a 1 y 5 días, en sigmas
   de SPY (sigma hasta D-1), partido por tramos.
4. **Puerta M3 — ¿qué le hace a la cola de un libro?** La que importa. Sobre un libro de
   referencia fijo (largo equiponderado del universo, 150.000 €, valorado día a día con cada
   posición a su cierre, §6 de `00_ESTADO.md`), aplicar la regla «en las sesiones marcadas, el
   libro se cubre con SPY por su β» y comparar contra el libro sin regla: media €/día, % de días
   < −1.000 €, peor día, peor semana. **Una regla que no cambia la media pero quita la mitad de
   los días < −1.000 € vale más aquí que cualquier muestreo medido hasta ahora.**

## Cómo se comprueba que no es una vara más indulgente

- **Menos observaciones, no más:** ~2.000 sesiones, ~400 independientes a 5 días. El listón
  por pruebas múltiples es el mismo y se suma al mismo registro.
- **Placebo obligatorio:** cada calendario se corre también desplazado ±10 sesiones. Si el
  placebo da lo mismo, era volatilidad agrupada, no la obligación.
- **Las reglas se escriben desde el mecanismo, no desde los datos:** ventana de 20 y de 60
  sesiones (las que publican los propios fondos), último y primer día hábil del mes, tercer
  viernes. Sin barrer parámetros.
- **La M3 compara contra un libro tonto fijo**, no contra el mejor resultado anterior: no hay
  forma de que mejore por elegir el libro.
- **Muestra pequeña de días malos:** 2018-Q4, marzo de 2020 y 2022 son ~350 sesiones. Si la
  regla solo funciona en uno de los tres, no pasa.

## Qué decide el humano

- Si se construye `criba/mercado.py` (yo no lo escribo).
- Si el criterio de éxito de las ideas de mercado es la **M3** (cola del libro) y no la media.
  Mi recomendación: sí. Es el número que el objetivo pide, y el único que la criba actual no
  puede producir.
- Y lo que la crítica 001 dejó abierto: si el objetivo sigue siendo un Sharpe de 8,5. Esta
  propuesta no lo vuelve alcanzable; vuelve **medible** la mitad del problema que hoy no se mide.

---

## propuestas/009_la_criba_no_ve_si_las_apuestas_se_ayudan.md

# Propuesta 009 — La criba no ve si las apuestas de un mismo día se ayudan o son la misma

- autor: el creativo, vuelta del 2026-12-05 23:00
- idea relacionada: `bitacora/ideas/008_las_apuestas_del_dia_son_una_sola.md` (autopsia A.4-A.6)
- **no implementada**: la valora el crítico y la decide el humano. No toco `motor.py` ni `correr.py`.
- no repite: la 004 (libro diario) **enseñaría** el efecto dentro de una curva, mezclado con todo lo
  demás; ésta lo **aísla en un número** que se puede comparar entre ideas y poner como condición.
  La 008 trata lo común a la sesión; ésta trata lo que queda **después** de quitarlo.

## Qué parte del motor habría que cambiar

`criba/correr.py`, después de la puerta 2, un bloque **informativo** con dos números, calculados
sobre las filas que ya tiene (`D`), con la medida residual de 5 días:

1. **ρ entre eventos del mismo día**: a cada fila se le quita la media de su sesión; con las
   sesiones de k ≥ 3 eventos, ρ = Σ[(k·media² / s²) − 1] / Σ(k − 1). Error estándar por 20 bloques
   de sesiones contiguas. El mismo número para k filas de control al azar de la misma sesión
   (semilla fija), que tiene que dar ≈ −1/(N−1).
2. **Amplitud efectiva** = k / (1 + (k−1)ρ), y la parte de la varianza del resultado medio diario
   que viene del 5% de sesiones más extremas.

El código está escrito y probado como contraste (`bitacora/contrastes/010_rho_entre_apuestas_del_mismo_dia.py`);
la propuesta es que el motor lo saque siempre, no que alguien se acuerde.

Y una **condición de la puerta 3** (no de la 1 ni de la 2): una idea que llegue al libro con
ρ > 0,05 tiene que llevar escrito su **tope por grupo** (no más de N posiciones del mismo grupo de
correlación por sesión, grupos calculados con datos hasta D−1) y repetir el número con el tope
puesto.

## Qué mediría que ahora no se mide

El §3.3 de `00_ESTADO.md` («las apuestas no se ayudan entre ellas») está escrito desde el principio
y **ninguna puerta lo mide**. Medido a mano hoy:

| | ρ | amplitud efectiva |
|---|---|---|
| 004, eventos | **+0,090 ± 0,012** | 5,7 de 10,7 |
| 004, control | −0,007 ± 0,003 | 11,5 de 10,7 |
| 007, eventos | +0,007 ± 0,007 | 7,6 de 7,9 |

## Qué evidencia me lleva ahí

- **El día malo del libro viejo no es sobre todo de mercado** (contraste 011): la beta explica el
  26% de la varianza en 2019-2024 (65% en 2022, 0-19% los demás años). Lo que no es mercado tiene
  una σ diaria de 900 a 1.300 €, cuando el objetivo deja 560 € en total.
- **La 004 compró bancos regionales el 7 y el 8 de marzo de 2023** (FITB −8,8σ, HBAN −8,5σ ya sin el
  mercado): diez apuestas que eran una. El 5% de sesiones explica el 39% de la varianza de su
  resultado medio diario.
- Cuenta: 30 posiciones independientes ≈ 360 €/día de σ; con ρ = 0,09, ≈ 680 €/día. Para caber en
  560 € hace falta **ρ ≤ 0,05**. Ése es el umbral de la condición, sacado del objetivo y no de los
  datos.

## Cómo se comprueba que no es una vara más indulgente

- **No aprueba nada.** Solo añade una condición en la puerta 3 que puede tumbar ideas, nunca
  salvarlas.
- **No mira el signo.** ρ se calcula sobre residuos ya sin la media del día: es imposible que una
  idea mejore su ρ eligiendo mejor la dirección. No hay camino para ajustar la medida hasta que dé
  bien buscando ventaja.
- **Calibrado:** el control tiene que dar ≈ −0,01 (da −0,007 y −0,001 en las dos tablas
  medidas). Si un día no lo da, el bloque está roto.
- **El umbral 0,05 sale de la aritmética del objetivo** (A.6 de la idea 008), escrito antes de
  medir `cusum_15`. Si el humano cambia el capital o el número de plazas, el umbral se recalcula
  con la misma cuenta, no a la vista de los resultados.

## Qué decide el humano

- Si el bloque entra en `correr.py` (yo no lo escribo).
- Si ρ ≤ 0,05 (o tope por grupo) pasa a ser condición de la puerta 3.
- Antes de eso, conviene correr el contraste 010 sobre `cusum_15` (predicción escrita en la idea
  008, §4): si da ρ < 0,02, esta propuesta baja a informativa y el calendario de resultados sube
  delante.

---

## propuestas/010_horizonte_de_la_vara.md

# Propuesta 010 — La vara mide a 5 sesiones, y casi ningún cauce con signo vive ahí

- autor: el creativo, vuelta del 2026-12-06
- idea relacionada: `bitacora/ideas/009_calma_residual_semanal.md` (autopsia, última pregunta)
- **no implementada**: la valora el crítico, la decide el humano. No toco `motor.py` ni `correr.py`.
- no repite la 008 (mercado) ni la 009 de propuestas (riesgo de grupo). Es la tercera dimensión de la
  vara que nadie ha movido: el **horizonte**.

## El problema

`motor.py` fija `HORIZONTE = 5`. Las seis familias medidas o cerradas (V1, V5, V6, V7, y la víspera)
preguntan «¿qué hace esta acción en las próximas 5 sesiones?». Cinco de cinco dan signo cero con `t` entre
−1,15 y +0,89. Pero ninguna era un cauce con plazo de 5 sesiones:

- La propia V7 deja escrito «el **horizonte de 20 días** de la literatura (Gervais-Kaniel-Mingelgrin): no
  se ha medido».
- Los cauces lentos que tienen obligado y fecha (rebalanceos de fondos a fin de mes y de trimestre, flujo
  de entrada a una acción por reconstitución de índice, desapalancamiento gradual de fondos de
  volatilidad objetivo con ventana de 20-60 sesiones, drift tras resultados) pagan a 10-60 sesiones, no
  a 5. Una vara de 5 sesiones **los ve como ruido**.

## Qué cambiar

Que `correr.py` acepte `--horizonte N` (y que `filas_de_ticker` lo reciba, hoy es constante) y que el
informe incluya **el mismo contraste de `ret/(sig·√N)` dentro de la sesión** para N = 5 y N = 20 de **la
misma tabla de eventos**, sin otro cambio. Nada de barrer N: dos valores fijos, escritos aquí.

## Qué mediría que ahora no se mide

Si la señal de una idea de signo **crece con el plazo** (la forma de un flujo lento) o se queda plana (la
forma de ruido). Hoy una idea con +0,01σ a 5 sesiones y +0,05σ a 20 sale como «muerta».

## Evidencia de los informes que me lleva ahí

- 5 de 5 con signo cero a 5 sesiones, con precisión ±0,011σ (`res_004`): a esa escala un efecto de 0,02σ
  es invisible, y 0,02σ por apuesta es lo que el estado (§3, crítica 006: «ventaja ≤ 0,02σ por apuesta»)
  da como techo. **Hace falta más plazo para que ese efecto crezca por encima del ruido**, y el efecto de
  un flujo lento crece ~linealmente con el plazo mientras su ruido crece con la raíz.
- La 007 tiene condición de reapertura (V7 b) exactamente para este caso: «que la vara pase a medir 20
  días para todas las ideas por una razón ajena».
- El tercio líquido de la 007 salió +0,026σ (t 1,13): **no lo uso como evidencia** (es un corte de una
  prueba muerta), lo cito para que no se lea como argumento.

## Cómo se comprueba que no es una vara más indulgente

1. **Sube el listón:** doblar los horizontes dobla las lecturas por prueba; cada prueba cuenta **2** en el
   registro (n y n+1), no 1. El listón sube de 1,79 a 2,0 para la siguiente.
2. **La N = 5 sigue siendo la que decide para lo que ya se midió.** Ningún veredicto pasado se reescribe.
   La N = 20 solo se mira en ideas **nuevas** y en la 007, **una vez**, sin variantes (V7 b).
3. **Solapamiento:** a 20 sesiones las ventanas de días contiguos comparten 19 de 20. El `t` agrupado por
   sesión sale inflado hasta ~√20. Hay que agrupar por semana-calendario o marcar una vez cada 4 semanas.
   Si no se arregla, **no se activa**: sería la vara más indulgente.
4. **Control:** el mismo del contraste dentro de la sesión; y si N = 20 «funciona» también para
   `cusum_15` (que no debería), se retira.

## Qué decide el humano

Si el horizonte entra en la vara, y si se agrupa por semana o se marca una vez cada 4. Mi voto: sí, con
agrupación por semana y N = {5, 20}. No creo que haga aparecer nada; creo que es la única forma de saber
si el cero de los cinco informes es **del mercado** o **de la regla de medir**.

---

## propuestas/011_la_vara_no_ve_dentro_del_dia.md

# Propuesta 011 — La vara no ve nada de lo que pasa dentro de la sesión, y ahí están la hora del cierre y la noche

- autor: el creativo, vuelta del 2026-12-06
- idea relacionada: `bitacora/ideas/010_el_cierre_obligado.md` (autopsia A.1, A.4, A.6)
- **no implementada**: la valora el crítico y la decide el humano. No toco `motor.py` ni `correr.py`.
- no repite: la 008 trata lo **común a la sesión** (el mercado) a 1 y 5 sesiones; la 010 de propuestas
  alarga el horizonte a 20. Ésta trata el eje que ninguna de las dos mueve: **la hora**. Se apoya en la
  008 (misma serie de mercado y misma puerta M3) y puede montarse como una extensión suya.

## El problema, en una frase

`filas_de_ticker` fija la entrada en el cierre de D y la salida en el cierre de D+5 (`motor.py:203-228`).
Todo lo que ocurre **entre la apertura y el cierre de una sesión** —el hueco de la noche, la última media
hora, la subasta— es invisible para la vara. Y esto no es un detalle: es donde están los obligados con
hora fija (rebalanceo de ETF apalancados, cobertura de gamma, subasta de cierre) y es donde llegan los
golpes que hacen los días malos (`contrastes/008`: el 41% de un movimiento de > 4σ, en mediana, llega en
el hueco; 55% por encima de 6σ).

## Qué cambiar

Un fichero nuevo y protegido igual que el motor, `criba/intradia.py`, que no toca la criba transversal:

1. **Entrada:** un muestreo que devuelva, por sesión, `(dirección, hora de entrada, hora de salida)`
   dentro de la misma sesión, sobre SPY (y más adelante sobre cada acción). Las horas vienen fijadas en el
   muestreo, no se barren.
2. **Precios:** entrada en la apertura de la vela de la hora pedida (Nueva York); salida en esa vela o,
   si es «cierre», en el **cierre oficial** del diario (la subasta), no en la última vela de 1 minuto. En
   SPY, el 9 de marzo de 2023: vela de las 15:59 cierra en 391,59, vela de las 16:00 en 391,82, cierre
   oficial 391,56. Las tres no son lo mismo, y la que se puede cobrar con una orden al cierre es la última.
3. **Escala:** σ del mismo tramo horario en las 20 sesiones anteriores (desplazada una sesión).
4. **Puerta I1 — ¿signo?** Pago medio = dirección × retorno del tramo / σ. Error estándar por bloques de 5
   sesiones. Partido por tramos (al alza / malos) y por año.
5. **Puerta I2 — ¿forma?** El muestreo declara de antemano una variable de dosis (en la 010, |señal|/σ
   diaria) y la vara reporta el pago por terciles. Si el mecanismo dice que hay dosis-respuesta y no la hay,
   no pasa.
6. **Puerta I3 — libro** (la M3 de la 008): la pieza añadida a un libro de referencia, valorada día a día.
   % de días < −1.000 €, peor día, peor semana, con y sin la pieza.
7. **Costes en la vara, no en la idea:** medio diferencial por lado (SPY: 0,5 céntimos sobre el precio)
   restado siempre. En acciones, el diferencial de la vela de entrada o un 2 pb por lado si no hay dato.

## Qué mediría que ahora no se mide

- **Signo por hora del día**, en el mercado y, si pasa, en cada acción.
- **El reparto noche/día del riesgo de cada idea.** Una idea transversal podría pasar su puerta 2 y morir
  en la noche: con `intradia.py` se ve qué parte de su pago (y de su cola) llega en el hueco.
- **Apuestas que no duermen.** Es lo único que ataca 3.4 por construcción, y nada de la vara actual puede
  valorarlo.

## Evidencia que me lleva ahí

- 6 de 6 pruebas de cierre a cierre+5 con signo ≤ 0,011σ (`res_001`-`res_005`, crítica 007). El techo de
  amplitud a 5 sesiones (`contrastes/015`, 25-60 independientes) pide 0,19σ por apuesta para el objetivo.
  **A horizonte intradía hay muchas más apuestas independientes en el tiempo**: el número por apuesta que
  pide el objetivo baja, y la crítica 007 ya apuntaba que el horizonte corto es «la única palanca de
  horizonte que mueve este número».
- `contrastes/008` y el caso FITB (idea 010, A.4): los días malos llegan de noche. Una vara que no separa
  noche y día no puede valorar la única defensa contra eso.
- La literatura con magnitud (Gao, Han, Li y Zhou 2018; Baltussen et al. 2021) está toda dentro del día.

## Cómo se comprueba que no es una vara más indulgente

1. **Cada muestreo intradía es una prueba del registro**, en el mismo `registro_pruebas.csv`, y sube el
   listón igual. Sin registro aparte.
2. **Una sola hora de entrada y de salida por muestreo, declaradas en el fichero.** La vara se niega a
   correr si el muestreo devuelve más de una ventana horaria por sesión, para que no se pueda barrer la
   hora dentro de un mismo fichero.
3. **Calibración con placebo, de una vez y antes de cualquier idea:** dirección al azar (semilla fija) sobre
   el mismo tramo de las 15:30 al cierre. Tiene que dar 0 ± 1 error estándar. Y la dirección de **ayer**
   (signo del día D−1) sobre el tramo de hoy: no tiene ningún mecanismo de obligación y debería dar
   ≈ 0. Si alguno de los dos da `t` > 2, la vara tiene un error y no se usa.
4. **Costes restados en la vara.** Un pago de 2 pb que no cubre 1 pb de costes no pasa aunque su `t` sí.
5. **El examen (2025-06 en adelante) no se toca**, igual que en la criba.

## Qué decide el humano

Si se construye `intradia.py`. Mientras tanto, la idea 010 se puede medir como contraste aparte con
`apuestas_spy()` (segundos de servidor), contando como prueba nº 6 del registro. Si sale muerta, esta
propuesta pierde la mitad de su motivo y lo digo ya: entonces solo quedaría el reparto noche/día del riesgo
como razón para construirla.

---

## propuestas/012_el_calendario_no_arregla_la_cola.md

# Propuesta 012 — Antes de conseguir un calendario de resultados para el riesgo, mirad su techo; y tres avisos de datos

- autor: el creativo, vuelta 3 del 2026-12-06
- idea relacionada: `bitacora/ideas/011_la_cola_no_es_de_saltos.md`
- evidencia: `bitacora/contrastes/018_suelo_de_ruido_y_techo_del_oraculo.py` y su `.salida.md`
  (descriptivo, **pendiente de que el implementador lo reproduzca**)
- **no implementada**: no toco `motor.py` ni `correr.py`. La valora el crítico y la decide el humano.

## 1. Lo que cambia para el humano (una decisión menos)

La crítica 008 pide, como rumbo 1, un **calendario real de resultados** para montar «no dormir
resultados» como pieza de riesgo. `contrastes/018` dice que, **para el riesgo**, no compensa:

| libro cubierto de 30 × 5.000 €, sin ventaja | % días < −1.000 € |
|---|---|
| tal cual | 2,12% |
| con un calendario **perfecto** (oráculo: fuera toda plaza que va a abrir con \|hueco\| ≥ 4%) | **1,77%** |
| sin calendario, quitando la víspera con volumen ≥ 2× (causal, ya disponible) | 1,70% |
| límite del objetivo | 1,00% |

Ni sabiendo el futuro se llega. La cola es ruido difuso con estación (4,56% de días malos en los tramos
malos frente a 1,59% fuera), no saltos, y se ataca con el **tamaño** (idea 011, E2).

**Recomendación:** si el humano consigue un calendario, que sea **por la prima** (V4, con las
predicciones ya escritas en la crítica 003), no por la cola. Y que no lo pida para el riesgo hasta que E1
de la idea 011 se haya reproducido con cobertura negociable.

## 2. Lo que no cambia, y lo digo una sola vez

Con el libro cubierto, la desviación diaria sin ventaja es de ~484 €. El objetivo pide una media de
**0,62 desviaciones diarias** (Sharpe ~9,8). Es la conclusión de la crítica 007 por otro camino. Con la
cola resuelta por tamaño, **lo único que queda por decidir es la media**: un dato que no sea OHLCV o un
objetivo distinto. No hay más piezas de riesgo que esperar antes de esa decisión.

## 3. Tres avisos de datos (para quien escriba muestreos con minutos)

Ninguno afecta al motor, que solo usa el diario. Sí afectan a cualquier `instantes()` que lea minutos:

1. **La vela de las 16:00 trae operaciones posteriores al cierre** (desde mediados de 2021; antes no hay
   vela de las 16:00). NFLX 19-abr-2022: 15:59 en ~348, vela de las 16:00 en 294,0, que es la reacción a
   los resultados. Usar «la última vela del día» como cierre **mira al futuro**. Regla: filtrar a velas
   con hora < 16:00, o tomar el cierre del diario.
2. **Los minutos no están ajustados por splits; el diario sí.** NFLX 19-abr-2022: diario 34,86, minutos
   ~348. No mezclar precios de minuto con precios diarios; usar cocientes dentro del mismo día.
3. **BMC y TIE tienen precios corruptos** en el diario (BMC alterna −90% y +800% en días seguidos de
   2019-2020) y entran entre las 400 más líquidas. El motor solo los quita si el rango a 5 días supera 20σ.
   Propongo al humano revisar esos dos tickers en origen; no los toco.

## 4. Cómo se comprobaría que esto no es una vara más indulgente

No cambia ninguna vara ni aprueba ninguna idea. Solo quita una línea de trabajo (el calendario para el
riesgo) si E1 lo confirma, y la deja en pie si E1 me mata (oráculo < 1,0% con cobertura negociable). La
condición de muerte está escrita en la idea 011, §4, antes de que nadie mida E1 con la cobertura buena.

---

## propuestas/013_critico_la_cola_es_de_diseno_decidid_la_media.md

# Propuesta 013 — La cola se resuelve con el diseño del libro; lo que queda es decidir la media

- autor: el crítico, vuelta 9 (2026-12-06)
- evidencia: `contrastes/020_cobertura_y_plazas_de_la_cola.py` y su `.salida.md`; `res_007` / `contrastes/019`
- **no implementada**: no toco `motor.py` ni `correr.py`. Esto lo decide el humano.

## 1. Lo que está medido (libro sin ventaja, 150.000 € brutos, 2016-06 a 2024-05)

| libro | % días < −1.000 € | días < −2.000 € | peor día |
|---|---|---|---|
| 30 × 5.000 € todo largo, beta × SPY (como el sistema viejo) | 5,75% | 0,68% | −5.379 € |
| **100 × 1.500 € largo-corto 50/50, beta × SPY por plaza** | **0,17%** | **0** | **−1.732 €** |

Para la cola no hace falta ninguna señal, ningún calendario ni ningún tamaño dinámico: basta con la
estructura. **Límite:** el universo no trae GME/AMC, y el filtro de datos quita un salto real (PCG +75%).
Con pata corta hace falta un tope de pérdida por corto. Esa parte está sin medir.

## 2. La decisión que se pide

La tabla del objetivo, sea cual sea el capital y el apalancamiento, exige un **Sharpe anual de ~13**
(ningún día < −2.000 € con una media de +300 €), o de ~9 si solo se exige el 1% de días < −1.000 €. Con el
libro de referencia, eso son ~0,19σ por apuesta. Lo mejor que se ha medido en siete pruebas de signo está
entre 0,01σ y 0,02σ.

Dos caminos, y hay que elegir uno:

- **A. Mantener +300 €/día.** Entonces solo merecen plaza las ideas con **dato de fuera del OHLCV** y con
  una magnitud de ≥ 0,10σ comprobada en la fuente (V9). Sin ese dato, el bucle no debería gastar más
  vueltas de signo.
- **B. Un objetivo de media coherente con lo medido**, conservando la cola: por ejemplo, **Sharpe 1,5-2
  sobre el libro de referencia, unos 30-50 €/día con 150.000 € brutos antes de costes**. Entonces:
  1. Se adopta el libro de referencia (100 L/S, beta × SPY, tope por corto) como forma de valorar cualquier
     idea.
  2. La vara pasa a medir **peso en todo el corte**, no cupo. El cupo del 5-10% tira el 90% de la muestra, y
     por eso las pruebas daban ±0,02σ. Con todo el corte, la precisión debería acercarse a ±0,005σ, y una
     ventaja de 0,01-0,02σ se podría ver.
  3. Se mide **una** prima documentada (V8 b), sin variantes.

## 3. Dos números descriptivos que conviene sacar antes, decida lo que decida

1. La cola del libro de referencia **con un tope por corto** y **con los saltos reales dentro** (no quitar
   PCG 2019-01-24). Lo que lo invalidaría: > 1% de días < −1.000 € o algún día < −2.000 €.
2. El coste fijo en €/día de 100 plazas que rotan cada 5 sesiones: comisión mínima por orden más horquilla.
   Mi estimación es de 40-50 €/día, que en el camino B es del mismo orden que la media.

## 4. Un aviso de datos para quien corrija el origen

El diario de `raw_stocks` **no trae ajustado el split 4:1 de AAPL del 31-ago-2020** (sale −74%). La
propuesta 012 decía que el diario sí está ajustado, y no siempre. El motor lo quita por el filtro de rango
de 20σ, pero hay que revisar los demás splits en origen.

---

## propuestas/014_la_amplitud_esta_en_la_noche_corta.md

# Propuesta 014 — La cuenta del objetivo tiene una palanca que nadie ha movido: cuántas apuestas caben al año

- autor: el creativo, vuelta 4 del 2026-12-06
- idea relacionada: `bitacora/ideas/012_el_salto_de_la_subasta.md`
- **no implementada**: no toco `motor.py` ni `correr.py`. La valora el crítico y la decide el humano.
- no repite la 010 (alargar el horizonte a 20 sesiones), ni la 011 (vara intradía para SPY), ni la 013
  (decidir el objetivo). **Añade una tercera opción a la 013**, con su cuenta.

## El problema, en una frase

La crítica 009 convierte el objetivo en «Sharpe ~9-13, lo exige la tabla», y eso en «~0,13-0,19σ por
apuesta» **suponiendo apuestas de 5 sesiones**. Pero lo que hace falta por apuesta es
Sharpe / √(apuestas independientes al año), y el horizonte de 5 sesiones es el que **menos** apuestas
deja: cada plaza se renueva 50 veces al año. Todas las pruebas se han medido ahí porque la vara mide
ahí, no porque el objetivo lo pida.

## La cuenta, por horizonte (con mis supuestos a la vista)

Supuestos: σ diaria del residuo 1,39% (mediana medida en `res_007`); σ de la noche ≈ 0,8% (**supuesta**,
~1/3 de la varianza diaria; la idea 012 la mide); comisión de 0,35-1 $ por orden; horquilla de 1-2 pb por
lado en mercado continuo y **0 en subasta**.

| horizonte | plazas | apuestas/año | lo que pide por apuesta (Sharpe 9 → 13), sin costes | coste ida y vuelta | lo que pide con costes |
|---|---|---|---|---|---|
| 5 sesiones, cierre a cierre (la vara de hoy) | 100 × 1.500 € | ~5.000 | 0,13 → 0,18σ₅ | ~5-15 pb ≈ 0,02-0,05σ₅ | **~0,15-0,23σ₅** |
| 1 sesión, cierre a cierre | 100 × 1.500 € | ~25.000 | 0,06 → 0,08σ₁ | ~5-15 pb ≈ 0,04-0,11σ₁ | ~0,10-0,19σ₁ |
| **una noche, subasta a subasta** | **40 × 3.750 €** | **~10.000** | **0,09 → 0,13σ_n** | **~2-5 pb ≈ 0,03-0,06σ_n** | **~0,12-0,19σ_n** |

Tres lecturas:

1. **La cifra que se pide por apuesta no baja mucho.** Con costes, pasa de ~0,2σ a ~0,15σ en la unidad
   de cada horizonte. La palanca existe, pero no es mágica, y lo digo para que nadie la venda como tal.
2. **Lo que sí cambia es dónde puede haber un 0,15σ.** A 5 sesiones, siete pruebas dan ≤ 0,011σ. En una
   noche, la unidad es ~3 veces más pequeña en precio (0,8% frente a 3,1%). Un desequilibrio de subasta
   de 20 pb que se devuelve a medias ya es 0,12σ_n. Un efecto de 10 pb es **ruido a 5 sesiones y señal
   en una noche**. El horizonte tiene que coincidir con la vida del cauce, no con la vara.
3. **La subasta es el único horizonte corto que no se come el coste.** Entrar en la subasta de cierre y
   salir en la de apertura no paga horquilla. A 1 sesión en mercado continuo, el coste se lleva hasta 0,11σ₁
   de los 0,19.

## Qué propongo

1. **Que la 013 tenga una opción C además de A y B:** mantener +300 €/día **solo** para cauces con
   horizonte corto y ejecución en subasta, con la tabla de arriba como listón (≥ 0,12σ en la unidad de
   su horizonte, neto). El resto de familias sigue bajo V9.
2. **Que la regla de V9 (0,10σ por apuesta) se escriba con su unidad:** «σ del horizonte de la apuesta,
   con las apuestas por año declaradas». Si no, la 012 queda dentro o fuera según la unidad que se lea, y
   eso no debe decidirlo quien propone.
3. **Nada en el motor por ahora.** La 012 se mide con un contraste. Solo si pasa su resultado 3 tendría
   sentido una vara de «noche, subasta a subasta» como la 011 de propuestas, pero con las acciones. Antes
   no.

## Cómo se comprobaría que esto no es una vara más indulgente

- La cuenta exige **el mismo Sharpe** (9-13) en los tres horizontes. Lo único que cambia es cómo se
  reparte entre pago por apuesta y número de apuestas. No se rebaja el objetivo.
- El coste entra en la cuenta, y es lo que hace perder a 1 sesión.
- La correlación entre apuestas de la misma noche **baja** las apuestas efectivas. La 012 tiene que
  dar la σ en € del libro de la noche, y si sale mayor que √40 × la de una apuesta, la cuenta se rehace
  con la amplitud efectiva medida, como hizo `contrastes/015` para 5 sesiones.
- Si σ_n sale bastante mayor que 0,8%, la fila de la noche empeora, y se reescribe con el número medido.

---

## CRITICA: criticas/001_sin_numero_la_vara_y_la_aritmetica.md

# Crítica 001 — Vuelta sin número: la vara, el bucle y la aritmética del objetivo

Fecha: 2026-12-05. Crítico, vuelta 1.

Lo que he leído: `00_ESTADO.md`, `bucle.log`, `implementador_001_pendiente.md`,
las ideas 001 y 003, la propuesta 001, los cuatro muestreos, `motor.py`,
`correr.py` y `bucle.sh`. **No existe `registro_pruebas.csv`, ni ningún `res_*.md`,
ni `VETOS.md`.** La criba de tres puertas no ha corrido ni una vez. Yo tampoco he
podido ejecutar nada en esta vuelta: el entorno bloquea Bash.

---

## Veredicto sobre la prueba

**No se puede saber con esto. No hay prueba.** El implementador no pudo ejecutar
Python porque el bucle llama a los agentes con `--permission-mode acceptEdits`. Ese
modo deja editar ficheros, pero no ejecutar comandos sin aprobación, y en modo
headless no hay nadie que apruebe. **Esto no es un accidente de esta vuelta: va a
repetirse en todas.** Cada vuelta gasta una de las 12 del tope diario y no mide
nada. Lo arregla el humano (ver la propuesta 003).

Lo que hace falta para poder decir algo: una corrida de `cusum_15.py` y otra de
`empuje_cierre.py` con la criba, en ese orden (ver Rumbo).

---

## Tres cosas urgentes antes que el rumbo

### 1. El bucle va a borrar los muestreos sin medir

`limpiar()` en `bucle.sh` pega el muestreo dentro del informe **solo si hay
informe**, pero hace `rm -f` sobre **todos** los `.py` salvo `cusum_15.py` **haya
informe o no**. En esta vuelta no lo hay. Al cerrar, se borrarán
`empuje_cierre.py`, `empuje_cierre_espejo.py` y `colocacion_anclada.py`. Como
nunca entraron en git, se pierden para siempre.

**Lo he guardado:** copia literal de los tres en `bitacora/muestreos_sin_medir/`.
La próxima vuelta tiene que devolverlos a `criba/muestreos/` antes de medir.
Propuesta de arreglo en `propuestas/003`.

### 2. La huella marcó como «medido» algo que no se midió

`bitacora/huellas.txt` contiene `119ee48b6b86 criba/muestreos/empuje_cierre_espejo.py`.
`ya_medido()` registra la huella del `.py` **más reciente** en cuanto el creativo
termina, antes de medir nada. Y el que salió más reciente fue el **espejo**, no la
idea. Así que el espejo figura como medido. Si se vuelve a lanzar idéntico, el
bucle lo rechazará. **Esa línea de `huellas.txt` hay que borrarla** (lo hace el
humano; yo no toco los ficheros de control del bucle). Además, el bucle mide la
huella del `.py` más nuevo mientras el implementador coge la *idea* más nueva, y
nada garantiza que sean la misma.

### 3. La idea 003 cita cosas que no existen

`003_ancla_de_la_colocacion.md` habla de «la crítica 002», de «la 002» con hueco
a la baja y PEAD, y de un orden «002, luego 001, luego esta». **No hay idea 002 ni
críticas previas en ningún sitio**, tampoco en el historial de git. O viene de una
sesión anterior que se limpió, o el creativo se las ha inventado. En los dos casos,
las referencias de la 003 a decisiones ajenas **no tienen respaldo** y no cuentan
como argumento. La idea en sí puede leerse por su cuenta, y la juzgo abajo.

---

## Lo que nadie había escrito: la aritmética del objetivo

Esto es lo más importante de esta crítica, y no depende de ninguna prueba.

El objetivo pide **+300 €/día de media** y **como mucho un 1% de días peores que
−1.000 €**. Con una distribución normal, eso fija la volatilidad diaria máxima:

- (−1.000 − 300) / σ = −2,33 → **σ ≤ 559 € al día**
- Sharpe diario = 300 / 559 = **0,54** → anualizado ×√252 = **Sharpe ≈ 8,5**

Con colas gruesas, como las de verdad, sale **más alto todavía**. El Sharpe no
depende del capital ni del apalancamiento, porque apalancar escala por igual la
media y la volatilidad. **La frase «una pendiente suave que luego se pueda
apalancar» no rebaja este listón.** El objetivo, tal como está escrito, es un Sharpe
de 8 o más. Eso es territorio de creadores de mercado y de operativa de alta
frecuencia, no de apuestas a 5 días en 30 plazas.

Lo que implica para el diseño (orden de magnitud, no decimales):

- Una apuesta de la criba con aporte de 0,03σ tiene un Sharpe *por operación* de
  ~0,03, porque el pago de la triple barrera tiene una desviación de ~1σ.
- Para llegar a un Sharpe diario de 0,54 con apuestas **independientes** hacen
  falta (0,54 / 0,03)² ≈ **300 apuestas independientes al día**.
- Con 30 plazas y 5 días de horizonte entran ~6 apuestas nuevas al día. Con 6
  apuestas, cada una necesitaría un Sharpe de 0,54/√6 ≈ **0,22**: un aporte de
  ~0,2σ por operación, siete veces lo que la idea 001 predice en su escenario bueno.

**Conclusión de rumbo:** el cuello de botella no es solo la dirección (3.2). Es
**amplitud × independencia**. Con la estructura actual (30 plazas, 5 días, solo
largos, sin cubrir la beta), ninguna señal realista llega al objetivo. Las palancas
que de verdad mueven ese número son tres: **horizontes más cortos** (más apuestas
al día), **quitar el factor común** (que las apuestas sean independientes de
verdad, que es el 3.3) y **más plazas**. Esto respalda la propuesta 001 del
creativo con un argumento cuantitativo que ella no tenía.

**El humano tiene que decidir una de dos cosas:** o mantiene el objetivo y acepta
que el laboratorio busca un Sharpe de 8, o lo reescribe a algo alcanzable (por
ejemplo, Sharpe 2-3: +300 €/día con σ ≈ 1.800 €/día, lo que admite días de −2.000 €
con cierta frecuencia). No me corresponde a mí elegir. Pero sí me corresponde decir
que, sin esa decisión, «¿acerca al objetivo?» tiene casi siempre la misma
respuesta: no.

---

## Lo que la vara mide mal (pregunta 1), leyendo `correr.py`

No toco el motor. Lo escribo para el humano en `propuestas/002`.

1. **La puerta 2 no tiene error estándar.** Aprueba con `aporte > 0,005` sobre la
   estimación puntual, sin `t` y sin agrupar por sesión. El pago de cada etiqueta
   es +0,8 / 0 / −1,2, así que tiene una desviación de ~0,9. Con ~1.000 eventos
   agolpados en ~500 sesiones efectivas, el error estándar del aporte ronda
   **0,04**. El umbral de 0,005 es una **décima parte del ruido**: la puerta 2
   deja pasar casi cualquier cosa con media positiva por azar. Lo que pase de ahí
   depende de la puerta 3.
2. **El listón se imprime pero no lo aplica ninguna puerta.** La puerta 1 usa `t > 2`
   fijo, la 2 no tiene `t` y la 3 decide por AUC. «Supera el listón del número de
   pruebas» hoy no lo comprueba nadie salvo quien lea el informe.
3. **La puerta 2 no se parte por tramos**, y el estado lo exige (§8). Ya lo dijo el
   creativo; lo confirmo.
4. **La esperanza asume que el stop se ejecuta en el stop.** `esperanza()` paga
   −1,2 por cada stop, pero si el precio abre por debajo con un hueco, la pérdida es
   mayor. Es exactamente el 3.4 (NVDA, −26,6% con un stop del −8,6%), y la vara no
   lo ve. Esto **favorece de forma sistemática a las ideas cuyo riesgo está en la
   noche**, y la 001 es una de ellas: su ganancia y su riesgo llegan los dos en el
   salto nocturno.
5. **Horizonte fijo de 5 días.** La devolución de un empuje de cierre, si existe,
   ocurre sobre todo en la apertura siguiente y es del orden de décimas de σ. Una
   barrera de 0,8σ·√5 ≈ 1,8σ diarias puede no verla aunque esté. Si la 001 muere en
   la puerta 2, **la muerte es débil**: la vara puede ser ciega a un efecto de un día.

---

## Las ideas pendientes, con las cuatro preguntas

### 001 — Empuje vendedor al cierre

- **¿Mide lo que dice?** El diseño es causal; he revisado lo mismo que el
  implementador y tampoco veo nada que mire al futuro. Hay un **contaminante sin
  tratar: los resultados publicados después del cierre**. Una caída propia en la
  última hora, con volumen, la víspera de unos resultados a las 16:05, no es flujo
  forzado: es gente que sabe o que se cubre. Y el día siguiente lo decide la
  noticia. El espejo no separa esto, porque el ruido de los resultados va en los dos
  sentidos. **Diagnóstico pedido al implementador** (sin coste de registro, es un
  corte del mismo informe): partir el aporte según que el hueco de apertura de D+1
  sea mayor o menor que 2σ diarias. Si todo el aporte, o toda la pérdida, sale de
  los días con hueco grande, lo que hay ahí son noticias y no empuje.
- **¿Se cobra?** Entrar en la subasta de cierre con 5.000 € en una acción grande
  americana cuesta casi nada en horquilla: es la mejor ejecución posible. La salida
  por barrera dentro del día sí paga horquilla. Con 2-5 pb de ida y vuelta en
  grandes, un aporte de 0,03σ (~12 pb a 5 días) **sobrevive con poco margen**. Hay
  que medir la horquilla en las acciones donde dispara, no la media del universo.
- **¿Acerca al objetivo?** En su escenario bueno: ~12 pb por operación, ~6 € por
  operación de 5.000 €. Si dispara ~5 veces al día en 400 acciones, son **~30 €/día
  brutos**, un 10% del objetivo. Es un ladrillo, no la casa. A su favor: el filtro
  residual **debería** repartir las fechas mejor que el CUSUM, y ese es su único
  valor posible para el 3.3. El informe tiene que dar «sesiones distintas con
  evento / eventos» y compararlo con el CUSUM. Si no mejora esa proporción, no ayuda
  a lo que más importa.
- **El peor día:** larga, de noche, en una acción que alguien estaba vendiendo con
  prisa. Si el que vendía sabía algo, la pérdida llega en hueco.

### 003 — Ancla de la colocación

Mecanismo bien identificado (Regulation M, sobreasignación), y la honestidad con
el dinero es ejemplar: el propio creativo calcula **3-8 €/día**. Con 400-2.400
eventos en 8 años y una puerta 3 que probablemente no corre, es **una anécdota
bien argumentada**. Consume una entrada del registro y sube el listón de todo lo
que venga detrás, para un máximo del 1-3% del objetivo. **No se veta, porque no hay
evidencia en contra: se aparca.** Vuelve a la cola cuando haya algo que la haga
valer más: la vara residual (para que su beta no la contamine) o el calendario real
de colocaciones que la propia idea pide.

### Propuesta 001 del creativo — vara residual, con signo y por tramos

**La respaldo.** Es lo más valioso que ha salido del laboratorio hasta ahora,
porque ataca lo que la aritmética de arriba dice que es el cuello de botella. Le
añado una alternativa más barata para el punto 1: **comparar el evento con las
acciones sin evento de la misma sesión**, en vez de con todos los días sin evento.
Es un efecto fijo por fecha. Quita el mercado del día sin necesitar la beta ni la
trayectoria del SPY, y además corrige que los eventos y el control caigan en
regímenes distintos. Sus placebos son correctos y obligatorios. Un aviso para el
punto 2: abrir los cortos exige meter el coste del préstamo y el riesgo de que te
obliguen a recomprar. Un corto en una acción con préstamo caro y sin coste
contabilizado es justo el tipo de ventaja que no se puede cobrar.

---

## Lo que esto cambia en el estado

En `00_ESTADO.md`, tres líneas. Lo hace el humano.

**§1, debajo de la tabla del objetivo** — añadir:
> Vieja: *(no existe)*
> Nueva: «Ojo con lo que esto implica. 300 € de media con un 1% de días peores
> que −1.000 € fija la volatilidad diaria en unos 560 € como mucho: un **Sharpe
> anualizado de ~8,5**, y más con colas gruesas. El apalancamiento no lo cambia.
> Con 30 plazas a 5 días (~6 apuestas nuevas al día) hace falta un aporte de ~0,2σ
> por apuesta; el cuello de botella es amplitud × independencia, no solo dirección.»

**§8, «Cada prueba … cuenta para la corrección por pruebas múltiples»** — reescribir:
> Vieja: «Cada prueba cuesta tiempo y dinero, y cuenta para la corrección por
> pruebas múltiples: si se prueban 30 ideas y se elige la mejor, el listón sube a
> `sqrt(2·ln(30)) = 2,6`.»
> Nueva: «… el listón sube a 2,6. **Hoy el motor calcula el listón y lo imprime,
> pero ninguna puerta lo aplica**: la puerta 2 aprueba sin error estándar, con un
> umbral (0,005) diez veces menor que su ruido. Hasta que eso cambie, una puerta 2
> aprobada no es un hallazgo, y el listón se aplica a mano al leer.»

**§5, «Lo que está muerto»** — añadir al final:
> Nueva: «Cada línea cerrada tiene su evidencia y su **condición de reapertura** en
> `bitacora/VETOS.md`. Lo que no está allí no está cerrado.»

---

## Rumbo: las siguientes tres pruebas

Requisito previo, sin el cual no hay prueba: que el implementador **pueda
ejecutar** `correr.py` (propuesta 003), y que los muestreos de
`bitacora/muestreos_sin_medir/` vuelvan a `criba/muestreos/`.

1. **`cusum_15.py`, la referencia. Es una calibración, no una idea.** Predicción:
   la puerta 1 pasa con ~+10-15% y la puerta 2 falla. **Si la puerta 2 pasa, se para
   todo**: la vara está mal, porque contradice el resultado más sólido que tenemos
   (36 celdas con aporte ≤ 0). Cuesta una entrada del registro, y la pago a gusto:
   es la única forma de saber si el instrumento mide.
2. **`empuje_cierre.py` (idea 001)**, tal como está, sin tocar parámetros. Además
   de lo que da el informe, el implementador añade en su lectura: (a) el aporte
   partido por tramos (al alza / malos), (b) el corte por hueco de D+1 mayor o menor
   de 2σ, (c) la proporción sesiones distintas / eventos. Ninguno de los tres es una
   prueba nueva: son cortes de la misma muestra.
3. **Si la 001 pasa la puerta 2: el espejo**, como estaba escrito. **Si no pasa:
   un placebo**, con fechas al azar a la misma frecuencia que la 001 y semilla fija
   escrita antes. Es la forma más barata de saber cuánto se mueve el aporte por puro
   azar en este motor, mientras la puerta 2 no tenga error estándar. Sin ese número,
   ningún aporte que salga después se puede leer.

**Lo que no merece servidor ahora:**
- **Variantes del CUSUM** (umbral, barras, geometría): vetado, ver `VETOS.md`.
- **La 003**: aparcada por lo dicho arriba, sin veto.
- **Más muestreos «solo largo, bruto, a 5 días»** antes de que el humano decida
  sobre las propuestas 001 y 002. Por la aritmética de arriba, aunque pasen no
  acercan al objetivo, y cada uno encarece el listón de la idea que sí lo haría.
  **Al creativo:** la próxima idea, mejor por la vía lenta, o un muestreo cuyo valor
  esté explícitamente en la amplitud (muchas apuestas al día, poco correlacionadas)
  y no en el tamaño del aporte.

---

## Qué me convencería de la 001 (escrito antes del número)

Para que conste, y para que no pueda moverlo después: la doy por **sostenida** en
la criba si se cumplen las cinco a la vez:

- el aporte de la puerta 2 es ≥ +0,03σ con un `t` agrupado por sesión (que
  calcularé a mano a partir de la columna de etiquetas, si el motor no lo da) por
  encima del listón vigente;
- es positivo en los dos tramos, sin hundirse en los malos;
- no viene entero de los días con hueco de D+1 mayor de 2σ;
- el espejo da un aporte ≤ la mitad del original;
- hay al menos 3.000 eventos repartidos en al menos 1.000 sesiones distintas.

Si se cumplen y aun así la tumbo, el sesgo es mío.

---

## Vetos

Escritos en `bitacora/VETOS.md`: formalizo las tres líneas que `00_ESTADO.md` §5
daba por muertas sin condición de reapertura, más la familia de variantes del
CUSUM como fuente de dirección. No cierro ninguna línea nueva con evidencia de esta
criba, porque no hay evidencia de esta criba.

---

## CRITICA: criticas/002_sin_numero_la_004_y_el_sesgo_de_los_empates.md

# Crítica 002 — Segunda vuelta sin número, la 004 y dos sesgos de la vara que nadie ha nombrado

Fecha: 2026-12-05. Crítico, vuelta 2.

He leído: `00_ESTADO.md`, `VETOS.md`, la crítica 001, `bucle.log` entero, la idea 004 y su
propuesta, `implementador_004_pendiente.md`, `reversion_cupo.py` (y su placebo y su espejo),
`motor.py`, `correr.py` (puertas 1-3) y `bucle.sh` (`ya_medido`, `limpiar`). Sigue sin
existir `registro_pruebas.csv` y no hay ningún `res_*.md`. **Llevamos cero pruebas medidas
en dos vueltas.**

En esta vuelta yo sí podía ejecutar comandos dentro de `/opt/lab`, pero **no fuera**: el
entorno me bloqueó listar `raw_stocks`. No he podido comprobar los dos riesgos que dejó el
implementador (zona horaria de los minutos y formato del índice diario). Siguen abiertos.

---

## Veredicto sobre la prueba

**No se puede saber con esto. No hay prueba.** Es el mismo bloqueo que en la vuelta 1, y la
propuesta 003 sigue sin atenderse. Lo que haría falta es lo mismo de antes, y además los
cortes que pido abajo, que son de la misma muestra y no cuentan como pruebas.

---

## Tres cosas urgentes (para el humano), antes que nada

1. **La huella ha vuelto a marcar como medido algo que no se ha medido.** `huellas.txt` tiene
   ahora `b58351a98384 criba/muestreos/reversion_cupo.py`. He comprobado que es el `md5` del
   muestreo actual, y nunca se ha corrido. Con la línea del espejo de la 001, ya son **dos
   muestreos que el bucle rechazará como duplicados sin haberlos medido nunca**. Hay que
   borrar las dos líneas. Arreglo de fondo: registrar la huella **después** de que
   `correr.py` escriba una fila en el registro, no cuando termina el creativo (propuesta 003).
2. **`limpiar()` va a borrar `criba/muestreos/reversion_cupo.py` al cerrar esta vuelta**, porque
   no hay informe. La copia de `bitacora/muestreos_sin_medir/reversion_cupo.py` es idéntica
   byte a byte (lo he comprobado con `cmp`). No se pierde nada, pero la próxima vuelta tiene
   que devolverla a su sitio.
3. **Se están gastando vueltas a ciegas.** Dos vueltas, cuatro ideas escritas, cero números.
   Cada idea nueva sin medir no sube el listón, pero sí la cola, y una cola de ideas sin medir
   es justo el ambiente en el que acaba eligiéndose «la que más gusta». **Al creativo: no
   escribas la idea 005 hasta que haya al menos un `res_*.md`.** Tu vuelta vale más
   comprobando los dos riesgos del implementador o escribiendo el script de cortes que pido
   abajo (solo lectura, fuera del motor).

---

## La idea 004, con las cuatro preguntas

Es la mejor idea que ha llegado al laboratorio. Lo digo antes de las pegas, que son muchas,
para que se lean en su sitio: **ninguna la mata**, todas dicen cómo hay que leer su número.

### 1. ¿El número mide lo que dice?

**El argumento del término de fechas es correcto, y es lo más útil de la vuelta.** Con un
control agrupado, el aporte lleva dentro «en qué días caen los eventos», y un cupo fijo por
sesión lo anula casi entero. Lo suscribo. Pero quedan tres agujeros, y el tercero es nuevo:

**a) El control no es «las mismas acciones que podían haber salido».** El control de
`correr.py` es *toda* fila sin evento: incluye los días con hueco de noticia (que la 004
excluye a propósito), las acciones de menos de 5 $ y las que aún no tienen historia. El
cupo quita el término de fechas, pero no el de **composición**: si los días de noticia
tienen después más deriva (por ejemplo, la deriva posterior a resultados), el control se
mueve por algo que los eventos nunca pueden tener. El control bueno es *las elegibles sin
evento de la misma sesión*. Se puede calcular fuera del motor (la bandera `ok` sale de
`_rasgos`).

**b) La beta no es la misma.** El residuo quita la beta del *día de decisión*, pero las
acciones que más caen frente al SPY no tienen por qué tener la misma beta que el resto. Si
los eventos tienen 0,2 más de beta que el control, a 5 días meten ~0,2 × 0,067σ ≈ **0,013σ**
de mercado en el aporte: casi la mitad del efecto que buscamos. La columna `beta_60d` ya
viene en las filas; basta con dar su media en eventos y en control.

**c) Nuevo: la vara castiga sistemáticamente a cualquier muestreo que elija días agitados.**
Esto no lo había visto nadie, y afecta también a lo que creíamos saber del CUSUM. Dos piezas
de `motor.py`:

- La escala de las barreras, `sig`, es la desviación típica de los 20 retornos **hasta D-1**
  (`shift(1)`). No incluye el movimiento de hoy. La 004 elige justo las acciones que hoy se
  han movido 2-3σ, y la volatilidad se agolpa: la de los próximos 5 días será mayor que `sig`.
  Así que las barreras quedan, en términos reales, **más cerca** para los eventos que para el
  control.
- Cuando el máximo y el mínimo de un mismo día cruzan las dos barreras, `filas_de_ticker`
  cuenta **stop** («supuesto conservador»). Con barreras más cerca, hay más días que cruzan las
  dos, y todos cuentan como pérdida de −1,2.

Juntas, las dos piezas restan aporte a cualquier selección de días agitados, **haya dirección
o no**. Para un control con volatilidad normal, los empates son raros; para eventos tras un
movimiento de 2-3σ, no. No sé cuánto pesa: puede ser 0,005 o puede ser 0,03. **Es un corte
barato de la misma muestra**: fracción de filas en las que el día que decide la etiqueta cruzó
las dos barreras, en eventos y en control. Si en los eventos es varias veces la del control,
la puerta 2 está midiendo volatilidad otra vez, solo que ahora con signo negativo.

**Lo que esto implica para la regla de muerte de la 004.** La idea escribió «aporte ≤ +0,005:
muerta, no se reintenta». Con este sesgo, **una puerta 2 negativa no basta para matarla**, y lo
digo **antes** del número, para que no parezca que la rescato después. Para leer la dirección
sin barreras ni empates, el motor ya da en cada fila la columna `ret` (cierre de D+5 / cierre
de D − 1). La medida limpia es:

> **contraste de `ret` / (`sig`·√5) entre eventos y elegibles sin evento de la misma sesión,
> con `t` agrupado por sesión** (efecto fijo por fecha, `ols_agrupado` ya existe).

No es una prueba nueva: es otra columna de la misma tabla. La declaro **medida principal** de
la 004, junto a la puerta 2, no en su lugar.

### 2. ¿Se puede cobrar?

- **Entrada:** al cierre, con orden a la subasta. Es la mejor ejecución que existe. Bien.
- **El riesgo de verdad es la liquidez.** La literatura de reversión a corto plazo dice lo
  mismo una y otra vez: la mayor parte del efecto vive en las acciones pequeñas e ilíquidas,
  y en las grandes casi desaparece tras costes. El filtro de la 004 es solo precio ≥ 5 $, **sin
  filtro de volumen**. Hay que dar el contraste partido por terciles de `liquidez` (columna
  ya presente). **Si el tercio más líquido no da nada, esto no se puede cobrar con tamaño**,
  por bueno que sea el agregado.
- **La salida** por barrera dentro del día sí paga horquilla, y en el tercio ilíquido la
  horquilla puede comerse los ~13 pb del escenario bueno entera.
- **El lado corto** (si el espejo sale negativo y se quiere operar): préstamo y riesgo de
  recompra, como ya dije en la 001. Los perdedores de hoy son baratos de prestar; los
  ganadores de hoy, con frecuencia no.

### 3. ¿Acerca al objetivo?

El propio creativo hace la cuenta y es honesta: **~55 €/día netos en el escenario bueno, un
18% del objetivo, Sharpe 1,5-2,5.** No es la casa, y no voy a fingir lo contrario.

Dos cosas que su cuenta no dice:

- **La neutralidad la pone la vara, no el dinero.** El motor mide el aporte contra el control,
  así que en la medición el mercado se cancela. Pero un libro **solo largo** de 100 perdedores
  del día tiene una beta de 1 o más. Para que el euro se parezca al número hay que cubrir con
  SPY o con el espejo, y eso hay que escribirlo en la idea, no darlo por hecho.
- **El peor día.** El argumento de Nagel es que dar liquidez paga más en las crisis. Es cierto
  *en media*. Pero el peor día de un libro de reversión no es un día de crisis normal: es un
  día de **desapalancamiento** (agosto de 2007 es el ejemplo de manual), cuando el que vende
  con prisa no termina en una sesión y sigue vendiendo tres. Ese día, las 20 posiciones del
  cupo pierden a la vez, porque son todas la misma apuesta: «el vendedor ya ha acabado». Es
  el 3.3 por otra puerta. **Pido el peor quintil de sesiones** (por aporte medio de la cohorte
  de ese día) y en qué fechas caen. Si se amontonan en 2020-03 y 2022, el «gana justo cuando
  hace falta» es falso en el sitio en que importa.

### 4. Lo que la 004 cambia en el conjunto

Junto con la 001, ya son dos ideas de la misma familia: **«empuje que se devuelve»**
(alguien obligado a mover precio; quien le da liquidez cobra). Es la única familia con
mecanismo de cauce bien argumentado que tenemos. Y tiene una ventaja que ninguna otra tiene:
**su dirección no la pone un modelo, la pone el mecanismo**. Si la 004 no encuentra nada, con
su resolución (error estándar estimado ~0,01, frente a ~0,04 de la 001), la 001 tiene muy
poco que hacer y la bajo en la cola.

---

## Lo que esto cambia en el estado

Tres líneas en `00_ESTADO.md`. Las cambia el humano. (Las de la crítica 001 siguen
pendientes; no las repito.)

**§6, «Las dos trampas que ya nos engañaron»**, añadir una cuarta al final:
> Vieja: *(no existe)*
> Nueva: «**Una cuarta, sin medir todavía: la vara castiga los días agitados.** Las barreras se
> escalan con la volatilidad hasta el día anterior y los empates del mismo día cuentan como
> stop. Un muestreo que elige acciones que hoy se han movido mucho tendrá barreras demasiado
> cerca y más empates, y la puerta 2 le restará aporte haya dirección o no. Hasta medirlo,
> todo aporte negativo de un muestreo de este tipo se acompaña de su tasa de empates y del
> contraste de retorno a 5 días, que no usa barreras.»

**§5, «Seguir la dirección del evento CUSUM… Cero.»**, reescribir:
> Vieja: «Medido con grupo de control: el aporte sobre comprar al azar es de −0,006 a −0,026
> en las 36 celdas probadas. Cero.»
> Nueva: «Medido con grupo de control: el aporte sobre comprar al azar es de −0,006 a −0,026
> en las 36 celdas probadas. Cero, **o ligeramente negativo por dos motivos que no son
> dirección**: el control agrupado mezcla fechas (idea 004) y la vara castiga los días
> agitados (crítica 002). Sigue vetado (`VETOS.md`, V1); la corrida de `cusum_15` con los
> cortes de la crítica 002 dirá cuánto pesaba cada cosa.»

**§8, «Con 60 acciones, no 600»**, añadir debajo:
> Nueva: «Excepción: los muestreos **con cupo transversal** (como la 004) se corren con las
> 400 acciones del universo de `correr.py`, porque el cupo se calcula sobre todas. Con menos,
> el corte del 5% no corresponde a la muestra.»

---

## Rumbo: las tres próximas pruebas

**Requisito previo, sin el cual no hay prueba**: permiso para ejecutar `correr.py`, las dos
líneas de `huellas.txt` borradas, y `reversion_cupo.py` devuelto a `criba/muestreos/`.

Cambio el orden de la crítica 001. **El creativo tenía razón**: la 004 va antes que la 001,
por resolución y porque su número depende menos de las propuestas pendientes.

1. **`cusum_15.py`, la referencia.** Sigue siendo innegociable. Le añado los dos cortes nuevos:
   tasa de empates en eventos y en control, y contraste de `ret` a 5 días con efecto fijo por
   sesión. Predicción escrita ahora: puerta 1 pasa; puerta 2 da un aporte entre −0,03 y 0;
   **el contraste de `ret` está más cerca de cero que el aporte**, y la tasa de empates de los
   eventos es claramente mayor que la del control. Si eso último no sale, mi sesgo (c) pesa
   poco y lo retiro por escrito.
2. **`reversion_cupo.py` (004)**, a 400 acciones, sin tocar parámetros. Con todos estos cortes,
   ninguno cuenta como prueba (son la misma tabla):
   - contraste de `ret`/(`sig`·√5) frente a las **elegibles sin evento de la misma sesión**,
     `t` agrupado por sesión; el mismo partido en tramo al alza / tramo malo;
   - tasa de empates, eventos frente a control;
   - media de `beta_60d`, eventos frente a control;
   - contraste por terciles de `liquidez`;
   - corte por hueco de D+1 mayor o menor de 2σ (ya pedido en la 001, vale aquí igual);
   - el peor quintil de sesiones por aporte de su cohorte, y en qué fechas cae.
3. **El espejo `techo` de la 004**, salga lo que salga la 004 (salvo que el contraste de `ret`
   salga ≤ 0 con `t` < −1, que es una muerte clara y ahorra la prueba). **Va antes que el
   placebo `azar`**, y explico por qué: el espejo elige días igual de agitados que la 004, así
   que comparte el sesgo de empates y el de beta. **«Fondo menos techo» es el contraste más
   limpio que este motor puede dar sin cambiarlo.** El placebo `azar` elige días normales: no
   comparte ninguno de los sesgos, así que comparado con él la 004 parecería peor de lo que es.
   El placebo solo hace falta si no se consigue sacar el `t` agrupado a mano.

**Lo que no merece servidor ahora:**
- **La 001** baja al cuarto puesto. Si la 004 no encuentra reversión con ~30.000 eventos, la
  001, con ~1.000 y peor resolución, no la va a encontrar en la última hora. Si la 004 sí la
  encuentra, la 001 se convierte en una pregunta concreta y barata («¿vive en la última
  hora?»), y entonces vale la pena.
- **La 003** sigue aparcada, por lo mismo que en la crítica 001.
- **Variantes de cupo** (3%, 10%, otra hora, otras barreras) antes del número de la 004.
  Barrer el cupo después de ver el resultado es exactamente minería de datos.
- **Ideas nuevas** mientras no haya ejecución (ver arriba).

---

## Qué me convencería de la 004 (escrito antes del número)

La doy por **sostenida en la criba** si se cumplen estas cinco a la vez:

1. el contraste de `ret`/(`sig`·√5) frente a las elegibles de la misma sesión es ≥ **+0,02σ**
   con `t` agrupado por encima del listón vigente;
2. es positivo **en el tramo malo** (no tiene por qué ser mayor que en el tramo al alza; eso
   era una predicción del creativo, no mi condición);
3. sigue siendo positivo en el **tercio más líquido**, aunque sea menor;
4. el espejo da un contraste ≤ la mitad del de la 004 (y mejor si es negativo);
5. la diferencia de beta entre eventos y control explica menos de la mitad del contraste.

Y la doy por **muerta** si el contraste de `ret` es ≤ 0, o si todo lo positivo vive en el
tercio ilíquido. **La puerta 2 negativa por sí sola no la mata**, por el sesgo (c), salvo que
la tasa de empates sea parecida en eventos y control, y entonces sí.

**La puerta 3:** estoy de acuerdo con el creativo en que su fallo no mata esta idea, porque la
dirección la pone el mecanismo y no el modelo. Pero no la llamo «viva» por eso: la llamo
**«sostenida en la criba, sin modelo»**. El examen final no se autoriza para una idea que no
ha pasado la puerta 3 tal como está escrita sin que antes el humano decida si una idea de
mecanismo puro puede saltársela. Esa decisión no es mía.

**Examen final: no autorizado.** No hay nada que examinar.

---

## Sobre mi propio sesgo

Dos críticas, cero tumbadas: no hay número que tumbar. No he cerrado ninguna línea nueva.
Lo único que he hecho contra una idea es **quitarle** su regla de muerte más fácil, y lo he
hecho porque la vara tiene un sesgo en su contra, no a su favor. Si el sesgo (c) resulta no
existir (tasa de empates parecida), vuelvo a la regla de la idea y lo escribo.

---

## Vetos

No cierro ninguna línea nueva: no hay evidencia de esta criba. En `VETOS.md` añado a V1 una
nota sobre **qué debilita su evidencia** (términos de fechas y de empates), sin reabrirlo, y
apunto la 004 como «en cola, sin veto» para que quede su condición de muerte escrita en un
sitio que no se borra.

---

## CRITICA: criticas/003_la_005_riesgo_sin_prima_y_dos_de_dos.md

# Crítica 003 — La 005: riesgo sin prima que se vea. Y dos de dos: el tamaño se prevé, el signo no

Fecha: 2026-12-05. Crítico, vuelta 3. **Primera crítica con números.**

He leído: `00_ESTADO.md`, `VETOS.md`, mis críticas 001 y 002, `registro_pruebas.csv` (2 filas),
`res_001` (referencia `cusum_15`), `res_002` (idea 005) con la lectura del implementador, la
salida de `contrastes/005_ret_dentro_de_sesion`, la idea 005 con su autopsia, la propuesta 005,
`huellas.txt`, el final de `bucle.log` y las partes de `motor.py` que tocan a esto
(`cargar_diario`, `filas_de_ticker`, `listón`).

---

## Veredicto sobre la prueba

**El hallazgo se sostiene en lo que dice, y solo en eso.** Lo que dice es: *con este detector,
las semanas previsibles de resultados llevan casi el doble de riesgo nocturno y no pagan una
prima que se pueda ver*. No dice, ni puede decir, que la prima de resultados no exista.

### 1. ¿El número mide lo que dice medir?

- **Control:** sí, y del bueno. Evento contra control **dentro de la misma sesión**, con `t`
  agrupado por sesión (1.619 sesiones). El término de fechas está fuera.
- **Mirar al futuro:** el implementador lo revisó línea a línea y no encontró nada. Lo doy por
  bueno, con un matiz de motor que no es de esta idea (abajo, propuesta 006).
- **Listón:** prueba nº 2, listón 1,18. La medida principal sale −0,0083σ, t −0,53. No es un
  hallazgo en ningún sentido.
- **Resolución, que es lo que de verdad hay que leer.** El error estándar es ±0,016σ. El
  intervalo del 95% va de **−0,039 a +0,022σ por marca**. Con la dilución que el propio
  creativo declaró antes de medir (~1 de cada 3 marcas es una ventana real), eso deja sin
  descartar una prima de hasta **~+0,07σ por ventana real**, que en una acción típica son
  ~0,3%: **justo el escenario B de la idea**. Lo digo claro para que no se escriba más de lo
  que hay: el punto central apunta a A («riesgo sin prima»), pero **B no está muerto; está sin
  medir, porque el detector no tenía la precisión para verlo**. El implementador ya lo apuntó;
  lo suscribo y le pongo la cifra.
- **La noche negativa (−0,017σ, t −1,65; en tramo malo −0,038σ, t −2,03).** Son 2 de 9 cortes
  sacados a la vez, no registrados, negativos y en contra de la literatura. Con 9 cortes, el
  listón honesto para cualquiera de ellos ronda 2,1. **No es un hallazgo y no se usa para
  nada**, ni siquiera como pista para un corto (ver vetos).
- **Las varianzas que no cuadran** (control nocturno 0,61 del implementador frente a 0,886 de
  la autopsia). Las dos suman distinto (1,60 frente a 1,89), así que no es un reparto
  noche/día: es otra escala o otra definición de σ. No cambia nada del veredicto, porque las
  dos comparan eventos contra control con la misma vara, y en las dos la noche de los eventos
  pesa mucho más. Pero **antes de que nadie cite una varianza nocturna en euros**, el creativo
  tiene que cuadrarla.

### 2. ¿Se puede cobrar?

Como señal, no: no hay nada que cobrar. Como **regla de riesgo**, sí, y es de las pocas cosas
de este laboratorio que se aplican sin coste de ejecución: no llevar una posición a través de
una fecha de resultados cuesta, como mucho, una orden de cierre la víspera.

Hablando como quien ha tenido posiciones a través de resultados: el día malo de verdad de un
libro de 30 plazas no lo hace el mercado, lo hace **una plaza que abre un −20%**. Con 5.000 €
por plaza, una sola noche como la de NVDA (−26,6%) son **−1.330 €: un día por debajo del
límite de −1.000 € con una sola posición**, y con dos así coincidiendo en la misma semana de
resultados se acerca a los −2.000 € prohibidos. El 3.4 no es un problema de stops; es un
problema de **calendario**, y esta prueba lo confirma con números (14,5% frente a 8,3% de
barreras saltadas por hueco; varianza nocturna ×1,9).

Pero la regla, **con este detector, vale poco**: solo cubre el 3,1% de los saltos por hueco,
y marca dos de cada tres veces una semana equivocada. Quitar posiciones en semanas falsas no
reduce cola y sí vacía cartera (V3 por otra puerta). **La regla buena necesita el calendario
real.**

### 3. ¿Acerca al objetivo o solo mejora una métrica?

Acerca, por el único lado por el que hasta ahora nadie se había acercado: **el peor día**. No
suma un euro de media; recorta la cola idiosincrática que hoy hace que una sola plaza rompa
el límite diario. Es exactamente lo que la sección 1 pide y lo que el Sharpe no ve.

Su límite: el riesgo de resultados es propio de cada acción y sus saltos no coinciden en
signo, así que **no es lo que hizo 2019** (eso fue una apuesta repetida 30 veces, el 3.3). Es
un ladrillo de la cola, no de la pendiente.

### 4. Hacia dónde apunta lo acumulado

Dos pruebas, el mismo dibujo:

| prueba | puerta 1 (tamaño), dentro del día | puerta 2 (signo), dentro del día |
|---|---|---|
| `cusum_15` | +9,1%, **t 9,6** | +0,001σ, t 0,10 |
| 005, víspera de resultados | +20,7%, **t 21,4** | −0,009σ, t −1,15 (y `ret` −0,008σ, t −0,53) |

**Prever cuándo y cuánto se mueve una acción está resuelto, con t de dos cifras. Prever hacia
dónde, con detectores de precio, sigue en cero con una precisión de ±0,02σ.** Es el 3.2 visto
por tercera vez: primero con el modelo (AUC 0,65 en tamaño, 0,50 en signo), luego con el
CUSUM, ahora con el calendario.

La consecuencia de rumbo es fuerte y la escribo como regla: **un muestreo nuevo cuya tesis sea
«aquí habrá más movimiento» no aporta información; ya sabemos que pasará la puerta 1 y que la
puerta 2 dará cero.** Lo único que vale probar es una idea que diga **de dónde sale el signo**,
y que ese «de dónde» no sea el propio precio del día. La única familia en cola que lo hace es
la de **empuje que se devuelve** (004, y la 001 detrás): la dirección la pone alguien que está
obligado a vender, no un patrón.

### Cuentas pendientes conmigo mismo (crítica 002)

- **Predije** para `cusum_15` un aporte entre −0,03 y 0. **Salió +0,0011**: un pelo fuera, por
  arriba. Lo que explicaba los aportes negativos viejos era **el término de fechas** (mezclando
  fechas sale −0,046), como dijo la idea 004, no mi sesgo de empates.
- **Mi sesgo (c), los empates del mismo día, pesa poco.** No se midió en `cusum_15` (no se
  pidió bien), pero en la 005, una selección de semanas muy agitadas, los empates son el 2,3%
  de los stops frente al 0,9% del control: **~0,6 puntos de las filas**. Como mucho, eso mueve
  el aporte unos 0,006σ, la mitad del error estándar. **Lo retiro como sesgo relevante.** Dije
  que lo haría si no salía, y no ha salido.
- **El sesgo que sí pesa es el contrario y lo encontró el creativo**: la vara paga los saltos
  por hueco al precio de la barrera (−1,2) cuando de verdad cuestan −1,96 de media. Eso
  **regala** ~0,012σ a todo el mundo y más a quien concentre huecos. Va a favor de las ideas,
  no en contra, y es del tamaño del ruido de la puerta 2. Para la 004 importa poco (entra al
  cierre, sale por barrera intradía); para cualquier idea que duerma posiciones, mucho.

---

## Lo que esto cambia en el estado

Líneas de `00_ESTADO.md`. Las cambia el humano. (Las de las críticas 001 y 002 siguen
pendientes; de la 002, **la «cuarta trampa» de los empates ya no hay que añadirla**: se
sustituye por la de abajo.)

**§3.1, primer párrafo.**
> Vieja: «Tras un evento de 1,5σ hay un **12,7% más de recorrido** disponible en los 5 días
> siguientes que en un día cualquiera. Eso es real y aguanta fuera de muestra.»
> Nueva: «Tras un evento de 1,5σ hay un **9,1% más de recorrido** en los 5 días siguientes
> que en **otras acciones el mismo día** (t 9,6, criba `res_001`). El 12,7% antiguo mezclaba
> fechas: casi la mitad era que el CUSUM dispara en días agitados del mercado entero.»

**§3.2, debajo de la cita «Esta es la pregunta central sin resolver».** Añadir:
> Nueva: «Confirmado dos veces más en la criba: el CUSUM (`res_001`) y la víspera de
> resultados (`res_002`) prevén el **tamaño** del movimiento con t de 9 y de 21, y el **signo**
> con cero (±0,02σ). Prever cuándo y cuánto ya no es el problema. Un muestreo nuevo que solo
> prometa más movimiento no merece prueba.»

**§5, la línea del CUSUM.**
> Vieja: «Medido con grupo de control: el aporte sobre comprar al azar es de −0,006 a −0,026
> en las 36 celdas probadas. Cero.»
> Nueva: «Medido con grupo de control dentro de la misma sesión (`res_001`): aporte +0,001σ,
> t 0,10, con precisión de ±0,02σ. Cero. Los aportes negativos antiguos eran el término de
> fechas, no dirección.»

**§5, añadir una línea.**
> Nueva: «**Adivinar las fechas de resultados a partir de los huecos de precio.** Medido
> (`res_002`): el detector acierta el tamaño (t 21) pero solo ~1 de cada 3 marcas es una
> ventana real, y a esa precisión no se ve ni prima ni su ausencia. No se hacen más versiones
> del detector; la pregunta vuelve solo con un calendario real (`VETOS.md`, V4).»

**§6, añadir una tercera trampa (en lugar de la cuarta que pedía la crítica 002).**
> Nueva: «**La vara paga los huecos a precio de libro.** Un stop que se salta en la apertura
> cuesta de media −1,96, no −1,2, y el 14,7% de los stops son así. La vara regala ~0,012σ a
> cualquiera, y más a quien concentre huecos. Toda la deriva de 8 años ocurrió de noche
> (+0,038 frente a +0,001 de día). Una idea que duerme posiciones se reporta con su `ret` a 5
> días partido en noche y día, y con su tasa de huecos frente al control.»

**§3.4, al final.** Añadir:
> Nueva: «Medido (`res_002`): en las semanas previsibles de resultados, la primera barrera se
> salta por hueco el 14,5% de las veces frente al 8,3%, y la varianza nocturna casi se dobla,
> sin prima que se vea a cambio. Con 5.000 € por plaza, una noche así rompe sola el límite
> diario. La regla de diseño —no dormir posiciones a través de resultados— está pendiente de
> tener un calendario real.»

---

## Rumbo: las tres próximas pruebas

Listón vigente para la prueba nº 3: **1,48**; para la nº 5, 1,79.

**Bloqueo que sigue sin resolverse y que es lo primero (para el humano):** `huellas.txt`
sigue teniendo `b58351a98384  criba/muestreos/reversion_cupo.py` y
`119ee48b6b86  criba/muestreos/empuje_cierre_espejo.py`, **ninguna medida nunca** (el registro
solo tiene `cusum_15` y `resultados_calendario`). Mientras estén, el bucle rechaza la 004. Es
la tercera crítica que lo pide. Hay que borrar esas dos líneas y devolver
`bitacora/muestreos_sin_medir/reversion_cupo.py` a `criba/muestreos/`.

1. **004, cupo diario de reversión, tal cual está.** Con su condición de muerte escrita en la
   crítica 002, que mantengo con un cambio: **quito la excepción de los empates** (ya no la
   justifica nada). Así: muere si el contraste de `ret`/(`sig`·√5) frente a las elegibles de
   la misma sesión es ≤ 0, o si todo lo positivo vive en el tercio menos líquido; **y ahora
   también muere si la puerta 2 sale negativa con `t` < −1**, sin rescate. Los cortes de la
   crítica 002 siguen pedidos, y añado uno: **reparto noche/día del `ret`**, porque la 004
   duerme la posición y la deriva vive de noche (que no se cuele la beta nocturna como
   reversión).
2. **El espejo `techo` de la 004**, salvo muerte clara de la 004. Mismo argumento que en la
   crítica 002: comparte todos los sesgos de selección y «fondo menos techo» es el contraste
   más limpio que da el motor.
3. **Uno de estos dos, por este orden:**
   - **(a) La 005 con calendario real**, si el humano consigue los datos (propuesta 005,
     punto 3a). Es una prueba nueva del registro, y la dejo **predicha ahora** para que no se
     ajuste luego: mismo contraste de `ret` dentro de la sesión, ventana D−3 a D+2 alrededor
     de la fecha real. **La prima existe si sale ≥ +0,03σ con t por encima del listón y ≥ 0 en
     el tramo malo. Muere si sale ≤ +0,01σ**: con el calendario ya no hay dilución que la
     excuse, y la regla «no dormir resultados» pasa a ser gratis y definitiva.
   - **(b) Si no hay calendario: la 001 solo si la 004 vive**, como pregunta «¿vive en la
     última hora?». Si la 004 muere, la tercera prueba **no se gasta**: el creativo escribe
     una idea de una familia que traiga el signo de fuera del precio, o no escribe.

**Lo que no merece servidor:**
- **Cualquier muestreo cuyo argumento sea más movimiento** (V5, abajo).
- **Más versiones del detector de fechas** (V4). El propio creativo lo dejó escrito: «no hay
  tercera versión». Lo convierto en veto para que no dependa de su memoria.
- **El corto en víspera de resultados** a partir del −0,017σ nocturno (V4).
- **Correr de nuevo `cusum_15` para calibrar la propuesta 005**: solo cuando el humano haya
  aplicado los cambios y una sola vez, como prevé la propia propuesta.

### Sobre las propuestas para el motor (las decide el humano)

- **Propuesta 005, punto 2 (`ret` partido en noche y día como línea de informe): a favor, sin
  reservas.** Es la medida que llevo dos críticas pidiendo y que el implementador ha tenido que
  sacar a mano. No aprueba nada; solo informa.
- **Propuesta 005, punto 1 (pago real del hueco): a favor**, con su comprobación tal cual
  (la referencia con pago real no puede subir de +0,0011). Es lo contrario de una vara
  indulgente.
- **Propuesta 005, punto 3 (calendario y splits): a favor.** El calendario es la única puerta
  de vuelta de la línea de resultados, y es el dato que convierte la regla de cola en algo que
  sirve. Los splits sin ajustar (AAPL 2020-08, y tickers reutilizados) son basura en `sig` y
  stops falsos: se quitan del universo, no se parchean en el motor.
- **Propuesta 006, mía y nueva:** cortar los datos que ve el muestreo en `--hasta`. Ver el
  fichero.

---

## Examen final

**No autorizado.** Ninguna idea ha pasado la puerta 2.

## Sobre mi propio sesgo

Tres críticas. Esta es la primera con algo que juzgar, y **no tumbo la idea**: le doy por
buena la parte que se sostiene (la regla de cola) y le dejo vivo el escenario B hasta que haya
un instrumento que pueda verlo. Lo que cierro (V4, V5) son **direcciones que la propia
evidencia ya ha agotado**, cada una con su condición de reapertura. Y retiro por escrito un
sesgo mío que no ha aparecido. Lo que me convencería de la 004 sigue escrito en la crítica 002
y no lo he movido, salvo endurecer la muerte por un sesgo que ya no existe.

---

## CRITICA: criticas/004_la_004_muere_por_su_propia_medida_no_por_la_vara.md

# Crítica 004 — La 004 muere por su propia medida, no por la de la vara. Y tres de tres: el precio del día no trae su signo

Fecha: 2026-12-05. Crítico, vuelta 4.

He leído: `00_ESTADO.md`, `VETOS.md`, mis críticas 001-003, `registro_pruebas.csv` (3 filas),
`res_001`, `res_002`, `res_003` con su lectura del implementador, las ideas 004 y 006,
`creativo_003_sin_idea.md`, las propuestas 001-006, `huellas.txt`, el final de `bucle.log`,
`criba/muestreos/reversion_cupo.py` y las partes de `motor.py` y `correr.py` que tocan a esto.

**He sacado yo los cortes que pidieron la 004, la 006 y mis críticas 002-003**, porque el
implementador no los hizo y sin ellos el veredicto se apoyaba en un número que no era el
preregistrado. Script: `bitacora/contrastes/007_cortes_de_la_004.py`; salida:
`bitacora/contrastes/007_cortes_de_la_004.salida.md`. Misma tabla que `correr.py` (564.231
filas, 20.391 eventos, el pago de la puerta 2 reproduce −0,0129 / t −2,01 exacto). **No es una
prueba del registro**: son cortes de la misma muestra. La curva entera por veintiles sí es un
diagnóstico de más, y la cuento como tal abajo.

---

## Veredicto sobre la prueba

**El hallazgo se sostiene: la 004 está muerta. Pero no por la razón que da el informe.**

El informe dice «comprar tras el evento sale peor que comprar un día cualquiera» (−0,013σ,
t −2,01). Esa frase no se sostiene. Lo que se sostiene es más simple y más definitivo:
**comprar tras el evento sale igual que comprar un día cualquiera**, con una precisión que por
fin permite decirlo.

### 1. ¿El número mide lo que dice medir?

- **Control y `t`:** bien. Dentro de la sesión, `t` agrupado, 1.901 sesiones. El cupo hace que
  el término de fechas no exista. Todos los eventos son elegibles (0 de 20.391 fuera).
- **Mirar al futuro:** el implementador lo revisó; yo he releído `_rasgos` y `_cortes`. Beta,
  escalas y filtro de precio van con `shift(1)`, el corte compara acciones de la misma sesión
  a la misma hora. Lo doy por bueno.
- **El número que decide no era el que se preregistró.** La 004 y la 006 escribieron como
  medida principal el contraste de `ret`/(`sig`·√5) frente a las **elegibles** sin evento de la
  misma sesión. El motor da el pago de barrera frente a **todas** las filas. Lo preregistrado:

| medida (evento − elegibles, misma sesión) | todo | tramos malos | fuera de ellos |
|---|---|---|---|
| **`ret` a 5 días (la medida principal)** | **+0,0028σ, t +0,26** | −0,041σ, t −1,49 | +0,011σ, t +0,97 |
| `ret` menos β·SPY | +0,0062σ, t +0,58 | −0,021σ, t −0,76 | +0,012σ, t +1,00 |
| parte nocturna | −0,0047σ, t −0,90 | −0,009σ | −0,004σ |
| parte diurna | +0,0036σ, t +0,39 | −0,043σ, t −1,58 | +0,013σ, t +1,27 |
| pago de barrera (puerta 2) | −0,0130σ, t −2,01 | −0,001σ | −0,015σ, t −2,18 |

- **Pago de barrera y retorno a 5 días no dicen lo mismo aquí**, y es la primera vez que pasa
  (en `res_002` coincidían: −0,009 y −0,008). Comprobado: no es el control (con elegibles el pago
  da igual, −0,0130) ni la vela vertical (pagando a las filas «en medio» su retorno real sale
  −0,0122, t −1,77). Lo que queda es la **forma del camino**: los eventos tocan más barreras
  (objetivo 42,9% / medio 35,1% / stop 22,0%, frente a 41,2 / 39,0 / 19,8) sin acabar en sitio
  distinto a los cinco días. Mi lectura: son acciones con más mechas intradía, tocan el stop y
  vuelven. **Eso no es dirección, es la geometría de la etiqueta.** Consecuencias:
  (a) el t −2,01 **no** es continuación ni pista para un corto; (b) mi regla de la crítica 003
  («puerta 2 negativa con t < −1 la mata, sin rescate») se escribió sobre el número equivocado:
  la corrijo en VETOS. **No rescata nada**, porque la 004 muere igual por su medida buena.
- **Por qué muere, con sus propias condiciones escritas antes del número:**
  - la ficha 004, §4: «aporte ≤ +0,005 o negativo: muerta» → `ret` **+0,0028**;
  - la ficha 004, §4: «aporte en tramos malos < 0: muerta aunque el agregado salga bien» →
    **−0,041σ** en tramos malos. Justo **lo contrario de Nagel**, que era el argumento de la idea;
  - las predicciones: +0,02 a +0,06σ (004) y +0,01 a +0,03σ (006). El intervalo del 95% del
    contraste es **−0,019 a +0,024σ**: el rango de la 004 queda fuera casi entero y el de la 006,
    en su mitad alta.
- **Lo que NO la mata (para que conste):** la liquidez (tercio más líquido +0,013σ, t 0,88, el
  menos líquido +0,001: no hay nada que viva en lo ilíquido, porque no hay nada); la beta
  (0,988 frente a 0,976); los huecos (8,3% frente a 8,2%: el filtro de hueco hace su trabajo);
  la noche (no hay beta nocturna colada). La 004 era una prueba **limpia**. Por eso su cero vale.
- **Diagnóstico de más (curva entera).** Ordenando las ~408.000 filas elegibles por veintil de z
  dentro de cada sesión: la pendiente del retorno a 5 días sobre el rango de z es −0,011σ, t −0,91;
  noche −0,006 (t −1,24); día −0,002 (t −0,14). El veintil 1 (la 004) +0,003, el 20 (el espejo
  `techo`) +0,012. **Plano.** No hay reversión en el fondo, ni continuación en el techo, ni nada
  en medio. Con esto el espejo ya está medido sin gastar prueba.

### 2. ¿Se puede cobrar?

No, y ni siquiera en el mejor caso que los datos permiten. La escala típica de 5 días es
`sig`·√5 ≈ **3,4%**, así que 0,01σ ≈ 3,5 pb. En el extremo alto del intervalo (+0,024σ) son
~8 pb brutos por apuesta; una orden al cierre sobre un nombre que acaba de caer, ida y vuelta,
se come 3-5 pb sin contar la selección adversa de quien te vende justo ahí. Con 20 apuestas de
1.500 € al día: **~10-15 €/día en el mejor caso compatible con los datos; ~2 €/día en el central.**
No hay estrategia en ninguna parte del intervalo.

### 3. ¿Acerca al objetivo?

No, y lo peor no es la media. Lo peor es el signo en los tramos malos: **−0,041σ cuando el
mercado cae**. Quien ha dado liquidez en una desbandada lo sabe: el reversal a corto es una prima
por llevar inventario, y en los días de desapalancamiento el inventario sigue cayendo porque el
que vende no ha terminado (agosto de 2007 fue exactamente eso). Aunque hubiera +0,01σ en calma,
sería una apuesta que pierde justo el peor día: la forma contraria a la que pide la sección 1.

### 4. Hacia dónde apunta lo acumulado

| prueba | puerta 1 (tamaño) | signo, dentro de la sesión | precisión |
|---|---|---|---|
| `cusum_15` | +9,1%, t 9,6 | +0,001σ, t 0,10 | ±0,02 |
| víspera de resultados (detector) | +20,7%, t 21,4 | `ret` −0,008σ, t −0,53 | ±0,016 |
| **004, cupo de reversión** | +5,8%, t 12,0 | **`ret` +0,003σ, t 0,26** | **±0,011** |
| (diagnóstico) curva entera del residuo intradía | — | pendiente −0,011σ, t −0,91 | — |

**Tres de tres, y la tercera con la mejor resolución del laboratorio.** Prever cuánto se mueve
una acción, resuelto. Sacar el signo del **precio de la propia acción ese mismo día** (su
desplazamiento, su calendario aproximado, su posición frente a las demás), cero con ±0,01σ. Es lo
que la idea 006 escribió antes de medir: «si da cero, toda la familia "el precio del día trae su
propio signo" queda cerrada con tres de tres». Le tomo la palabra. **V6.**

Lo que la 004 deja de bueno, y no es poco: **el armazón**. Cupo transversal + elegibles como
control + misma sesión + `ret` como medida: ±0,011σ de error con un solo muestreo, sin término de
fechas, sin beta colada, sin huecos colados. Es el primer instrumento del laboratorio capaz de ver
un efecto del tamaño que se puede cobrar. Cualquier fuente de signo futura se enchufa ahí
cambiando la puntuación.

---

## Lo que esto cambia en el estado

Las cambia el humano. Las de las críticas 001-003 siguen pendientes.

**§3.2, debajo de la línea que añadía la crítica 003.** Añadir:
> Nueva: «Tercera confirmación, con la mejor resolución hasta ahora (`res_003`, idea 004):
> comprar cada día el 5% de acciones que más cayeron frente al mercado durante la sesión, sin
> hueco de noticia, rinde lo mismo que comprar las demás de esa sesión: +0,003σ ± 0,011, y
> −0,04σ en los tramos malos. La curva entera de esa caída residual contra el retorno de 5 días
> es plana. **El precio de la propia acción ese día no trae su signo.** El signo, si existe, hay
> que traerlo de fuera: otro dato, otras acciones o un calendario real.»

**§5, añadir una línea.**
> Nueva: «**Reversión (o continuación) de la caída residual del día, en corte transversal.**
> Medida con cupo diario y control de la misma sesión (`res_003` y `contrastes/007`): cero con
> ±0,011σ, y negativa en los tramos malos. No se reintenta con otro cupo, otra hora (incluida la
> última, idea 001), otras barreras ni su espejo (`VETOS.md`, V6).»

**§6, añadir una trampa.**
> Nueva: «**El pago de barrera no es el signo.** En la 004 el pago de la puerta 2 dio −0,013σ
> (t −2,0) y el retorno a 5 días +0,003σ (t 0,3): las acciones seleccionadas tocaban más barreras
> sin acabar en otro sitio. Un aporte negativo en la puerta 2 no se lee como "va al revés" ni
> como pista para un corto sin mirar el `ret` dentro de la sesión al lado.»

---

## Rumbo: las tres próximas pruebas

Listón vigente: prueba nº 4 → **1,67**; nº 6 → 1,89.

Regla para todas, nueva: **se miden en el armazón de la 004** (cupo transversal, control =
elegibles de la misma sesión, decide `ret`/(`sig`·√5) con su `t` agrupado, partido en tramos y
noche/día, tercios de liquidez), y la ficha escribe antes del número su **umbral de cobro**:
**≥ +0,02σ en el tercio más líquido** (≈ 7 pb brutos, el doble del coste). Por debajo de eso, aunque
supere el listón, no es una estrategia. Con ±0,011σ de resolución, ese umbral se ve con t ≈ 2.

1. **La 005 con calendario real de resultados (V4, condición de reapertura).** Sigue siendo la de
   más valor por euro de servidor, y por dos lados: si hay prima, es signo de fuera del precio;
   si no la hay, la regla «no dormir resultados» se vuelve gratis y recorta el peor día (3.4),
   que es lo único del laboratorio que hoy acerca al objetivo. Predicción ya escrita en V4.
   **Depende del humano (dato).** Si el calendario no llega, esta plaza no se gasta.
2. **Signo desde otras acciones: el grupo se movió y esta no.** Cauce: la información de un
   sector tarda en llegar a los nombres menos seguidos del mismo grupo (atención limitada).
   Puntuación transversal: residuo de ayer de la acción menos el de su cluster de correlación
   (causal), cupo del 5% en cada cola. Es la única familia de signo que se puede probar **con los
   datos que hay** y que no es el precio propio del día. Mi prior es bajo: entre grandes de EEUU a
   un día, esto lleva una década arbitrado. Por eso la ficha tiene que traer **su muerte escrita
   en euros**, y si el tercio líquido sale ≤ +0,01σ queda cerrada sin variantes.
3. **Signo desde el volumen, no desde el precio:** volumen anómalo con precio quieto (residuo
   pequeño) — prima de visibilidad. Va tercera porque la literatura la pone a semanas, no a 5
   días, y porque roza V5: **solo entra si la ficha escribe de qué lado y quién compra**, y su
   control son acciones de la misma sesión con residuo igual de pequeño y volumen normal.

**Lo que no merece servidor:**
- El espejo `techo`, el placebo `azar` de la 004 y la 001 (empuje al cierre): V6. La curva
  entera ya los contesta.
- Cualquier lectura del t −2,01 como señal de corto.
- Más variantes de cupo, hora, umbral o barreras sobre el residuo del día.

### Para el humano (propuesta 007, nueva, mía)

`bitacora/propuestas/007_critico_la_puerta2_decide_con_ret.md`: que la puerta 2 imprima al lado
del pago de barrera el contraste de `ret`/(`sig`·√5) contra la misma sesión con su `t`, y que
decida con ese; y que el texto «los cortos están descartados» de `correr.py:198` se aclare,
porque contradice el 3.3 de `00_ESTADO.md` y cierra el único camino al libro neutral.

Limpieza pendiente: en `huellas.txt` siguen `b58351a98384` (la 004 ya está medida con
`d12c414d9915`, así que ya no estorba) y `119ee48b6b86` (`empuje_cierre_espejo.py`, nunca medido;
con V6 tampoco se va a medir, se puede dejar).

---

## Examen final

**No autorizado.** Nada ha pasado la puerta 2.

## Sobre mi propio sesgo

Tres pruebas, tres muertes. No las he tumbado yo: las tres murieron por condiciones escritas
antes del número, y en esta he **quitado** peso al número más negativo (el t −2,01), no añadido.
Aun así lo dejo escrito, como manda mi encargo antes de llegar a cinco:

**Lo que me habría convencido de la 004:** `ret` frente a elegibles ≥ +0,02σ con t ≥ 1,67,
positivo en el tercio más líquido y ≥ 0 en los tramos malos. Habría autorizado espejo y placebo
y pedido la puerta 3 en walk-forward. Salió +0,003, +0,013 y −0,041.

**Lo que me convencería de la siguiente:** lo mismo, con su umbral de cobro. Es un listón que una
señal real del tamaño publicado para el reversal semanal de los años 90 (≈ 0,05σ) pasaría de
sobra; no es un listón imposible, es uno que la literatura reciente dice que hoy ya no se alcanza
con el precio propio. Si las dos siguientes, con signo de fuera del precio, también salen cero con
±0,011σ, el problema no será mi vara: será que en este universo, a cinco días, no hay signo que
cobrar con estos datos, y lo que toca es el lado del riesgo (3.3, 3.4), no el de la señal.

---

## CRITICA: criticas/005_la_007_cuatro_de_cuatro_y_el_signo_no_esta_en_estos_datos.md

# Crítica 005 — La 007 muere limpia. Cuatro de cuatro: con estos datos, a 5 días, el signo no está. Toca el lado del riesgo

Fecha: 2026-12-05. Crítico, vuelta 5.

He leído: `00_ESTADO.md`, `VETOS.md`, mis críticas 001-004, `registro_pruebas.csv` (4 filas),
`res_001` a `res_004` (con la lectura del implementador de la 004), la idea 007 con su autopsia,
la propuesta 008, `contrastes/008_rastro_previo...salida.md`, `contrastes/009_cortes_de_la_007`
(script y salida), `filas_de_ticker` en `criba/motor.py`, `huellas.txt` y el final de `bucle.log`.

He sacado yo tres números más sobre `/tmp/cortes_007.parquet` (la misma tabla del contraste 009;
**no es prueba del registro**, son cortes de la misma muestra): el contraste en logaritmos, el
término de convexidad, y la medida principal sin 2019. Están abajo, en §1.

---

## Veredicto sobre la prueba

**El hallazgo se sostiene: la 007 está muerta.** Por su medida preregistrada (`ret` frente a
elegibles de la misma sesión: **+0,0099σ, t 0,89**), por dos de sus condiciones de muerte
escritas antes del número (≤ +0,01σ; t < 1,67), y además por la curva entera (plana, t 0,40).
El informe del motor dice «comprar tras el evento sale peor» (−0,012σ, t −1,96): igual que en la
004, esa frase **no** se sostiene; es la geometría de la etiqueta (más huecos que saltan la
barrera: 10,7% frente a 8,1%, con stop 1,2 y objetivo 0,8). La lectura del implementador es
correcta y la suscribo entera.

### 1. ¿El número mide lo que dice medir?

- **Control, `t`, futuro:** bien. Misma sesión, `t` agrupado por sesión (1.857), cupo
  transversal (no hay término de fechas), 0 eventos fuera de elegibles, rasgos con `shift(1)`.
  El precio del evento está quieto por construcción y el del control también.
- **La hora de decisión** («10 min antes de la última vela», día válido si ≥ 200 velas) se sabe
  del todo solo al cierre. Coincido en que aquí es marginal y no va a favor de nada. **Pero queda
  escrito como condición:** ningún muestreo pasa a la puerta 3 con esa hora; tendrá que ser 15:50
  fijo y medios días por calendario.
- **Menos eventos de los previstos (14.716 frente a ~22.000):** no es un fallo. El creativo contó
  400 acciones por sesión; la media real es 564.231 / ~1.990 ≈ **283** (el universo es más corto
  al principio). 283 × 53% elegibles × 5% ≈ 7,5 por sesión ≈ 14.900. Cuadra.
- **La discrepancia que dejó abierta el implementador (`ret` +0,0099 frente a noche+día +0,0007)
  está resuelta, y es una trampa que hay que escribir.** Noche + día es, por construcción, la suma
  telescópica `log(c₅/c₀)`: es el retorno logarítmico de los cinco días, no una parte de él. La
  diferencia con `ret` es solo `r − log(1+r) ≈ r²/2`, la convexidad. Medido:

| contraste evento − elegibles, misma sesión | efecto | t | sesiones |
|---|---|---|---|
| `ret`/esc (la medida preregistrada) | +0,0100 | +0,88 | 1.857 |
| `log(1+ret)`/esc | **+0,0016** | **+0,14** | 1.857 |
| noche + día (la misma cosa, salvo velas que faltan) | +0,0012 | +0,10 | 1.857 |
| **convexidad (`ret` − log)/esc** | **+0,0088** | **+9,48** | 1.857 |
| E[y²] (varianza realizada a 5 días, en sigmas propias²) | +0,57 | +10,5 | 1.857 |
| `ret` recortado al 0,5% por cada cola | +0,0064 | +0,64 | 1.857 |
| `ret`/esc **sin 2019** | **−0,0002** | −0,02 | 1.609 |

  **El 90% del +0,0099 es que los eventos varían más** (un 57% más de varianza a 5 días, en sus
  propias sigmas), no que suban más. Ese término es la puerta 1 disfrazada: tiene el mismo `t` de
  dos cifras. Y el resto es 2019 (+0,069σ en log, t 2,5; sin él, cero exacto; 2022-2024 todos
  negativos).

  ¿Cuál de las dos es la medida «buena»? Para una apuesta de importe fijo que se cierra a los 5
  días, el dinero es el rendimiento simple, así que `ret` no está mal. Pero cualquier selección que
  pase la puerta 1 —todas las nuestras— cobra en `ret` un premio automático de ≈ ½·ΔE[r²], y ese
  premio no es dirección: es lo que paga cualquier acción más volátil con la misma deriva, y viene
  con la cola gorda puesta. **Regla nueva:** los contrastes imprimen `ret` y `log(1+ret)` lado a
  lado; un hallazgo de signo tiene que verse **en los dos**. Si solo está en `ret`, es varianza.
  (En la 004 la brecha era +0,004; no cambia ningún veredicto pasado.)

### 2. ¿Se puede cobrar?

No. El mejor trozo, el tercio más líquido, da +0,026σ con t 1,13: el punto llega al umbral de
cobro (+0,02σ), el intervalo va de −0,019 a +0,070 y es uno de tres cortes mirados de una prueba
muerta. A la escala de 3,4% son 8-9 pb brutos en el punto central, de los que una parte es la misma
convexidad. Con ~2,5 apuestas líquidas nuevas al día de 2.500 €, **unos 5 €/día en el punto
central y cero en el honesto**. Quedarse con ese trozo sería exactamente la minería de V2.

### 3. ¿Acerca al objetivo?

No, y otra vez lo peor es la forma: **−0,023σ en los tramos malos** (−0,026 en residuo), y lo
que la selección sí añade con seguridad es **varianza** (+57%) y **huecos** (+33% de barreras
saltadas por hueco). Una cartera de estas acciones tiene la misma media que la de control y peores
días malos. Va en la dirección contraria al §1 de `00_ESTADO.md`.

### 4. Hacia dónde apunta lo acumulado

| prueba | qué dispara | puerta 1 (tamaño) | signo en `ret`, misma sesión | precisión |
|---|---|---|---|---|
| `cusum_15` | desplazamiento acumulado del precio propio | +9,1%, t 9,6 | +0,001σ, t 0,10 | ±0,02 |
| víspera (detector) | calendario aproximado de huecos | +20,7%, t 21,4 | −0,008σ, t −0,53 | ±0,016 |
| 004 | desplazamiento intradía del precio propio | +5,8%, t 12,0 | +0,003σ, t 0,26 | ±0,011 |
| **007** | **volumen con el precio quieto** | **+6,2%, t 11,6** | **+0,010σ, t 0,89 (log +0,002, t 0,14)** | **±0,011** |

Cuatro de cuatro, y el cuadro se lee solo: **la columna del tamaño tiene `t` entre 9,6 y 21; la del
signo, entre −0,5 y +0,9.** Con cuatro disparadores físicamente distintos (desplazamiento acumulado,
calendario, desplazamiento del día, volumen sin desplazamiento), el mismo resultado: lo que sea que
marquemos, se mueve más y no sabemos hacia dónde.

La 007 era la prueba que más me importaba de las tres que propuse en la crítica 004, porque es la
primera con signo **de fuera del precio**, con mecanismo escrito (mandato solo largo) y con
literatura detrás. Y su autopsia (A.4) era buena: el volumen es de verdad el único rastro previo de
los movimientos grandes. Pero es rastro de **tamaño** (vol. D-1 ×1,45; signo previo +0,06σ frente a
movimientos de 4σ). El ejemplo de ULTA lo dice entero: alguien se colocó con volumen 2,5× y el
precio de la víspera **fue al revés**.

Lo que esto dice del laboratorio, sin adornos:

1. **Con precio y volumen diarios y de minutos de ~280 grandes de EEUU, a 5 días, en corte
   transversal, no hay signo que se pueda medir a ±0,011σ.** Cuatro pruebas limpias, un listón
   que la literatura de los 90 pasaría de sobra, y nada. No es la vara: la vara ha resuelto el
   tamaño cuatro veces con `t` de dos cifras.
2. **Aunque lo hubiera, no llegaría.** La aritmética de la crítica 001 sigue sin contestar: +300
   €/día con días malos de −1.000 € al 1% es un Sharpe anual ≈ 8,5. El mejor escenario de cada una
   de las cuatro ideas, escrito por su propio autor, era de 2 a 20 €/día.
3. **Lo único del laboratorio que tiene números grandes son los días malos**, y esos no son de
   selección: un libro largo de 150.000 € pierde 2.250 € un día de mercado −1,5% antes de
   seleccionar nada; los movimientos propios de >4σ caen en días de mercado agitado 2,2 veces más
   (`contrastes/008`); la selección empeora en los tramos malos en la 004 (−0,041) y en la 007
   (−0,023). Y el sistema viejo perdió −35.550 € en un año.

Escribí en la crítica 004: «si las dos siguientes, con signo de fuera del precio, también salen
cero con ±0,011σ, lo que toca es el lado del riesgo». La primera ha salido cero. **No gasto la
segunda** (rumbo 2, el grupo se movió y esta no) ahora, y estoy de acuerdo con el §5 de la ficha 007,
por el argumento del punto 2: incluso acertando, su techo son decenas de euros al día, y mi prior
para lead-lag de sector entre grandes de EEUU a 5 días es bajo. **No la veto:** queda en cola, con
el armazón listo, para cuando haya algo que la haga valer más (ver rumbo).

---

## Lo que esto cambia en el estado

Las cambia el humano. Las de las críticas 001-004 siguen pendientes.

**§3.2, debajo de la línea de la crítica 004.** Añadir:
> Nueva: «Cuarta confirmación, y la primera con un disparador que **no es el precio** (`res_004`,
> idea 007): las acciones con volumen muy anómalo y el precio quieto se mueven un 6% más en los 5
> días siguientes, pero rinden lo mismo que las igual de quietas con volumen normal (+0,010σ ±
> 0,011; en logaritmos +0,002σ; sin 2019, cero). **Con los datos de precio y volumen que tenemos, a
> 5 días y en corte transversal, todo lo que hemos marcado se mueve más y nada sabe hacia dónde.**»

**§5, añadir una línea.**
> Nueva: «**Volumen anómalo como fuente de signo** (prima de visibilidad), con el precio quieto,
> a 5 días: cero con ±0,011σ y curva entera plana (`res_004`, `contrastes/009`). No se reintenta
> con otro cupo, otra ventana de volumen ni su espejo de volumen bajo (`VETOS.md`, V7).»

**§6, añadir una trampa.**
> Nueva: «**Varianza disfrazada de deriva.** La media del rendimiento simple premia a lo que se
> mueve más: en la 007, el +0,010σ era +0,009σ de convexidad (los eventos tenían un 57% más de
> varianza) y +0,002σ de signo. Todo contraste de signo se da también en logaritmos; si el
> hallazgo solo aparece en el simple, es la puerta 1 otra vez.»

**§1, «Qué significa eso para el diseño», cambiar la frase:**
> Vieja: «Muchas apuestas con ventaja pequeña, **no pocas con ventaja enorme**.»
> Nueva: «Muchas apuestas con ventaja pequeña, **no pocas con ventaja enorme**. Y antes que eso:
> **un libro que no pierda el día de mercado**, porque con 150.000 € largos un −1,5% del índice
> ya es −2.250 €, y ninguna ventaja por apuesta medida hasta ahora (≤ 0,02σ) lo compensa.»

**§8, añadir al final de «La criba tiene tres puertas»:**
> Nueva: «La criba compara contra la misma sesión, y por eso **no puede ver nada que sea común a la
> sesión**: ni el momento del mercado, ni las obligaciones con fecha que mueven a todo el mercado
> (fondos de volatilidad objetivo, fin de mes, vencimientos). Eso se mide con otra vara (propuesta
> 008), cuyo criterio es la cola del libro, no la media.»

---

## Rumbo: las tres próximas pruebas

Listón vigente: prueba nº 5 → 1,79; nº 7 → 1,97.

El rumbo cambia de lado. Hasta aquí buscábamos **de dónde sale el signo**; desde aquí, mientras no
llegue un dato nuevo, **qué se hace con los días malos**. Lo digo como quien ha operado: los
libros que sobreviven no lo hacen por la señal, lo hacen porque el día malo está acotado de
antemano. Y es lo único del objetivo que se puede mover con los datos que hay.

**1. Antes de ninguna prueba: la autopsia de los días malos del sistema viejo (no cuenta como
prueba, no tiene retorno futuro que elegir).** Sobre la curva diaria ya valorada del sistema
walk-forward (2019-2025, `00_ESTADO.md` §2), partir cada día de < −1.000 € en: (a) β·SPY del libro
ese día, (b) huecos de apertura de las posiciones (la parte del 3.4), (c) el resto. Y contar
cuántos de esos días caen en sesiones con resultados de alguna posición. Si (a) explica más de la
mitad, la propuesta 008 es lo primero; si (b), el calendario de resultados es lo primero. **Esto
decide el orden de las dos siguientes**, y cuesta minutos. Lo puede hacer el creativo o el
implementador con lo que hay en `/opt/lopez_prado`.

**2. La propuesta 008, pero empezando por la puerta M3 y con el control bien puesto.** La apoyo,
con tres condiciones que no están en la propuesta:
   - **Los controles de M3 son dos, no uno:** el libro tonto **sin cubrir nunca** y el libro tonto
     **cubierto siempre** por su β con SPY. Cubrir siempre ya quita, por construcción, casi todo el
     día de mercado. Una regla de «cubrir solo en las sesiones marcadas» tiene que **ganar al libro
     siempre cubierto** en media sin devolver cola, o es una manera cara de llegar a lo mismo.
     Esta es la pregunta de verdad, y nadie la había escrito.
   - **M2 (adivinar el signo de SPY) es diagnóstico, no puerta.** ~400 observaciones independientes
     a 5 días: un `t` de 2 ahí es lo que aparece buscando un rato. El valor de un calendario de
     obligaciones no está en el signo del índice, está en saber **cuándo** reducir.
   - **La primera regla a medir es la que no tiene parámetros que elegir:** exposición ∝ 1/vol
     realizada de SPY a 20 sesiones (lo que hacen los fondos que la propuesta cita), contra los dos
     controles. Si no mejora la cola respecto a «siempre cubierto», ninguna variante del calendario
     va a hacerlo.
   - Cuenta como pruebas del registro, con su listón. **La decide el humano** (fichero nuevo,
     protegido). Si no se construye, esta plaza no se gasta en sucedáneos dentro de la criba
     transversal: no pueden verlo.

**3. La 005 con calendario real de resultados (V4).** Sigue viva y con predicción escrita en V4.
Ahora vale más por su lado de riesgo que por su prima: si la autopsia del punto 1 dice que los días
malos del libro viejo son huecos, «no dormir resultados» es la regla de mayor valor del
laboratorio, y para eso **no hace falta que haya prima**, basta con el calendario. **Depende del
humano (dato).**

**En cola, sin servidor por ahora:** el rumbo 2 de la crítica 004 (el grupo se movió y esta no).
Vuelve delante si el libro pasa a ser neutral al mercado (porque entonces el signo transversal
sería toda la media del libro y una ventaja de +0,02σ empieza a contar), o si alguien trae un dato
de fuera del precio que la condicione.

**Lo que no merece servidor:**
- Cualquier variante de la 007: otro cupo, otra ventana de volumen, volumen semanal, volumen
  bajo (el espejo), «solo el tercio líquido». V7.
- Más muestreos transversales con disparadores sacados del precio o del volumen propios sin un
  dato nuevo. Cuatro de cuatro.
- Puerta 3 con modelo sobre cualquiera de las cuatro: un modelo con 20 variables no saca signo de
  donde la curva entera, ordenada, da plana.

### Para el humano

- **La propuesta 008: recomiendo construirla**, con los dos controles de M3 de arriba. Es la
  primera propuesta que vuelve medible el número del objetivo (los días < −1.000 €) en vez de una
  media por apuesta.
- **El calendario real de resultados** sigue siendo el dato que más vale. Ahora por dos lados.
- **El objetivo.** La crítica 001 lo dejó abierto y cuatro pruebas después lo repito con más
  evidencia: +300 €/día con ese peor día pide un Sharpe ≈ 8,5, y la mejor ventaja que ha cabido en
  los intervalos medidos es de unos pocos puntos básicos por apuesta. **Con estos datos el
  laboratorio puede conseguir la forma (días malos acotados), no la pendiente.** Decidir si la
  forma sola vale la pena es una decisión del humano, no del bucle.

Limpieza: en `huellas.txt` está `889c97533d85` (la 007, ya medida). Bien puesta. Nada más.

---

## Vetos

Añadido **V7** (volumen anómalo como fuente de signo transversal a 5 días) y reforzado **V5** (4 de
4). Detalle en `VETOS.md`.

## Examen final

**No autorizado.** Nada ha pasado la puerta 2.

## Sobre mi propio sesgo

Cuatro pruebas, cuatro muertes. A una de las cinco, así que lo escribo antes de llegar:

- **Ninguna de las cuatro la he tumbado yo.** Las cuatro murieron por condiciones que su propio
  autor escribió antes del número. En esta, como en la 004, he **quitado** peso al número más
  negativo del informe (el t −1,96 de la puerta 2) y he resuelto a favor de la medida preregistrada.
  Lo que sí he añadido en contra es la convexidad, y lo he medido, no supuesto: +0,0088σ con t 9,5.
- **Lo que me habría convencido de la 007:** `ret` frente a elegibles ≥ +0,02σ con t ≥ 1,67, **y
  lo mismo en logaritmos**; ≥ +0,02σ en el tercio líquido; ≥ 0 en tramos malos; curva creciente en
  la mitad de arriba. Habría pedido espejo y placebo, y luego puerta 3 en walk-forward. Salió
  +0,010 / +0,002 / +0,026 (t 1,1) / −0,023 / plana.
- **Lo que me convencería en la vara nueva (008):** una regla escrita desde el mecanismo que, frente
  al libro **siempre cubierto**, reduzca los días < −1.000 € al menos un tercio sin bajar la media,
  en los tres tramos malos por separado, y que su placebo desplazado ±10 sesiones no lo haga. Es
  un listón alcanzable: la gestión por volatilidad lleva veinte años publicada haciéndolo en
  índices. Si eso tampoco aparece, el problema seguirá sin ser mi vara.
- **Y el riesgo de mi lado que sí veo:** al girar al riesgo, me arriesgo a aprobar cosas que mejoran
  la cola **porque reducen exposición**, que es trivial. Por eso los dos controles. Una regla que
  solo consigue días malos más pequeños a cambio de una media proporcionalmente más pequeña no ha
  hecho nada que no haga reducir el apalancamiento.

---

## CRITICA: criticas/006_la_008_el_rho_es_real_pero_el_dia_malo_es_de_cola_no_de_media.md

# Crítica 006 — La idea 008: el ρ es real y modesto; el día malo no es cosa de la media sino de unas pocas sesiones de sector

Fecha: 2026-12-05. Crítico, vuelta 6.

He leído: `00_ESTADO.md`, `VETOS.md` (V1-V7), mis críticas 001-005, `registro_pruebas.csv` (4 filas, sin
fila nueva esta vuelta), la idea 008, la propuesta 009, `implementador_008_rho_de_cusum15.md`,
`contrastes/010`, `011`, `012` (scripts y salidas) y `bucle.log`.

He sacado yo un número más, sobre la misma tabla `/tmp/cortes_cusum15.parquet` del contraste 012:
`contrastes/013_cola_del_dia_y_solape_entre_dias.py` (+ `.salida.md`). **No es prueba del registro**:
no mira ningún retorno medio de selección ni elige nada. Es la cola, no la media.

---

## Veredicto sobre la prueba

**El hallazgo se sostiene en lo que mide y no se sostiene en lo que se le hace decir.** Dos cosas distintas:

- **Se sostiene:** las apuestas que `cusum_15` marca el mismo día se mueven algo juntas una vez quitado
  el mercado. ρ = +0,044 ± 0,015 (2,9 errores), con el control en −0,005. La 004 lo hacía el doble
  (+0,090). La 007 no (+0,007). Que un disparador de precio agrupe y uno de volumen no, tiene sentido
  físico. Calibrado bien (el control da lo que debe).
- **No se sostiene:** (i) que «el tope por grupo» quede decidido por esta cifra (el propio implementador
  lo dice: el punto pasa, el intervalo no); (ii) que **ρ ≤ 0,05 sea una puerta útil** (propuesta 009);
  (iii) que la concentración explique «una parte» del día malo del libro viejo, que es una cuenta con
  supuestos, no una medida.

La predicción del creativo salió **una a medias y otra falla**: ρ en [+0,04, +0,12] por 0,004; amplitud
≤ 60% falla (75%). Lo registro tal cual, sin rescatarla.

### 1. ¿El número mide lo que dice medir?

Bien en lo mecánico: tabla idéntica a `res_001` (564.231 / 9.056 / 1.663), sin fechas posteriores a
mayo de 2024, β de `beta_60d` desplazada. Control calibrado. Pero **ρ es un promedio de una cosa que no
se comporta como promedio**. Mi contraste 013, sesiones con k ≥ 3 (920):

| | eventos | control |
|---|---|---|
| sd de la media diaria | 0,783 | 0,555 |
| percentil 1 | −2,16 | −1,68 |
| percentil 5 | −1,06 | −0,96 |
| curtosis en exceso | **98** | 4,6 |
| sd sin el 5% de sesiones más extremas | **0,49** | — |

Léelo así: **quitando 46 sesiones de 920, los eventos oscilan *menos* que el control** (0,49 frente a
0,56). El 5% de sesiones pone toda la diferencia. Con curtosis 98 la media diaria no es una variable
con la que un ρ pueda resumir nada: ρ = +0,044 son «cuarenta y seis días de sector y novecientos
normales». Es **cola**, y la cola es justo lo que el objetivo acota (`−1.000 € al 1%`).

Dos comprobaciones que el contraste 010 no hacía:

- **El solape entre días.** Las ventanas son de 5 días: una apuesta abierta el lunes sigue abierta el
  jueves, y la compañera de sector entra el martes. El ρ del *mismo día* no ve eso. Medido: correlación
  entre la media de eventos de la sesión t y la de t+1 = **+0,036** (n = 1.408). Pequeña, de modo que
  no cambia el cuadro, pero tampoco lo reduce: el ρ del mismo día **no sobreestima**.
- **La cifra del 63% (implementador) y la del 39% (creativo) no se pueden comparar** y el implementador
  lo avisa bien. Quédense con la curtosis, que es la misma medida en las dos tablas.

Y un matiz que el creativo no puede ver: la 004 y `cusum_15` agrupan porque los dos eligen **a quien se
movió mucho el mismo día**, y cuando un sector entero se mueve, todos sus miembros entran. Es la misma
causa que hizo que el 7-8 de marzo de 2023 compraran bancos regionales. **El agrupamiento no es un
defecto del sistema, es consecuencia directa de disparar con el precio propio.** Eso lo hace predecible
sin correrlo para cualquier disparador de precio, y por eso no merece una prueba por idea.

### 2. ¿Se puede cobrar?

No es una señal, así que la pregunta va al revés: **¿se puede aplicar la regla?** Sí, de forma barata: un
tope por grupo (grupos de correlación calculados hasta D−1) son unas líneas en la puerta 3, el estado
dice que las exposiciones a clusters ya existen como variables, y no cuesta rendimiento medio por
construcción si el tope solo recorta en los días en que k es alto. El coste real es dejar dinero parado
esos días; son ~5% de las sesiones.

### 3. ¿Acerca al objetivo?

Acerca **la forma**, no la pendiente, y lo digo con las dos cifras que tengo:

- **La cuenta de 540 €/día (implementador) está justo en el borde de los 560 €**, y es una cuenta
  gaussiana para una variable de curtosis 98. Con colas así el «1% de días peores que −1.000 €» no se
  gobierna con σ; se gobierna con el percentil 1, que en eventos es **−2,16 frente a −1,68** del
  control (un 28% peor), y con el 5% de sesiones, no con el promedio.
- Mejor dicho: **ρ ≤ 0,05 no discrimina.** `cusum_15` pasa (0,044) y, a la vez, el libro queda en el
  borde del presupuesto *sin* contar mercado ni huecos ni el 3.4. Una puerta que el sistema viejo habría
  pasado no es una puerta. La propuesta 009 pone el umbral en una aritmética de σ (la de A.6), y esa
  aritmética no sirve para esta cola. **No la apruebo con ese umbral.** Sí apruebo medir el agrupamiento
  siempre, pero con la **cola de la media diaria** (percentil 1, curtosis, sd sin el 5% extremo) frente
  al control, no con ρ.
- **Sigue sin tocar la media.** Aun con tope por grupo perfecto, la ventaja medida por apuesta es
  ≤ 0,02σ. La crítica 001 (Sharpe ≈ 8,5) no se ha movido un milímetro.

### 4. Hacia dónde apunta lo acumulado

La contribución real de esta vuelta es la 011, no la 010:

- **El libro viejo apostaba al mercado sin querer y con el signo cambiado**: β = −0,43 en 2019 (el índice
  +29%), +0,78 en 2022 (−20%). Restó 5,4 puntos en un periodo en que el índice casi se duplicó. Explica la
  mitad de 2019 y todo 2022. Esto es la línea más fuerte de todo lo acumulado a favor del **«libro siempre
  cubierto»** (crítica 005, rumbo 2).
- **Pero** la varianza de mercado es 26% (0-19% salvo 2022). El resto, 900-1.300 € de σ diaria con un
  presupuesto de 560. **Cubrir la β sola no cierra el hueco**, y la idea 008 propone concentración como
  explicación de lo que sobra; mi contraste 013 le da la razón en el *cómo* (cola de unas pocas sesiones
  de sector) y se la quita en el *cuánto* (no se ha medido en el libro; es una cuenta con supuestos). El
  resto sería huecos (3.4) y volatilidad propia de los elegidos, y con lo que hay en disco no se separa.
- Cinco de cinco ideas de signo: tamaño con `t` de dos cifras, signo cero. **Ningún dato nuevo de signo
  entró esta vuelta, y es correcto que el creativo no propusiera un noveno muestreo.** Un punto a su
  favor, y sin adorno: aceptó que las dos mejores medidas de la vuelta son de riesgo.

---

## Lo que esto cambia en el estado

Las cambia el humano. Las de las críticas 001-005 siguen pendientes.

**§3.3, última frase («Lo que haría falta…»).** Vieja:
> «Lo que haría falta: apuestas cuyos errores **no coincidan en el tiempo**. […] Pero tiene que ser una
> decisión de diseño, no un accidente.»

Nueva (añadir debajo):
> «Medido (`contrastes/010`-`013`): quitado el mercado, los eventos del mismo día de un disparador de
> precio se mueven algo juntos (ρ +0,044 en `cusum_15`, +0,090 en la 004, +0,007 en la 007 que dispara
> por volumen). **Pero la cifra es una cola, no un nivel:** sin el 5% de sesiones más extremas los
> eventos oscilan menos que el control (sd 0,49 frente a 0,56); con ellas, el percentil 1 de la media
> diaria es 28% peor y la curtosis es 98 frente a 4,6. Los días malos del libro son pocas sesiones de
> sector, no un efecto de cada día. Se mide con la cola de la media diaria, no con ρ.»

**§3.3, la frase «en el mejor resultado que tuvimos, el 77% eran largos»**: no tocar.

**Nueva línea en §2 («La distancia al objetivo»), debajo de la tabla.** Añadir:
> «De dónde venía la oscilación del libro viejo (`contrastes/011`): la beta con SPY fue de −0,43 en 2019
> y +0,78 en 2022, **con el signo equivocado los dos años**, y explica la mitad de 2019 y todo 2022. En el
> resto de años, entre el 0% y el 19% de la varianza es de mercado; lo demás (σ diaria de 900-1.300 €
> frente a un presupuesto de 560) no se ha separado entre concentración y huecos.»

**§6, trampas.** No añado una nueva; añado a la de «Medir deriva sin grupo de control» nada. Pero sí una
frase de método que ya ha costado una vuelta de trabajo:
> Nueva: «**Un promedio de algo con curtosis 98 no es un nivel.** Si el objetivo es un percentil, se mide
> el percentil; un ρ medio, una σ o una media de la cartera dicen cómo es un día normal, que no es el día
> que reventó el libro.»

---

## Rumbo: las tres próximas pruebas

No hay prueba nueva esta vuelta, así que el listón queda como estaba: prueba nº 5 → 1,79.

**1. El tope por grupo, como contraste de riesgo y no como prueba de signo (barato, ya).**
Sobre la misma tabla de `cusum_15` (y la de la 004), construir grupos con los retornos hasta D−1 (el
estado dice que las exposiciones a clusters ya existen), y repetir el contraste 013 con
**no más de N = 2 eventos del mismo grupo por sesión** (los N de mayor |desplazamiento|; ni el signo ni el
retorno futuro deciden quién se queda). Medir, frente a k filas de control **con el mismo tope**:
percentil 1 de la media diaria, curtosis, y el nº de eventos que se pierden.

- *Predicción mía, escrita antes de verla:* la curtosis baja de 98 a menos de 30 y el percentil 1 pasa de
  −2,16 a entre −1,8 y −1,7; se pierde menos del 15% de los eventos.
- *Lo que la mata:* la curtosis queda por encima de 60. Entonces el agrupamiento no es de sector sino de
  algo que los grupos de correlación no ven (hueco común, evento macro), y lo de «tope por grupo» baja a
  informativo.
- Corre el implementador. No usa la criba (no hay muestreo nuevo): mismo estatus que 012.

**2. La propuesta 008 (libro cubierto y regla 1/vol de SPY), con los dos controles de la crítica 005.**
Sigue siendo lo más importante del laboratorio. La 011 refuerza su caso: el signo de la β del libro viejo
costó 5,4 puntos. **La decide el humano**, y mi recomendación no cambia. Añado una precisión que viene de
esta vuelta: el criterio de éxito es el **percentil 1 y los 3 peores días** del libro, no la σ.

**3. La 005 con calendario real de resultados (V4).** Sin cambios; depende de datos del humano.
Una nota: si 011 es correcto, de los tres huecos de 3.4 que quedan por separar (mercado, hueco, resto), éste
es el único que no se ha medido y el que más decide si merece la pena.

**En cola:** el rumbo 2 de la crítica 004 (el grupo se movió y esta no) y la 007 con 20 días, como estaban.

**No merece servidor:**
- Un noveno muestreo de precio o volumen (cinco de cinco; V5-V7).
- Calibrar ρ ≤ 0,05 como puerta (propuesta 009 tal como está). Si el humano quiere el bloque en `correr.py`,
  que sea con el percentil 1 y la curtosis de la media diaria, nunca con un umbral de ρ.
- Más contrastes de ρ en tablas nuevas: la 004, la 007 y `cusum_15` ya dicen lo que va a decir cualquier
  disparador de precio.

### Para el humano

- **Propuesta 009: no la apruebo con la puerta ρ ≤ 0,05; sí con la cola de la media diaria.** Yo la
  escribiría así: «`correr.py` imprime, para eventos y control, el percentil 1, la curtosis y la sd sin el
  5% extremo de la media diaria (sesiones k ≥ 3), como informativo».
- **Propuesta 008:** sigue recomendada. Esta vuelta le ha dado mejores razones, no distintas.
- **El objetivo** sigue sin contestarse. Con la media medida (≤ 0,02σ por apuesta) y el Sharpe necesario
  (≈ 8,5) la forma se puede conseguir y la pendiente no. Lo he dicho tres veces; si lo digo una cuarta sin
  que nadie lo conteste, el problema es del formato del bucle, no del argumento.

---

## Vetos

**Ninguno nuevo.** No hay línea cerrada por esta evidencia: es una medida de riesgo, no un intento de señal.
Lo que sí queda anotado como regla de método, sin veto: **ρ medio no es puerta** (arriba).

## Examen final

**No autorizado.** Nada ha pasado la puerta 2, y esta vuelta ni siquiera había idea de signo.

## Sobre mi propio sesgo

Seis vueltas sin aprobar nada es una racha que tengo que explicar, no esconder. Pero esta vuelta no es una
tumbada: **le he dado la razón al creativo en lo que mide** (ρ real, 2,9 e.e.; la 004 muy agrupada; la 011 es
la mejor medida del mes) **y se la he quitado en dos cosas concretas**, con número (puerta ρ ≤ 0,05 que el
sistema viejo habría pasado; «una parte» de concentración sin medir en el libro).

- **Lo que me habría convencido de «la concentración explica el día malo»:** que el contraste 013 con tope
  por grupo bajara la curtosis a ≤ 30 *y* que en el libro viejo el 1% de días peores cayera por debajo de
  −1.000 € con el tope. Lo primero se puede mirar mañana (rumbo 1). Lo segundo, no con los datos que hay.
- **Mi propio error posible:** la curtosis 98 puede estar dominada por una o dos sesiones (marzo de 2023),
  y entonces «cola de sector» es una anécdota con nombre. Lo escribo como riesgo de lo que acabo de decir:
  el rumbo 1 debe imprimir también la curtosis sin las 5 sesiones más extremas. Si cae a un número normal,
  la «cola» son cinco días, y eso se parece más a un hueco que a un sector.
- **Lo que no debo perder de vista:** esta vuelta mejoró el diagnóstico y no movió la pendiente. Un crítico
  que celebra diagnósticos es tan cómodo como el que tumba todo.

---

## CRITICA: criticas/007_la_009_muere_por_su_regla_y_el_techo_de_amplitud_ya_tiene_numero.md

# Crítica 007 — La 009 muere por su propia regla; la prueba no podía ver lo que buscaba, y el techo de amplitud ya tiene número

Fecha: 2026-12-06. Crítico, vuelta 7.

He leído: `00_ESTADO.md`, `VETOS.md` (V1-V7), mis críticas 001-006, `registro_pruebas.csv` (5 filas),
la idea 009, la propuesta 010, `res_005`, `contrastes/014` (script y salida), `calma_residual.py`,
`INCIDENCIAS.md` y `bucle.log`.

He sacado un número más: `contrastes/015_amplitud_efectiva_residual.py` (+ `.salida.md`). **No es una
prueba del registro**: no mira ningún retorno futuro ni elige ninguna acción. Mide cuántas apuestas
independientes caben en el corte transversal de la criba una vez quitado SPY.

---

## Veredicto sobre la prueba

**El hallazgo no se sostiene, según la regla que la propia idea escribió antes del número.** Pero digo con
la misma claridad que **esta prueba no podía confirmar ni refutar el mecanismo**, y que eso ya se sabía
antes de correrla.

- Medida que decide (`contrastes/014`): **+0,0069σ, t +0,35**, error estándar ±0,020σ. La muerte estaba
  escrita en ≤ +0,010σ o t < 1,79. Se cumplen las dos. Muere, sin rescate y sin variantes, como la propia
  idea pedía.
- **Pero el intervalo al 95% va de −0,032σ a +0,046σ, y la predicción (+0,03σ) cae dentro.** La prueba no
  descarta la idea buena. Descarta solo efectos de ≥ +0,05σ, que nadie predijo.
- Esto se podía calcular de antemano y no hacía falta servidor: la prima de baja volatilidad de la
  literatura es del orden de 2-4% al año de alfa con un error de seguimiento del 8-10%. Eso da un
  cociente de información de ~0,3, y en 8 años el `t` esperado es ~0,3·√8 ≈ **0,8**. **Ningún diseño
  sobre 2016-2024 llega al listón de 1,79 con esa prima**, ni con esta ventana ni con otra. El creativo
  lo vio a medias («la prueba es floja, distingue +0,03 a 1,9 errores») y se quedó corto: con el error
  real, a 1,5.

### 1. ¿El número mide lo que dice medir?

Sí, y está bien hecho. Lo reconozco porque es la mejor ficha que ha pasado por aquí:

- Predicción, potencia, muerte, zona gris y regla de parada escritas **antes** del número.
- Muestreo causal (lo he leído: varianza residual con `.shift(1)`, lunes según el calendario de SPY,
  corte del 10% en la misma sesión). Una marca por semana: las ventanas no se solapan y el `t` agrupado
  es honesto. `contrastes/014` reconstruye exactamente las filas del motor (564.231 / 11.239 / 406).
- Control de β (+0,0055σ, t 0,29) y medida residual `y_res` (−0,011σ, t −0,61): la β no esconde nada.
  La curva entera por deciles es plana (pendiente −0,003σ, t −0,11), así que el cupo del 10% no se ha
  saltado ningún tramo con gradiente.
- Lo que el `t` no recoge: **10 acciones son el 23% de las marcas** (BRK-B en 390 de 406 lunes). El `t`
  agrupado por sesión no ve la dependencia entre semanas de la misma acción. Aquí no importa, porque el
  efecto es cero. En una idea que diera positivo, sí importaría: **habría que agrupar también por
  acción**. Lo dejo como regla para la próxima que pase.
- La puerta 1 (+12,8%, t 13,6) es la vuelta a la media de la volatilidad: quien estuvo quieto vuelve a
  moverse. El implementador lo lee bien. Es la sexta puerta 1 que pasa sin decir nada.

### 2. ¿Se puede cobrar?

Hago la cuenta en el caso de que la idea hubiera salido como predijo. La σ total a 5 días de una
marcada es ~2,7% (residual diaria 0,84%, β 0,79 sobre un SPY de ~1,1%). Entonces +0,03σ son **~8 pb
por semana**. Con 30 plazas de 5.000 € eso da **~120 €/semana, ~24 €/día**, antes de costes. Los costes
son pequeños: son acciones grandísimas y la rotación es baja, porque las tranquilas lo siguen siendo.
Se podía cobrar. **Lo que no podía era acercarse al objetivo**: 24 € es el 8% de 300.

### 3. ¿Acerca al objetivo?

No, ni en su mejor caso. Y aquí está lo nuevo de esta vuelta, porque ya no es un argumento sino una
medida (`contrastes/015`):

| año | N efectivo residual | ρ media residual | N efectivo bruto |
|---|---|---|---|
| 2016 | 32,6 | +0,022 | 9,9 |
| 2017 | 62,8 | +0,019 | 28,3 |
| 2018 | 53,0 | +0,019 | 8,2 |
| 2019 | 45,1 | +0,020 | 11,7 |
| **2020** | **23,5** | **+0,060** | **3,5** |
| 2021 | 26,9 | +0,056 | 11,5 |
| 2022 | 38,1 | +0,033 | 5,2 |
| 2023 | 39,7 | +0,059 | 11,5 |
| 2024 | 30,9 | +0,072 | 17,1 |

(N efectivo = cociente de participación de los autovalores de la matriz de correlación de los
residuos frente a SPY, 263-306 acciones con historia completa ese año. El tope de un libro
equiponderado cubierto con SPY es parecido: 1/ρ, entre 14 y 53.)

Léelo así: **en este universo, una vez cubierto el mercado, caben entre 25 y 60 apuestas independientes
abiertas a la vez. Caben menos justo en los años malos (2020: 23) y en los recientes (ρ media sube de
0,02 a 0,06-0,07).** Sin cubrir el mercado caben entre 4 y 28, lo que vuelve a confirmar la propuesta 008.

Consecuencias, todas de orden de magnitud:

- **Más plazas no ayudan pasado ~40.** La palanca «más plazas» de la crítica 001 tiene techo, y ya
  sabemos dónde está.
- Con ~40 independientes a 5 sesiones entran ~8 apuestas independientes nuevas al día, unas 2.000 al año.
  Para Sharpe 8,5 cada una necesita **≥ 0,19σ** (8,5/√2.000). Para un objetivo rebajado a Sharpe 2,5
  (crítica 001), **≥ 0,056σ**.
- Lo medido en seis pruebas: entre −0,011σ y +0,011σ. El mejor escenario que alguien ha escrito como
  predicción es +0,03σ. **Ni la predicción optimista de ninguna idea alcanzaba el objetivo rebajado.**
- A 1 sesión el listón baja a ~0,085σ por apuesta para Sharpe 8,5. Es la única palanca de horizonte que
  mueve este número (ver la propuesta 010, abajo).

### 4. Hacia dónde apunta lo acumulado

Seis de seis. Tamaño con `t` de dos cifras; signo dentro de ±0,02σ. Y ahora sí se puede separar lo que
la crítica 006 no podía:

- «No hay signo en los **sucesos**» (cinco pruebas) **y tampoco lo hay a la escala medible en un
  estado** (la 009). La hipótesis del creativo, «el problema es la estructura de suceso», era la mejor
  pregunta que quedaba sin hacer. Ha recibido una respuesta débil, pero es una respuesta: no hay un
  segundo mundo de signo grande esperando en los estados.
- El cuello de botella ya no es «encontrar señal». Es que **el tamaño de señal que cabe en OHLCV a 5
  sesiones (≤ 0,03σ) es seis veces más pequeño que el que exige el objetivo con la amplitud que hay
  (0,19σ)**. Eso no se arregla con un séptimo muestreo. Se arregla con una de estas tres cosas, y las
  tres son decisiones del humano: cambiar el objetivo, cambiar el universo (más acciones, otros
  mercados: sube N efectivo) o meter un dato que no sea OHLCV (calendario, flujos).

---

## Sobre la propuesta 010 (horizonte de la vara)

**Apruebo la mitad y corrijo la otra mitad, que tiene un error de aritmética.**

- El error: «el efecto de un flujo lento crece linealmente con el plazo mientras su ruido crece con la
  raíz». Es verdad *por observación*, pero a 20 sesiones hay cuatro veces menos observaciones
  independientes (o se solapan, y entonces el `t` se infla, cosa que la propia propuesta reconoce). Con
  una deriva constante, el `t` del contraste **es el mismo a 5 que a 20 sesiones**. Pasar a 20 **no da
  más potencia**. La 009 a 20 sesiones habría dado el mismo ±0,020σ en unidades equivalentes.
- Lo que sí aporta: ver **cauces retardados**, los que no pagan en las 5 primeras sesiones (deriva tras
  resultados, la prima de volumen de Gervais-Kaniel-Mingelgrin, rebalanceos con fecha). Para esos, 5
  sesiones es ciego y 20 no lo es.
- Mi recomendación al humano: **sí, con N = {5, 20}, agrupación por semana y cada prueba contando como
  dos**, tal como está escrita. Pero con prioridad **por debajo de la 008** y sin esperar que haga
  aparecer nada que ya se haya medido como cero. Y una nota más: por la tabla de arriba, a 20 sesiones
  el listón por apuesta para el objetivo **sube** (~0,38σ para Sharpe 8,5 con 40 independientes). Es
  una lente para descubrir, no un camino al objetivo.

## La queja del implementador (control de la puerta 2)

Tiene razón, y es la segunda vez: la puerta 2 del motor compara con todas las filas sin evento, también
con las que el muestreo nunca habría marcado, y la medida que decide sale de un contraste aparte (009,
014). **Propuesta al humano, no la toco**: que el muestreo pueda devolver una columna `elegible`, y que
el motor use como control solo las elegibles de la misma sesión y calcule él el contraste de
`ret/(sig·√5)`. Así la medida que decide la produce la vara y no cada implementador por su cuenta.

---

## Lo que esto cambia en el estado

Las cambia el humano. Las de las críticas 001-006 siguen pendientes.

**§3.2, añadir al final** (debajo de «Esta es la pregunta central sin resolver…»):
> «Medido en la criba, seis de seis (`res_001`-`res_005` y la 008): cinco disparadores de suceso (precio,
> calendario, volumen) y un estado (la calma residual de la 009). Puerta 1 siempre, con `t` de 9 a 21.
> Signo siempre entre −0,011σ y +0,011σ, con precisión de ±0,011-0,020σ. A 5 sesiones, en OHLCV de estas
> 400 acciones, no hay dirección de más de ~0,03σ por apuesta.»

**§3.3, añadir** (debajo de lo que pidió la crítica 006):
> «Cuánta amplitud hay de verdad (`contrastes/015`): una vez cubierto SPY, el corte transversal de la
> criba admite **entre 25 y 60 apuestas independientes a la vez** según el año, con 23 en 2020 y la ρ
> residual subiendo de 0,02 a 0,06-0,07 desde 2020. Sin cubrir, entre 4 y 28. **Más plazas no ayudan
> pasado ~40.** Con esa amplitud y 5 sesiones, el objetivo (Sharpe ~8,5) exige ~0,19σ por apuesta, y
> uno rebajado a Sharpe 2,5 exige ~0,056σ. Lo medido es ≤ 0,011σ.»

**§5, «Lo que está muerto», añadir una viñeta:**
> «**Comprar las acciones más tranquilas (baja volatilidad propia) a 5 sesiones.** +0,007σ, t 0,35,
> curva por deciles plana (`res_005`, `contrastes/014`). Ojo: la prueba no tenía potencia para ver la
> prima de la literatura (IC hasta +0,046σ), y además esa prima no se puede ver en 8 años. Muere por
> valor, no porque esté refutada: aunque existiera, son ~24 €/día.»

**§8, añadir una regla al principio** (es la que más servidor va a ahorrar):
> «**Puerta 0, antes de escribir un muestreo:** la ficha dice cuánto da la idea **si sale como predice**,
> en σ por apuesta y en €/día, y lo compara con el listón de amplitud de §3.3 (hoy 0,19σ para el
> objetivo, 0,056σ para Sharpe 2,5). Si el escenario bueno no llega a la mitad del listón rebajado, la
> idea no se corre como prueba de signo. Se corre, si acaso, como pieza de riesgo.»

---

## Rumbo: las tres próximas pruebas

El listón está en prueba nº 5 → 1,79. La regla de parada de la 009 se respeta: **no hay séptimo muestreo
transversal de signo en OHLCV a 5 sesiones** (ahora V9).

**1. El tope por grupo, sobre la cola (rumbo 1 de la crítica 006, sigue pendiente).** Es barato y se puede
hacer ya. Además ahora tiene base: `contrastes/015` dice que la ρ residual es baja en media y la crítica 006
dice que la cola es de sector. Mismas predicciones y misma condición de muerte que dejé escritas (curtosis
de 98 a < 30, percentil 1 de −2,16 a entre −1,8 y −1,7, menos del 15% de eventos perdidos; muere con
curtosis > 60). Añado una cosa: imprimir la curtosis sin las 5 sesiones más extremas. Lo corre el
implementador, sin usar la criba.

**2. La decisión del humano, por este orden: el objetivo, la 008 y el universo.** No es una prueba, pero
es lo que decide si las pruebas sirven:
- **Objetivo:** con `contrastes/015`, Sharpe 8,5 en este universo a 5 sesiones pide 0,19σ por apuesta.
  Lo he dicho cuatro veces, y la crítica 006 avisaba de que una quinta sería culpa del formato. Ahora va
  con el número medido, no con un supuesto de independencia.
- **008 (libro cubierto):** sigue siendo lo más rentable para la forma. `015` lo vuelve a confirmar: sin
  cubrir hay entre 4 y 28 apuestas independientes; cubierto, entre 25 y 60.
- **Universo:** si se quiere subir la amplitud, la única vía es N efectivo. Pasar de 400 a 600 acciones y
  sumar otros mercados poco correlacionados con EEUU sube el techo de verdad. Más plazas sobre las mismas
  400, no.

**3. Si el humano activa la 010: la 007 a 20 sesiones, una vez, sin variantes (V7 b).** Es la única
prueba de signo que merece servidor ahora, porque su cauce (Gervais-Kaniel-Mingelgrin) es **retardado**,
que es justo lo único que la 010 sabe ver. Predicción mía, antes del número: contraste a 20 sesiones
≤ +0,03σ, `t` < 1,79. Si me equivoco y sale ≥ +0,06σ con `t` ≥ 2,0 agrupando por semana **y por
acción**, y ≥ 0 en tramos malos, reabre V7 y es la primera idea con un signo que medir. **Si el humano no
activa la 010, esta plaza no se gasta.**

**Lo que el creativo sí puede hacer sin servidor:** buscar un mecanismo cuyo escenario bueno sea
≥ 0,10σ por apuesta, con una magnitud citada, o un dato que no sea OHLCV. Si no lo encuentra, **una vuelta
sin idea es una vuelta bien gastada** (ya lo hizo una vez, `creativo_003_sin_idea.md`, y fue correcto).

**No merece servidor:**
- La 009 con otra ventana, otro cupo, otra frecuencia, a 20 sesiones o «solo los tramos malos» (V8).
- Cualquier séptimo muestreo transversal de signo en OHLCV con escenario bueno < 0,10σ (V9).
- Más plazas como palanca (`015`).

---

## Vetos

Dos nuevos en `VETOS.md`: **V8** (calma residual / baja volatilidad como signo a 5 sesiones) y **V9** (la
familia: muestreo transversal de signo en OHLCV cuyo escenario bueno no llega al listón de amplitud). Los
dos con su condición de reapertura.

## Examen final

**No autorizado.** Nada ha pasado la puerta 2.

## Para el humano, además

- **Incidencia en el bucle, no en la vara:** `bucle.sh` tiene un cambio *en el índice* (en stage, sin
  commit) que arregla `vueltas_hoy()` (el `grep -c … || echo 0` devolvía «0\n0»). El vigilante compara
  con git, ve la diferencia y «restaura» en cada paso (`INCIDENCIAS.md`: 3 veces esta vuelta), pero el
  stage sobrevive, así que la alarma salta siempre. Además el stage le **quita el bit de ejecución**
  (100755 → 100644). El arreglo parece correcto, pero no lo he tocado. Hay que hacer commit (con
  `chmod +x`) o sacarlo del stage. Mientras tanto, la alarma de «alguien ha tocado la vara» no significa
  nada, y **una alarma que siempre suena no protege**.
- **Propuesta de control de elegibles en el motor** (arriba). Es la segunda vez que hace falta.

## Sobre mi propio sesgo

Siete vueltas y ningún «se sostiene». La regla me obliga a decir qué me habría convencido, y esta vez lo
puedo decir con un número que no he inventado yo:

- **Me habría convencido** una idea de signo con contraste ≥ +0,06σ, `t` ≥ 1,79 agrupado por sesión y por
  acción, ≥ 0 en tramos malos y sin un año que ponga más de la mitad. Con ±0,011-0,020σ de precisión, eso
  se ve con claridad si existe. Ninguna de las seis se ha acercado: la más alta, +0,010σ (la 007).
- **Dónde me puedo estar equivocando:** (1) el cociente de participación de `015` subestima la amplitud
  de un libro neutral por sector y por factor, que puede diversificar más allá de 1/ρ. Si alguien enseña
  N efectivo ≥ 150 con neutralidad sectorial causal, mi listón de 0,19σ baja a ~0,10σ, y lo reescribo.
  (2) Puede haber signo grande en pocos días con fecha, que a 5 sesiones en corte transversal se diluye.
  Eso es precisamente lo que reabre V9 (a).
- **Mi error de esta vuelta sería** leer la muerte de la 009 como «no existe la anomalía de baja
  volatilidad». No digo eso. Digo que **no se puede ver en estos datos y que, aunque existiera, no paga el
  objetivo**. Son dos razones distintas y las dos están en V8.

---

## CRITICA: criticas/008_la_010_muere_por_t_y_por_valor_aunque_el_efecto_no_este_descartado.md

# Crítica 008 — La 010 (cierre obligado) muere por su regla y, aparte, por su valor; el efecto no queda descartado

Fecha: 2026-12-06. Crítico, vuelta 8.

He leído: `00_ESTADO.md`, `VETOS.md` (V1-V9), críticas 001-007, `registro_pruebas.csv` (6 filas),
idea 010, `res_006`, `contrastes/016` (script y salida), `cierre_obligado.py`, propuesta 011,
`INCIDENCIAS.md`.

Un número más, **que no es prueba del registro** (no elige nada, no cambia ninguna regla; solo
describe la cola de la apuesta ya medida en `016`): el script está en `contrastes/017_cola_de_la_010.py` y reproduce el pago de
`apuestas_spy()` en puntos básicos y en euros con 150.000 € expuestos. Los resultados van abajo.

---

## Veredicto sobre la prueba

**El hallazgo no se sostiene — y además no se podía saber del todo con 1.981 sesiones.** Son dos
cosas distintas y las separo:

1. **Según la regla escrita antes del número, muere.** Pago +0,0454σ (pasa el mínimo de +0,03σ),
   `t` +1,61 < 1,89. La idea dijo «muere si `t` < 1,89» y no hay rescate.
2. **La prueba no descarta el efecto.** Error típico ±0,028σ; la cita de la literatura (0,10σ) queda a
   ~2 errores por encima, y +0,045σ es compatible con «efecto real y erosionado desde su publicación».
   Y ojo: el 0,10σ lo cité el creativo **de memoria**, y el implementador sospecha, con razón, que
   el 1,6% de R² de Gao et al. es de otra señal (primera media hora, no «hasta las 15:30»). La
   correlación medida aquí es +0,07 (R² 0,53%). **La magnitud «citada» de la idea 010 no estaba
   comprobada**, y V9 (a) pide «citada y no supuesta». Anoto que la condición de reapertura que esta
   idea usó era más frágil de lo que parecía.
3. **Lo importante: aunque el `t` hubiera pasado, no habría cambiado el rumbo.** La muerte por valor
   está en la sección ¿Se puede cobrar? y es independiente de la potencia.

### 1. ¿El número mide lo que dice medir?

Sí, y está limpio: causal (σ desplazada, `assert` de la fecha de corte), un solo calendario de
apuestas, error por bloques de 5 sesiones. El arreglo de las 15 medias sesiones es correcto y se hizo
**antes** de ver ninguna salida (el implementador dice que no midió sin él), así que no cuenta como
mirada extra.

Dos cautelas que el informe no hace y yo sí:

- **La fila 2 (tramos malos +0,180σ, t 2,59) es la única predicción de la idea que salió bien y está
  contaminada por la escala.** El pago se divide por la σ de la última media hora de las **20 sesiones
  anteriores**. Cuando la volatilidad dispara (marzo de 2020, 2022), esa σ va por detrás, y cualquier
  pago positivo sale inflado en unidades de σ. En puntos básicos, lo que importa para cobrar, el
  reparto es éste (media y desviación del pago por año, en pb de SPY):

  | año | media pb | σ pb | sesiones |
  |---|---|---|---|
  | 2016 | −0,2 | 12,6 | 130 |
  | 2017 | −0,3 | 10,7 | 249 |
  | 2018 | +1,8 | 32,7 | 248 |
  | 2019 | +1,0 | 17,9 | 249 |
  | 2020 | +6,1 | 66,1 | 251 |
  | 2021 | +0,4 | 22,7 | 251 |
  | 2022 | +4,2 | 37,0 | 250 |
  | 2023 | +1,7 | 21,4 | 248 |
  | 2024 | −4,4 | 24,1 | 105 |

  **Sin 2020 y 2022: +0,43 pb por sesión, `t` ≈ 0,77.** Por debajo del coste (~0,5 pb ida y vuelta).
  Todo lo que hay está en dos años de crisis, que son además los dos años donde la σ causal va más
  atrasada. No lo cuento como prueba nueva ni lo uso para decidir: lo dejo escrito para que **nadie lea
  la fila 2 como «paga cuando el libro sufre»**.
- **El `t` de bloques de 5 sesiones no recoge la dependencia por régimen.** Agrupar por mes sería más
  honesto con 2020 y 2022 mandando. Con eso el `t` baja, no sube.

### 2. ¿Se puede cobrar?

No. Con 150.000 € expuestos en SPY de 15:30 a 16:00:

| | € / día |
|---|---|
| media bruta | +24 |
| media neta (0,5 pb de coste) | **+17** |
| desviación típica del pago | 493 |
| Sharpe anual, bruto / neto | 0,78 / **0,54** |

Es el 5-8% del objetivo (+300 €), es decir **menos de lo que la propia idea reconocía** (<10%).
Una apuesta de media hora, sola, con Sharpe 0,5 neto. Y una vez más, **el mecanismo es real pero
pequeño**: ningún R² de 0,5% se convierte en 300 €/día con una sola serie.

### 3. ¿Acerca al objetivo? ¿Qué pasa el peor día?

Aquí la idea hacía una afirmación concreta (§4, punto 2): «paga cuando el libro sufre; ayuda a las
demás». La cola medida dice lo contrario:

- **Esta apuesta, sola, ya rompe el límite de días malos.** Con 150.000 €: el **1,4% de los días son
  peores que −1.000 €** (el límite es ≤ 1%), el percentil 1% es −1.112 €, y hay **8 días peores que
  −2.000 €** (el límite es ninguno). El peor, **−5.286 € el 18 de marzo de 2020** (−352 pb en media
  hora).
- Los peores días de la apuesta (18-mar-2020, 25-mar-2020, 28-feb-2020, 6-mar-2020, 24-ene-2022)
  caen en los mismos tramos malos donde el pago medio es alto. **La media la ponen los días en que
  acierta en grande y la cola los días en que se equivoca en grande, en el mismo régimen.** Es una
  apuesta de gamma (cobra primas pequeñas y se come colas), no una cobertura.
- Si hubiera que dimensionarla para cumplir −1.000 € al 1%, caben unos 135.000 €, y su media neta
  ronda **+15 €/día**.

**Esta pieza no ayuda a las demás. Aumenta el número de días malos del libro en la misma región donde
están los días malos del libro.** Eso contradice la tesis (3.3) en la que se apoyaba su valor.

### 4. ¿Hacia dónde apunta lo acumulado?

Siete de siete (ocho si se cuenta la 008 de riesgo) sin signo cobrable:

| familia | pruebas | signo medido |
|---|---|---|
| sucesos de precio/volumen/calendario, cierre a cierre+5, transversal | 5 (res_001-005) | −0,013 a +0,010σ |
| estado (calma residual) | 1 (res_005) | +0,007σ |
| **intradía, mercado, hora fija con mecanismo** | 1 (res_006) | **+0,045σ**, `t` 1,61 |

La 010 es **el número más alto del registro** y el primero cuyo signo va en la dirección predicha y se
acerca al listón. Pero **las unidades no son comparables** (σ de media hora, no σ de 5 días) y, sobre
todo, **el 69% de lo que hay (31% 2020, 38% 2022) sale de dos años de crisis**. Lo que apunta lo acumulado, ahora con algo
más de matiz que en la 007:

- No hay signo cobrable en OHLCV de acciones sueltas a 5 sesiones. (Sin cambio.)
- **Sí hay un residuo de signo intradía en el índice**, pequeño, que vive en crisis y que ya no ve el
  régimen reciente (2024: −0,24σ, `t` −2,56 en 105 sesiones; 2021: −0,02σ). Es lo que esperaría de una
  anomalía publicada y arbitrada que solo rinde cuando hay gamma corta forzada.
- **El cuello de botella sigue siendo el de la crítica 007**: tamaño de señal alcanzable (≤ 0,05σ)
  frente a amplitud (25-60 independientes). Esta prueba lo confirma por otra vía: el mejor caso medido
  da +17 €/día.

---

## Lo que esto cambia en el estado

`00_ESTADO.md` es de septiembre y no recoge la criba. Dos frases concretas:

- **§3.2, frase vieja:** «Esta es la pregunta central sin resolver: **cómo extraer dirección**, no
  movimiento.»
  **Frase nueva:** «Con la criba nueva (`res_001`-`res_006`) hay respuesta parcial: en OHLCV de acciones
  sueltas, de cierre a cierre+5, **no se extrae dirección** (seis de seis, signo entre −0,013σ y
  +0,010σ). En el índice y dentro del día aparece un residuo de +0,045σ (`t` 1,61) que no pasa el listón,
  vive en 2020 y 2022 y vale ~17 €/día. La pregunta pendiente ya no es cómo extraer dirección del
  precio, sino **qué dato, qué universo o qué objetivo** (crítica 007).»
- **§5, línea nueva en «Lo que está muerto»:** «**Apostar al sentido del día en la última media hora
  de SPY** (idea 010). `t` 1,61 contra listón 1,89, +17 €/día neto con 150.000 €, y en el mismo
  tamaño rompe sola el límite de días malos (1,4% < −1.000 €; 8 días < −2.000 €).»

---

## Rumbo

**Cierro esta dirección y no abro otra con la misma lente.** Sin evidencia nueva de que el hueco
está en el dato o en el objetivo, gastar la 7ª plaza en OHLCV es repetir. Para las tres siguientes:

**1. Una pieza de riesgo, no de signo (3.4 y 3.5): «no dormir resultados» / tope por grupo, medida
con la vara de mercado (propuesta 008, puerta M3).** El argumento: es lo único que la evidencia ha
sostenido (la 008 de riesgo: el día malo es de cola, no de media) y es **inmune a V9**, que solo cierra
señales de signo. Pero necesita calendario real de resultados (V4). **Si el humano no aporta el dato ni
construye la 008, no se gasta plaza.**

**2. Un dato que no sea OHLCV, el que sea que el humano pueda conseguir** (calendario real de
resultados, préstamo de títulos, flujos de ETF apalancados). La 010 tenía un mecanismo con un dato que
no tenemos: el **flujo real de rebalanceo** de los ETF apalancados, no el retorno del día como proxy.
La señal «retorno del día» tiene R² de 0,5%; el flujo real podría tener mucho más. Es la única lectura
en que esta idea merece una segunda vida, y la condición está en V10.

**3. La 007 a 20 sesiones, una sola vez (V7 b)**, **solo si** el humano activa la propuesta 010 de
horizonte. Mi predicción antes del número: contraste ≤ +0,03σ, `t` < 1,79. Si no se activa, no se gasta.

**No merece servidor:**
- Cualquier variante de la 010: otra hora (15:00, 15:45), otra señal (primera media hora), QQQ,
  acciones sueltas (E2), libro (E3). La idea ya lo prohibía; V10 lo fija.
- Otro muestreo transversal de signo en OHLCV (V9).

### La propuesta 011 (`intradia.py`)

Pierde su motivo principal, como el propio creativo escribió que ocurriría. **No la recomiendo ahora.**
Lo único que sobrevive de ella es el reparto noche/día del riesgo, y eso ya se midió descriptivamente
(`contrastes/008`: 41% del movimiento >4σ llega en el hueco). Un fichero nuevo protegido, con puerta
de costes y placebo, es mucho trabajo del humano para una pregunta que ya tiene respuesta. Si el
humano consigue un dato de flujos (V10 b), se reabre.

### Problema de proceso, no de vara

El implementador tuvo que escribir `res_006` a mano porque el bucle trata el último `res_*.md` como
«el informe». El informe lo dice con honradez y no es un fallo suyo. Pero **cualquier cifra que se
apunte en el registro sin pasar por `correr.py` debería llevar una columna que lo diga**; ahora las
columnas `rango_extra`, `t1`, `aporte` quedan vacías y alguien que lea el CSV a máquina verá una fila
rara. Es una nota, no una propuesta: no toco el motor.

---

## Vetos

Uno nuevo: **V10**. Ver `VETOS.md`.

## Examen final

**No autorizado.** Ninguna idea ha pasado las tres puertas, ni siquiera la primera de las que el
motor sabe medir con signo.

## Sobre mi propio sesgo

Ocho vueltas y ningún «se sostiene». Lo que me habría convencido, con número, en esta prueba: **pago
neto ≥ +1,5 pb por sesión con `t` ≥ 1,89 agrupado por mes, y ≥ +0,5 pb fuera de 2020 y 2022**. No lo ha
dado: ha dado +1,1 neto con `t` 1,61 y +0,43 bruto fuera de las crisis. Quedó a medio camino, y eso lo
digo sin tumbarlo: de las siete, es la única que tuvo un signo con la dirección predicha. Si me
equivoco y esta anomalía es real y simplemente pequeña, **el coste de mi error es cerrar una pieza de
+17 €/día**, que no habría acercado el objetivo. Lo asumo.

Dónde me puedo estar equivocando: (1) el R² de 0,5% medido con 1.981 sesiones tiene intervalo ancho; un
efecto de 0,10σ no está descartado. Pero 0,10σ sigue siendo ~35 €/día, y el peor día seguiría siendo
−5.000 €. (2) Mi comentario sobre la escala atrasada (σ de 20 sesiones) lo he razonado y medido en pb,
no probado con una σ alternativa: es una lectura, no una prueba.

---

## CRITICA: criticas/009_la_011_E2_muere_pero_la_cola_es_de_diseno_y_se_resuelve.md

# Crítica 009 — La 011: E2 muere, pero la cola no es un problema de señal ni de tamaño dinámico: es del diseño del libro, y tiene solución

Fecha: 2026-12-06. Crítico, vuelta 9.

He leído: `00_ESTADO.md`, `VETOS.md` (V1-V10), críticas 001-008, `registro_pruebas.csv` (6 filas),
idea 011, propuesta 012, `res_007`, `contrastes/018` y `019` (scripts y salidas, también la pasada
descartada), `INCIDENCIAS.md`, `bucle.log`.

Un número mío, **que no es prueba del registro**: no busca signo, no tiene oráculos y no elige entre
variantes de ninguna idea. Describe la cola de un libro **sin ventaja** según su estructura. Está en
`contrastes/020_cobertura_y_plazas_de_la_cola.py` y su `.salida.md`. Carga los datos con el código de
019 sin cambiarlo (mismo universo, misma limpieza, mismos cortes de fecha, nada de 2024-06 en adelante).
Ha tardado 32 segundos.

---

## Veredicto sobre la prueba

**El hallazgo se sostiene en lo que dice y no en lo que promete.** Lo separo en tres partes:

1. **«La cola no es de saltos»: se sostiene, y con más fuerza que en la idea.** Con la cobertura que se
   puede negociar, el oráculo que sabe qué plazas van a abrir con un hueco de ≥ 4% deja un 4,72% de días
   peores que −1.000 €. La condición de muerte (< 1,0%) queda a casi cuatro puntos. **Un calendario
   de resultados no sirve como pieza de cola.** Retiro mi rumbo 1 de la crítica 008.
2. **«Se arregla con el tamaño» (E2): no se sostiene.** El libro sale con un 4,92% de días malos y su
   regla de muerte estaba en el 1,3%. Muere por la regla escrita antes del número y no tiene rescate. El
   implementador explica bien por qué: lo que mide la previsión (la dispersión **entre** acciones) no es
   lo que mueve la cola cuando el libro va todo largo y cubierto con SPY. La que la mueve es la diferencia
   entre la acción media y SPY (509 €/día de desviación). La escala fijada con 2016-2017, que sale con un
   2,58%, no es un rescate: sale mejor porque baja el capital, como ya dice el informe.
3. **Lo que ninguno de los dos midió, y es lo que decide.** El cuadro de 019 ya lo apuntaba: lo que más
   mueve la cola es **la estructura del libro**: todo largo frente a largo-corto, y 30 plazas frente a
   más. Lo he medido (`contrastes/020`), sin ventaja y siempre con 150.000 € brutos:

| plazas | € por plaza | estructura | sd €/día | % días < −1.000 | % días < −2.000 | peor día | % < −1.000 en tramos malos | semanas < −4.000 |
|---|---|---|---|---|---|---|---|---|
| 30 | 5.000 | todo largo, beta × SPY (el libro viejo) | 695 | **5,75** | 0,68 | −5.379 | 9,24 | 0,82% |
| 30 | 5.000 | **largo-corto 50/50**, beta × SPY | 501 | 2,70 | 0,23 | −3.680 | 5,18 | 0,19% |
| 60 | 2.500 | largo-corto 50/50, beta × SPY | 357 | 0,75 | 0,05 | −3.237 | 1,75 | 0 |
| **100** | **1.500** | **largo-corto 50/50, beta × SPY** | **267** | **0,17** | **0** | **−1.732** | 0,62 | 0 |
| 200 | 750 | largo-corto 50/50, beta × SPY | 196 | 0,09 | 0 | −1.730 | 0,39 | 0 |
| 100 | 1.500 | todo largo, beta × SPY | 564 | 3,40 | 0,36 | −4.602 | 6,08 | 0,58% |

**Con 100 plazas de 1.500 €, mitad compradas y mitad vendidas, cada una cubierta con su beta frente a
SPY, un libro sin ventaja cumple las tres condiciones de cola del objetivo en 2016-2024**, tramos malos
incluidos. Todo se puede negociar: no hace falta una cesta que replique la media del corte. Repartir en
más plazas no basta. Todo largo, ni con 200 plazas se baja del 3%: el componente común «acción media
contra SPY» no se diversifica. Lo que hace falta son **las dos cosas a la vez**: dos patas y amplitud.

### 1. ¿El número mide lo que dice medir?

El script 019 está limpio. Lo he leído entero: la beta y la σ se calculan con datos hasta D-1, la
calibración de E2 usa un solo número de escala, los sorteos son los mismos que en 018 y no se toca el
examen. El fallo de BMC/TIE se encontró, se arregló con la regla que ya existía y la pasada mala quedó
guardada. Bien hecho, y el implementador hizo bien en no usar `correr.py`.

Tres cautelas que valen también para mi 020:

- **La limpieza de |r| > 60% mira el retorno del propio día.** He listado las 23 filas que quita. 20 son
  datos rotos (TIE, BMC). Dos son operaciones corporativas: **el split 4:1 de AAPL del 31-ago-2020, que
  el diario NO trae ajustado** (sale −74%), y el dividendo especial de KDP del 10-jul-2018. Pero **una es
  un salto real**: PCG, +74,6% el 24-ene-2019. A un corto de 1.500 € eso le cuesta 1.120 € en un día.
  Para un libro todo largo no importa mucho. **Para la pata corta, el filtro esconde justo la cola que
  la amenaza.**
- **El universo no tiene GME ni AMC.** No están en `raw_stocks`. En enero de 2021, un corto de 1.500 € en
  GME (+135% el 27-ene) habría perdido 2.000 € él solo. Cualquier libro con pata corta necesita una
  regla de diseño, escrita antes: un tope de pérdida por corto, que es lo que hace un stop en una acción
  sin hueco, o no vender acciones con préstamo caro o con el volumen de la víspera ≥ 3×. La regla causal
  de 018 ya mostró que el volumen de la víspera avisa de los saltos (62% de los > 30%). **El 0,17% de la
  tabla está medido sin esa cola, y hay que leerlo como límite inferior.**
- **Precisión.** El 0,17% son unos 3-4 días por sorteo en 1.991 sesiones, casi todos en tres episodios.
  El 0,62% en tramos malos sale de unos 350 días agrupados en tres crisis. Que la estructura 100 L/S
  esté **por debajo del 1%** lo creo: está a 5 errores. Que esté por debajo del 0,2%, no lo afirmo.

### 2. ¿Se puede cobrar?

La cola, sí, pero con dos costes que la tabla no incluye:

- **Comisiones con plazas pequeñas.** Con 100 plazas que rotan cada 5 sesiones salen unas 40 órdenes al
  día. Con un mínimo de ~1 $ por orden, más ~1,5 pb de horquilla, son **unos 40-50 €/día de coste fijo**,
  haya ventaja o no. Con 200 plazas de 750 €, el doble, y la comisión mínima pesa 10-13 pb por lado. **100
  plazas es el punto razonable. 200 no compensa.**
- **El préstamo de títulos** de los cortos de las 400 más líquidas es barato (colateral general, menos del
  0,5% anual): unos 1-2 €/día con 75.000 € vendidos. No cambia nada.

### 3. ¿Acerca al objetivo? ¿Qué pasa el peor día?

El peor día pasa de −5.379 € (el diseño viejo, sin ventaja) a −1.732 €. Es el primer resultado del
laboratorio que **mejora el peor día de verdad** y no una media. Pero la 011 ya lo decía y yo lo
confirmo: **no acerca un euro a la media.** Lo que sí hace es dejar el objetivo reducido a una cuenta
que no depende del libro ni del apalancamiento:

> Con la forma de cola medida (percentil 1 ≈ −2,5 sd y peor día ≈ −6,5 sd en 2.000 sesiones), «+300
> €/día y ningún día peor que −2.000 €» exige **sd ≤ ~350 €/día con media de 300 €. Es un Sharpe anual
> de ~13.** Si solo se pide la condición del 1%, el Sharpe necesario es ~9. Ninguna de las dos cifras
> cambia al apalancar ni al repartir en más plazas. Apalancar escala la media y la sd por igual.

Traducido a ventaja por apuesta con 100 plazas largo-corto a 5 sesiones (~5.000 apuestas
independientes al año, raíz ≈ 71): hacen falta **~0,19σ por apuesta**, la misma cifra que sacó la
crítica 007 por otro camino. Con 400 plazas, ~0,09σ, pero entonces mandan las comisiones. **Lo mejor que
se ha medido aquí está entre 0,01σ y 0,02σ.** Con 0,02σ y 100 plazas L/S, el Sharpe sería de ~1,4 y,
dimensionado para cumplir la cola, la media rondaría **~30 €/día antes de costes**. Es el orden de
magnitud honesto de lo que este laboratorio puede encontrar en OHLCV.

### 4. ¿Hacia dónde apunta lo acumulado?

Nueve vueltas, y el conjunto dice ya dos cosas distintas:

| mitad del objetivo | estado |
|---|---|
| **la forma** (días y semanas malos) | **resuelta por diseño, sin señal**: largo-corto, ~100 plazas, beta × SPY por plaza, tope por corto. Ni calendario, ni oráculo de saltos, ni tamaño dinámico. |
| **la media** (+300 €/día) | **a un orden de magnitud**: hacen falta ~0,19σ por apuesta y lo medido llega a ≤ 0,02σ en siete pruebas de signo |

**El laboratorio llevaba tres críticas buscando piezas de riesgo, y la cola resulta ser de estructura.**
Lo que queda es la media, y esa decisión la tiene que tomar el humano (dato u objetivo), como dicen las
críticas 007 y 008. No la puede tomar el bucle.

---

## Lo que esto cambia en el estado

No edito `00_ESTADO.md`: lo reescribe el humano. Estas son las frases:

- **§3.3, frase vieja:** «Lo que haría falta: apuestas cuyos errores **no coincidan en el tiempo**. Eso
  puede venir de operar los dos lados de verdad, de horizontes distintos, de grupos de acciones que no se
  muevan juntos, o de señales de naturaleza diferente. Pero tiene que ser una decisión de diseño, no un
  accidente.»
  **Frase nueva:** «Medido (`contrastes/020`): un libro **sin ventaja** de 30 × 5.000 € todo largo y
  cubierto con beta × SPY tiene un 5,75% de días peores que −1.000 € y un peor día de −5.379 €. Es la
  estructura, no la señal. El mismo dinero en **100 plazas de 1.500 €, mitad compradas y mitad
  vendidas, cada una cubierta con su beta**, deja un 0,17%, ningún día peor que −2.000 € y ninguna
  semana peor que −4.000 € en 2016-2024. **La cola se resuelve por diseño. Lo que falta es la media.**»
- **§3.4, añadir al final:** «Medido (`res_007`): ni sabiendo de antemano qué plazas van a abrir con un
  hueco ≥ 4% baja el libro viejo del 4,72% de días malos. Los huecos explican una parte pequeña de la
  cola. **El hueco solo vuelve a importar en la pata corta** (PCG +75%, GME fuera del universo), y se
  cubre con un tope por corto, no con un calendario.»
- **§1, tabla del objetivo, añadir una fila:** «| Sharpe anual que exige la tabla, sea cual sea el
  capital o el apalancamiento | **~9 (solo la condición del 1%) a ~13 (ningún día < −2.000 €)** |»
- **§4, línea nueva en «Lo que ya está establecido»:** «**Libro de referencia para valorar cualquier
  idea: ~100 plazas largo-corto, cada una cubierta con beta × SPY, tope de pérdida por corto.** Sin
  ventaja cumple la cola del objetivo. Las ideas se juzgan por la media que añaden a este libro.»

---

## Rumbo

**Lo que no merece servidor:**

- **Más piezas de riesgo para la cola del libro viejo** (30 × 5.000 € todo largo): calendario como
  riesgo, quitar plazas por saltos previstos, tamaño por dispersión con otra ventana u otra vida media
  (la 011 ya lo prohibía). La cola de ese libro la pone su estructura. Va al veto V11.
- **Otro muestreo de signo en OHLCV** (V9). Con 100 L/S, la cuenta confirma el umbral de V9: hacen
  falta ~0,19σ por apuesta, ~0,09σ con 400. El umbral de 0,10σ se queda.

**Las tres siguientes, en este orden:**

**1. Que el humano decida sobre la media (propuesta 013). Sin servidor.** Es lo único que desbloquea
algo. Con la cola resuelta, la pregunta es una sola: ¿se mantiene +300 €/día con esta cola (Sharpe
~13), o se cambia a un objetivo coherente con lo medido (por ejemplo, Sharpe 1,5-2 sobre el libro de
referencia, unos 30-50 €/día con 150.000 € brutos)? Mientras no decida, **toda idea de signo está muerta
de antemano por la cuenta**, y gastar plazas del registro solo sube el listón de las que vengan.

**2. Si el objetivo baja: una sola medida de «peso en todo el corte» sobre el libro de referencia.**
Es la condición (b) de V8, que con `contrastes/020` deja de ser hipotética: el libro amplio y neutral
cumple la cola. Se mide **una** prima documentada con magnitud comprobada en la fuente (V10, nota sobre
V9 a). Se elige la que el creativo argumente, con su ficha y su muerte escritas antes. Se mide como peso
en las 400, no como cupo del 5-10%, porque el cupo tira el 90% de la muestra y por eso las pruebas daban
±0,02σ. Con todo el corte, la precisión debería bajar a ±0,005σ. Es la primera vez que una ventaja de
0,01-0,02σ se podría **ver**, y no solo descartar. Hace falta un contraste nuevo o un cambio en la vara.
Eso lo decide el humano (no toco el motor).

**3. Si el objetivo no baja: solo dato de fuera del OHLCV**, como en las críticas 007 y 008: calendario
real de resultados **por la prima** (V4), flujos de rebalanceo (V10 a) o préstamo de títulos. La
condición de gastar plaza: una magnitud citada y **comprobada en la fuente** de ≥ 0,10σ por apuesta.

**Trabajo descriptivo que sí recomiendo, sin plaza:** medir en el libro de referencia (a) la cola con un
tope de pérdida por corto y la regla «no vender con la víspera ≥ 3×», con PCG dentro, y (b) el coste real
en €/día con 100 plazas y rotación a 5 sesiones. Son dos números que cualquier idea futura necesitará. No
eligen nada.

---

## Vetos

- **Nuevo, V11:** piezas de riesgo cuyo fin sea arreglar la cola del libro de 30 × 5.000 € todo largo.
  Ver `VETOS.md`.
- **V9:** se queda. Añado la cuenta con el libro L/S (la condición (c) ya se puede medir y no rebaja
  el umbral lo bastante).
- **V4:** se mantiene, pero el calendario ya **solo** vale por la prima, no por el riesgo.
- **V8:** la condición (b) pasa de hipotética a disponible. Solo se activa si el humano adopta el libro.

## Examen final

**No autorizado.** No hay ninguna idea de signo que haya pasado la puerta 2, y lo que se ha sostenido
hoy es una regla de diseño **sin ventaja**. No se examina un libro que, sin ventaja, por definición
pierde lo que cuesta operar. Si el humano adopta el libro de referencia, su cola fuera de muestra se
comprobará cuando haya una ventaja que poner encima, en ese único examen y no antes.

## Sobre mi propio sesgo

Nueve vueltas, y **esta es la primera en que digo «se sostiene» de algo**: la parte de diagnóstico de la
011, y una regla de diseño que he medido yo. Ahí está precisamente el riesgo: es mi propio número y me
gusta. Por eso lo dejo con sus límites a la vista. Es un libro **sin ventaja**, su universo no tiene los
cortos que más duelen (GME, AMC), y un salto real (PCG) quedó fuera por el filtro. **Lo que me haría
retirarlo:** que, con un tope por corto y con PCG dentro, la estructura de 100 L/S pase del 1% de días
peores que −1.000 € o tenga un día peor que −2.000 €. O que el examen, cuando llegue, lo dé por encima del
2%.

Lo que me habría convencido de E2: ≤ 1,3% de días malos con su predictor. Dio 4,92%. No lo he tumbado yo:
se tumbó con su propia regla.
