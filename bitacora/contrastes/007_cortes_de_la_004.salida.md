filas 564231 | eventos 20391 | eventos no elegibles (deberia ser 0) 0 | elegibles 408091

## Puerta 2 (pago de barrera), dos controles

| medida | control | efecto | t | sesiones |
|---|---|---|---|---|
| pago | todas sin evento (motor) | -0.0129 | -2.01 | 1901 |
| pago | elegibles sin evento | -0.0130 | -2.01 | 1901 |

## Medida principal y reparto, frente a elegibles de la misma sesion

| medida | tramo | efecto (sigmas) | t agrupado | sesiones |
|---|---|---|---|---|
| y | todo | +0.0028 | +0.26 | 1901 |
| y | tramos malos | -0.0411 | -1.49 | 349 |
| y | fuera | +0.0113 | +0.97 | 1552 |
| y_res | todo | +0.0062 | +0.58 | 1901 |
| y_res | tramos malos | -0.0212 | -0.76 | 349 |
| y_res | fuera | +0.0115 | +1.00 | 1552 |
| noche | todo | -0.0047 | -0.90 | 1901 |
| noche | tramos malos | -0.0092 | -0.82 | 349 |
| noche | fuera | -0.0038 | -0.65 | 1552 |
| dia | todo | +0.0036 | +0.39 | 1901 |
| dia | tramos malos | -0.0425 | -1.58 | 349 |
| dia | fuera | +0.0125 | +1.27 | 1552 |
| pago | todo | -0.0130 | -2.01 | 1901 |
| pago | tramos malos | -0.0007 | -0.04 | 349 |
| pago | fuera | -0.0154 | -2.18 | 1552 |

## Por tercio de liquidez (dentro de la sesion, entre elegibles)

| medida | tercio | efecto | t | sesiones |
|---|---|---|---|---|
| y | 1 (menos liquido) | +0.0006 | +0.04 | 1845 |
| y | 2 (medio) | -0.0089 | -0.53 | 1859 |
| y | 3 (mas liquido) | +0.0128 | +0.88 | 1863 |

eventos por tercio: {1.0: 6530, 2.0: 6571, 3.0: 7290}

| | eventos | elegibles sin evento |
|---|---|---|
| beta 60d media | 0.988 | 0.976 |
| primera barrera saltada por hueco | 8.34% | 8.23% |
| reparto etiquetas (obj/medio/stop) | 42.9/35.1/22.0 | 41.2/39.0/19.8 |

## Anio a anio, y frente a elegibles

| anio | eventos | efecto | t |
|---|---|---|---|
| 2016 | 436 | +0.0987 | +1.57 |
| 2017 | 2585 | -0.0156 | -0.49 |
| 2018 | 2633 | +0.0360 | +1.20 |
| 2019 | 2750 | -0.0325 | -1.11 |
| 2020 | 2651 | -0.0138 | -0.49 |
| 2021 | 2827 | +0.0225 | +0.82 |
| 2022 | 2361 | -0.0326 | -1.10 |
| 2023 | 2913 | +0.0126 | +0.42 |
| 2024 | 1235 | +0.0503 | +1.12 |

## DIAGNOSTICO (no es prueba): curva entera de z entre elegibles, por veintil de la sesion

y y noche y dia, menos la media de la sesion. Veintil 1 = el cupo de la 004; 20 = el espejo.

| veintil | filas | y | noche | dia |
|---|---|---|---|---|
| 1 | 19487 | +0.0034 | -0.0037 | +0.0034 |
| 2 | 20468 | +0.0168 | +0.0067 | +0.0075 |
| 3 | 20341 | -0.0125 | -0.0037 | -0.0101 |
| 4 | 20566 | +0.0067 | +0.0028 | +0.0036 |
| 5 | 20459 | +0.0156 | +0.0113 | +0.0043 |
| 6 | 20234 | -0.0026 | -0.0033 | +0.0011 |
| 7 | 20373 | +0.0080 | +0.0066 | +0.0016 |
| 8 | 20559 | -0.0046 | +0.0022 | -0.0063 |
| 9 | 20263 | +0.0016 | +0.0026 | -0.0012 |
| 10 | 20833 | +0.0028 | -0.0023 | +0.0054 |
| 11 | 19944 | +0.0007 | -0.0030 | +0.0039 |
| 12 | 20562 | -0.0001 | +0.0020 | -0.0016 |
| 13 | 20260 | -0.0022 | -0.0024 | +0.0006 |
| 14 | 20463 | -0.0209 | -0.0045 | -0.0155 |
| 15 | 20540 | -0.0009 | -0.0018 | +0.0021 |
| 16 | 20362 | -0.0110 | +0.0007 | -0.0106 |
| 17 | 20267 | -0.0021 | -0.0026 | +0.0016 |
| 18 | 20431 | -0.0060 | -0.0013 | -0.0039 |
| 19 | 20378 | -0.0047 | -0.0034 | -0.0014 |
| 20 | 21301 | +0.0115 | -0.0031 | +0.0151 |
pendiente de y sobre el rango de z (de 0 a 1): -0.0107, t -0.91
pendiente de noche sobre el rango de z (de 0 a 1): -0.0062, t -1.24
pendiente de dia sobre el rango de z (de 0 a 1): -0.0015, t -0.14
