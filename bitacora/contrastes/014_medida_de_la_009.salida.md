filas 564231 | eventos 11239 | sesiones con evento 406 | eventos no elegibles (deberia ser 0) 0 | eventos fuera de lunes (deberia ser 0) 0 | filas elegibles en sesiones con evento 113186
eventos por sesion: media 27.7, min 25, max 31

## Puerta 2 (pago de barrera, no decide), dos controles

| medida | control | efecto | t | sesiones | eventos |
|---|---|---|---|---|---|
| pago | todas sin evento (motor) | -0.0018 | -0.16 | 406 | 11239 |
| pago | elegibles sin evento, mismo lunes | -0.0019 | -0.17 | 406 | 11239 |

## Medida que decide, frente a elegibles del mismo lunes

| medida | tramo | efecto (sigmas) | t agrupado | sesiones | eventos |
|---|---|---|---|---|---|
| y | todo | +0.0069 | +0.35 | 406 | 11239 |
| y | tramos malos | -0.0262 | -0.59 | 75 | 2161 |
| y | fuera de tramos malos | +0.0148 | +0.68 | 331 | 9078 |
| y_res | todo | -0.0112 | -0.61 | 406 | 11239 |
| y_res | tramos malos | +0.0109 | +0.27 | 75 | 2161 |
| y_res | fuera de tramos malos | -0.0165 | -0.80 | 331 | 9078 |
| pago | todo | -0.0019 | -0.17 | 406 | 11239 |
| pago | tramos malos | +0.0129 | +0.55 | 75 | 2161 |
| pago | fuera de tramos malos | -0.0054 | -0.44 | 331 | 9078 |

## Control de beta: y con beta_60d como covariable dentro de la sesion

| | coeficiente | t |
|---|---|---|
| evento (con beta controlada) | +0.0055 | +0.29 |
| beta_60d | +0.0017 | +0.08 |

| | marcadas | elegibles sin marca |
|---|---|---|
| beta 60d media | 0.791 | 0.999 |
| vol. residual diaria media (D-1) | 0.0084 | 0.0168 |
| ret medio a 5 dias | +0.2045% | +0.2830% |
| reparto etiquetas (obj/medio/stop) | 46.0/30.3/23.6 | 40.7/39.4/19.9 |

## Anio a anio (y frente a elegibles), y cuanto del total pone cada anio

Aporte del anio = efecto del anio x eventos del anio / suma de eso en todos los anios.

| anio | eventos | efecto | t | aporte al total |
|---|---|---|---|---|
| 2016 | 486 | -0.0052 | -0.05 | -3% |
| 2017 | 1351 | +0.0085 | +0.15 | 15% |
| 2018 | 1362 | -0.0678 | -0.95 | -118% |
| 2019 | 1384 | +0.0573 | +0.87 | 102% |
| 2020 | 1392 | -0.0031 | -0.06 | -5% |
| 2021 | 1485 | -0.0006 | -0.01 | -1% |
| 2022 | 1560 | +0.0383 | +0.84 | 77% |
| 2023 | 1559 | -0.0037 | -0.09 | -7% |
| 2024 | 660 | +0.0502 | +0.71 | 42% |

## Concentracion: por ticker

tickers distintos marcados: 214; los 10 que mas: BRK-B(390), APH(329), HON(276), AJG(265), AME(265), JNJ(244), ITW(224), GL(213), ACN(213), BRO(209); cuota de los 10 primeros: 23.4%

## DIAGNOSTICO (no es prueba): curva entera de vol. residual entre elegibles del lunes

Decil 1 = el cupo de la 009 (las mas tranquilas). y menos la media de su sesion.

| decil | filas | y | y_res |
|---|---|---|---|
| 1 | 11175 | +0.0057 | -0.0109 |
| 2 | 11300 | +0.0057 | +0.0033 |
| 3 | 11322 | -0.0077 | -0.0071 |
| 4 | 11319 | +0.0037 | +0.0004 |
| 5 | 11397 | +0.0107 | +0.0091 |
| 6 | 11259 | -0.0111 | -0.0099 |
| 7 | 11282 | -0.0035 | -0.0011 |
| 8 | 11361 | -0.0148 | -0.0112 |
| 9 | 11259 | +0.0021 | +0.0043 |
| 10 | 11512 | +0.0089 | +0.0225 |
pendiente de y sobre el rango de vol. residual (0 = mas tranquila, 1 = mas ruidosa): -0.0033, t -0.11
pendiente de yr sobre el rango de vol. residual (0 = mas tranquila, 1 = mas ruidosa): +0.0178, t +0.65
