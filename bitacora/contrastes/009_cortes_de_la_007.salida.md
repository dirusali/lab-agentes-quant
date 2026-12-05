filas 564231 | eventos 14716 | eventos no elegibles (deberia ser 0) 0 | elegibles 300894

## Puerta 2 (pago de barrera), dos controles

| medida | control | efecto | t | sesiones |
|---|---|---|---|---|
| pago | todas sin evento (motor) | -0.0119 | -1.96 | 1857 |
| pago | elegibles sin evento | -0.0125 | -2.04 | 1857 |

## Medida principal y reparto, frente a elegibles de la misma sesion

| medida | tramo | efecto (sigmas) | t agrupado | sesiones |
|---|---|---|---|---|
| y | todo | +0.0099 | +0.89 | 1857 |
| y | tramos malos | -0.0233 | -0.97 | 312 |
| y | fuera | +0.0157 | +1.27 | 1545 |
| y_res | todo | +0.0104 | +0.93 | 1857 |
| y_res | tramos malos | -0.0262 | -1.09 | 312 |
| y_res | fuera | +0.0167 | +1.35 | 1545 |
| noche | todo | +0.0047 | +0.70 | 1857 |
| noche | tramos malos | -0.0061 | -0.49 | 312 |
| noche | fuera | +0.0066 | +0.87 | 1545 |
| dia | todo | -0.0040 | -0.45 | 1857 |
| dia | tramos malos | -0.0206 | -0.93 | 312 |
| dia | fuera | -0.0011 | -0.12 | 1545 |
| pago | todo | -0.0125 | -2.04 | 1857 |
| pago | tramos malos | -0.0078 | -0.49 | 312 |
| pago | fuera | -0.0133 | -2.01 | 1545 |

## Por tercio de liquidez (dentro de la sesion, entre elegibles)

| medida | tercio | efecto | t | sesiones |
|---|---|---|---|---|
| y | 1 (menos liquido) | -0.0002 | -0.01 | 1838 |
| y | 2 (medio) | +0.0083 | +0.42 | 1750 |
| y | 3 (mas liquido) | +0.0255 | +1.13 | 1586 |

eventos por tercio: {1.0: 6738, 2.0: 4631, 3.0: 3347}

| | eventos | elegibles sin evento |
|---|---|---|
| beta 60d media | 0.991 | 0.974 |
| primera barrera saltada por hueco | 10.68% | 8.05% |
| reparto etiquetas (obj/medio/stop) | 42.0/36.4/21.5 | 40.7/39.8/19.5 |

## Anio a anio, y frente a elegibles

| anio | eventos | efecto | t |
|---|---|---|---|
| 2016 | 416 | -0.0069 | -0.08 |
| 2017 | 1852 | +0.0058 | +0.14 |
| 2018 | 1853 | +0.0194 | +0.63 |
| 2019 | 2045 | +0.0751 | +2.89 |
| 2020 | 1894 | +0.0024 | +0.09 |
| 2021 | 2088 | +0.0285 | +1.06 |
| 2022 | 1639 | -0.0244 | -0.95 |
| 2023 | 2027 | -0.0130 | -0.39 |
| 2024 | 902 | -0.0545 | -1.02 |

## DIAGNOSTICO (no es prueba): curva entera de z entre elegibles, por veintil de la sesion

y y noche y dia, menos la media de la sesion. Aqui z = log del cociente de volumen: veintil 20 = el cupo de la 007 (volumen alto).

| veintil | filas | y | noche | dia |
|---|---|---|---|---|
| 1 | 14143 | +0.0011 | +0.0032 | +0.0015 |
| 2 | 15054 | +0.0115 | +0.0103 | +0.0045 |
| 3 | 15047 | -0.0114 | -0.0014 | -0.0070 |
| 4 | 15166 | +0.0016 | -0.0024 | +0.0059 |
| 5 | 15077 | -0.0091 | -0.0032 | -0.0034 |
| 6 | 14923 | +0.0042 | +0.0072 | -0.0007 |
| 7 | 14994 | -0.0023 | +0.0003 | -0.0005 |
| 8 | 15155 | -0.0019 | +0.0012 | -0.0012 |
| 9 | 14948 | +0.0007 | -0.0003 | +0.0030 |
| 10 | 15437 | +0.0123 | +0.0007 | +0.0130 |
| 11 | 14612 | -0.0045 | -0.0045 | +0.0011 |
| 12 | 15228 | +0.0008 | +0.0007 | +0.0003 |
| 13 | 14875 | -0.0070 | -0.0126 | +0.0039 |
| 14 | 15078 | -0.0146 | -0.0034 | -0.0116 |
| 15 | 15195 | +0.0113 | +0.0027 | +0.0072 |
| 16 | 15001 | -0.0182 | -0.0094 | -0.0098 |
| 17 | 14886 | -0.0075 | +0.0007 | -0.0107 |
| 18 | 15131 | +0.0069 | +0.0048 | -0.0023 |
| 19 | 14970 | +0.0163 | +0.0041 | +0.0076 |
| 20 | 15974 | +0.0086 | +0.0012 | -0.0012 |
pendiente de y sobre el rango de z (de 0 a 1): +0.0030, t +0.40
pendiente de noche sobre el rango de z (de 0 a 1): -0.0034, t -0.81
pendiente de dia sobre el rango de z (de 0 a 1): -0.0034, t -0.52
