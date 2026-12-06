acciones-dia (top 400 liquidez): 796400 | acciones distintas: 579
filas con |r|>60% que se quitan: 23 -> {'BMC': 11, 'TIE': 9, 'AAPL': 1, 'KDP': 1, 'PCG': 1}

## Caidas grandes de una accion en un dia, y cuanto avisa el volumen de la vispera

| caida | % de acciones-dia | parte con hueco >= la mitad | vispera con vol >= 2x | resto con vol >= 2x |
|---|---|---|---|---|
| <= -10% | 0.248% | 71% | 21% | 5.3% |
| <= -15% | 0.075% | 77% | 31% | 5.3% |
| <= -20% | 0.027% | 71% | 38% | 5.4% |
| <= -30% | 0.004% | 72% | 62% | 5.4% |

## Libro de 30 x 5000 EUR cubierto con la media del corte, 1991 sesiones x 5 sorteos

| regla | plazas quitadas/dia | sd EUR/dia | percentil 1 | % dias < -1.000 | % dias < -2.000 | peor dia | % < -1.000 en tramos malos | fuera |
|---|---|---|---|---|---|---|---|---|
| todas las plazas (cero ventaja) | 0.00 | 484 | -1244 | 2.12 | 0.13 | -3019 | 4.56 | 1.59 |
| sin vispera de volumen >= 2x (causal) | 1.61 | 454 | -1173 | 1.70 | 0.12 | -3551 | 3.83 | 1.23 |
| ORACULO: sin |hueco| >= 4% | 0.48 | 451 | -1193 | 1.77 | 0.22 | -3462 | 3.77 | 1.33 |
| ORACULO: sin |hueco| >= 2% | 1.81 | 433 | -1199 | 1.84 | 0.13 | -3081 | 3.83 | 1.41 |
| ORACULO: sin |r del dia| >= 8% | 0.29 | 487 | -1237 | 1.87 | 0.42 | -5072 | 4.79 | 1.23 |

Dias < -1.000 (cero ventaja): la peor plaza pone en mediana el 32% de la perdida; en el 22% de ellos la peor plaza pierde 700 EUR o mas.
Media que haria falta para el objetivo con esta sd: +300 EUR/dia -> 0.62 sd diarias (Sharpe anual ~9.8).
