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
