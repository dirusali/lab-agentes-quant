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