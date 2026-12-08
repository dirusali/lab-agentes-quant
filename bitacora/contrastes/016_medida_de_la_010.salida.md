# Medida de la idea 010: SPY, de las 15:30 al cierre, en el sentido del dia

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

