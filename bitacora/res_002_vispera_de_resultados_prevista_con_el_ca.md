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
