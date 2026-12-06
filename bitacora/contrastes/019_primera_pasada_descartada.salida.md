PRIMERA PASADA, DESCARTADA POR UN FALLO DE DATOS (ver res_007, Lectura del implementador). Las betas de BMC y TIE salian de 20 a 70 por sus precios corruptos. Se guarda solo como constancia; no vale como resultado.

acciones-dia (top 400 liquidez): 796400 | acciones distintas: 575
filas con |r|>60% que se quitan: 23
filas sin rspy (dia sin SPY): 0
filas sin beta de 60 sesiones (se cubren con beta = 1): 18156 (2.28%)
beta: mediana 0.98, p1 -0.15, p99 2.56
filas sin sigma propia (se usa la mediana del corte de ese dia): 0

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
| todas las plazas (cero ventaja) | 0.00 | 3099 | -1796 | 5.78 | 5.02-6.43 | 0.73 | -300870 | 9.24 | 5.02 |
| sin vispera de volumen >= 2x (causal) | 1.61 | 663 | -1634 | 4.86 | 4.42-5.47 | 0.50 | -9667 | 7.61 | 4.27 |
| ORACULO: sin |hueco| >= 4% | 0.49 | 3082 | -1590 | 4.77 | 4.02-5.42 | 0.41 | -301044 | 6.70 | 4.35 |
| ORACULO: sin |hueco| >= 2% | 1.81 | 3071 | -1422 | 3.83 | 3.16-4.22 | 0.27 | -301044 | 5.01 | 3.57 |
| ORACULO: sin |r del dia| >= 8% | 0.29 | 3079 | -1618 | 4.86 | 4.27-5.52 | 0.41 | -300870 | 7.44 | 4.30 |

Prediccion E1: sin ventaja entre 1,6% y 2,8% -> 5.78% (FUERA); oraculo |hueco|>=4% > 1,4% -> 4.77% (si).
Regla de muerte E1 (oraculo < 1,0%): no muere.
sd del libro cubierto con beta: 3099 EUR/dia -> +300 EUR/dia son 0.10 sd (Sharpe anual ~1.5).

## E2. Libro de riesgo constante

sesiones sin prevision (primer dia del tramo): 1 -> ese dia se usa el capital fijo de 150.000
escala c fijada con todo el tramo: capital medio 150,000 EUR; dias en el tope de 300.000: 0.0%; capital minimo 1,728; p10 98,159; p90 196,551
capital medio en tramos malos: 135,163 EUR; fuera: 153,220 EUR

| regla | plazas fuera/dia | sd EUR/dia | percentil 1 | % dias < -1.000 | rango en los 5 sorteos | % dias < -2.000 | peor dia | % < -1.000 en tramos malos | fuera |
|---|---|---|---|---|---|---|---|---|---|
| fijo, cero ventaja (= E1) | 0.00 | 3099 | -1796 | 5.78 | 5.02-6.43 | 0.73 | -300870 | 9.24 | 5.02 |
| RIESGO CONSTANTE, cero ventaja | 0.00 | 3222 | -1606 | 5.42 | 4.62-5.98 | 0.40 | -314934 | 5.92 | 5.32 |
| (descriptivo) riesgo constante con c fijada solo con 2016-2017 | 0.00 | 3463 | -1726 | 6.46 | 5.83-7.08 | 0.62 | -338467 | 7.15 | 6.31 |

(con c de 2016-2017 el capital medio de 2018-06 a 2024-05 sale 163,820 EUR)

dias < -2.000 por sorteo: [12, 9, 7, 6, 6]

| medida | prediccion | resultado | ¿cumple? |
|---|---|---|---|
| % dias < -1.000 | <= 1,0% | 5.42% | no |
| dias < -2.000 | 0 en >= 4 de 5 sorteos | 0 de 5 sorteos con 0 | no |
| % < -1.000 en tramos malos | <= 2,0% | 5.92% | no |
| capital medio en tramos malos | <= 110.000 | 135,163 | no |

Regla de muerte E2 (> 1,3% de dias < -1.000): MUERE (5.42%).

correlacion (log) entre la desviacion prevista del dia y la realizada del libro fijo (media de |pnl| de los 5 sorteos x raiz(pi/2)): 0.05
pnl del libro fijo / desviacion prevista: sd 6.64; p1 -3.31; % por debajo de -2,33 3.94% (normal: 1,0%)

## E3. Ventaja ficticia de +0.03 sigmas diarias por plaza

ventaja media del libro fijo: 316.3 EUR/dia (sigma propia mediana del residuo: 1.39% diario)
| libro | media EUR/dia | sd | percentil 1 | media / |p1| | % dias < -1.000 |
|---|---|---|---|---|---|
| fijo | 295.3 | 8713 | -1716 | 0.1721 | 4.74 |
| riesgo constante | 349.8 | 11262 | -1536 | 0.2277 | 4.53 |

media perdida por el riesgo constante: -18.5% (prediccion < 15%; muere si > 30%)
ganancia en media/|p1|: +32.3% (prediccion > +20%)
Regla de muerte E3: no muere.
(parte sin ruido: ventaja pura escalada / ventaja pura fija = 1.193)
