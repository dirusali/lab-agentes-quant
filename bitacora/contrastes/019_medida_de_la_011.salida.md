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
