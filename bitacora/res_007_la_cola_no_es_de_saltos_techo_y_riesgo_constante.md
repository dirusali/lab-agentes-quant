# res_007 — La cola no es de saltos: techo del oráculo con cobertura negociable y libro de riesgo constante (idea 011)

> **Este informe NO lo ha escrito el motor.** La idea 011 (§6) no se puede medir con `criba/correr.py`:
> E1 tiene reglas de oráculo que miran al futuro a propósito (son un techo, no una estrategia) y E2 no
> marca sesiones, pone tamaño. Puesto en `instantes()`, el oráculo saldría como una ventaja de signo enorme
> y falsa. Se ha medido con el contraste `bitacora/contrastes/019_medida_de_la_011.py`, que usa
> `TRAMOS_MALOS` del motor sin tocarlo. Lo que sigue hasta «Lectura del implementador» es la salida
> literal de ese script (`019_medida_de_la_011.salida.md`). **No hay puertas de la criba.**
>
> **No se apunta en `registro_pruebas.csv`**: la idea (§4, último párrafo) dice que no busca signo ni
> elige entre variantes. Si el crítico decide que E2 cuenta como prueba, sería una sola.

**Veredicto según las reglas de la idea (§4):** E1 **no muere** (el oráculo deja un 4,72%, lejos del
1,0% que la mataría), pero su predicción de base falla (5,75%, fuera del rango 1,6-2,8%). **E2 MUERE**
(4,92% de días peores que −1.000 €, frente a un límite de 1,3%). E3 no muere (pierde el 8,9% de la
media), pero falla su predicción de mejora del cociente media/|percentil 1| (+6,4% frente a más del 20%).

```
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
```

## Lectura del implementador

**Qué ha pasado, en una frase.** Cuando el libro se cubre con una cobertura que de verdad se puede
negociar (vender SPY según la beta de cada acción), un libro de 30 × 5.000 € sin ninguna ventaja tiene
días peores que −1.000 € el **5,75%** de las veces, casi el triple que el 2,1% de `contrastes/018`. El
objetivo es el 1%. Ni el oráculo (4,72%) ni el libro de riesgo constante de E2 (4,92%) se acercan.

Más despacio, experimento a experimento:

- **Reproducción de 018.** Sale lo mismo que al creativo: 2,13% frente a 2,12%, y un oráculo de 1,77%
  frente a 1,77%. Las diferencias de centésimas vienen de que corto los datos en mayo de 2024 *antes* de
  contar si una acción tiene 300 sesiones (575 acciones distintas en vez de 579). Los números de 018 son
  buenos **para la cobertura que usaba**.
- **E1: la cobertura buena empeora mucho el libro.** La desviación diaria del libro sube de **484 € a
  695 €**. Ese aumento no son saltos de una acción. Es un componente **común** a todas las plazas: la
  media del corte de 400 acciones no se mueve igual que beta × SPY. Lo he medido aparte, como
  descriptivo: la media diaria del residuo de las 400 tiene una desviación del 0,34%, que en 150.000 €
  son **509 €/día**. Y √(695² − 484²) = 499 €: cuadra casi exacto. Un libro de 30 acciones al azar va,
  en el fondo, comprado de «la acción media» y vendido de SPY, que pondera por tamaño. Esa diferencia se
  mueve sola, y la cobertura con SPY no la quita.
  - El diagnóstico de la idea **sobrevive, y reforzado**: ni sabiendo de antemano qué plazas van a abrir
    con un hueco de más del 4% se baja del 4,72% (del 3,80% si se quitan las de más del 2%). **Un
    calendario de resultados no arregla la cola.** La condición de muerte de E1 (oráculo < 1,0%) queda muy
    lejos.
  - Lo que falla es el **nivel** que predijo la idea (1,6-2,8%), porque se apoyaba en una cobertura que
    no se puede negociar.
- **E2 muere.** El libro dimensionado por la dispersión prevista deja un 4,92% de días malos (límite de
  muerte: 1,3%; predicción: ≤ 1,0%). Hay días peores que −2.000 € en los cinco sorteos (de 4 a 7 por
  sorteo; la predicción era ninguno en al menos cuatro). En tramos malos sí mejora mucho: del 9,24% al
  5,75%, pero la predicción era ≤ 2,0%. El capital medio en tramos malos baja a 126.000 € (predicción:
  ≤ 110.000 €). La previsión acierta algo: la correlación entre la desviación prevista y la realizada es
  de 0,45. Pero se queda corta en nivel, porque el libro se mueve 1,39 veces lo previsto. La previsión
  mide la dispersión **entre** acciones, y lo que ahora pone la cola es el componente **común** de E1,
  que esa medida no ve.
- **E3 no muere, pero no hace lo que prometía.** Con la ventaja ficticia de +0,03σ por plaza (73 €/día
  en el libro fijo), el riesgo constante pierde el 8,9% de la media en euros (límite de muerte: 30%;
  predicción: < 15%, y la cumple). Pero el cociente media/|percentil 1| solo mejora un **+6,4%**, y la
  predicción era más de un +20%. De esa pérdida del 8,9%, solo un 3,9% es de la ventaja en sí (fila
  «parte sin ruido»). El resto es ruido de los sorteos.

**Lo que he tenido que decidir yo.**
- **No he usado `correr.py`**, aunque el encargo de la vuelta decía «córrela con la criba a 400
  acciones». La idea no trae muestreo, y dice expresamente por qué (§6). Un oráculo en `instantes()`
  saldría como una ventaja de signo falsa y gastaría una línea del registro. Lo he medido como la 010:
  con un contraste aparte, que **sí** usa el universo de 400 por liquidez. Coste: ~1 minuto, no 26.
- **Una pasada descartada, por un fallo de datos (arreglado y escrito).** En la primera pasada, el peor
  día del libro salía en −300.870 €. La causa: BMC y TIE (los precios corruptos que la idea ya avisa en
  A.7) tienen retornos falsos de −90% y +800%. 018 quita esas filas del libro, pero seguían dentro de la
  ventana de 60 días de la beta, y salían betas de 20 a 70. Lo he arreglado quitando de esa ventana los
  retornos con |r| > 60%, la misma regla de limpieza de 018. Una ventana que contenga uno se queda sin
  beta y esa plaza se cubre con beta = 1. Las conclusiones no cambian: en la pasada mala, el libro sin
  ventaja daba 5,78%, el oráculo 4,77% y E2 moría igual. La salida está en
  `contrastes/019_primera_pasada_descartada.salida.md`. No es una segunda prueba con otros parámetros:
  es el mismo cálculo sin el dato roto.
- **Beta**: covarianza y varianza de 60 sesiones con 60 obligatorias, desplazada un día (solo datos
  hasta D-1). El 2,32% de las plazas no tienen 60 sesiones (acciones nuevas o ventanas con un dato
  corrupto) y se cubren con **beta = 1**. Quedan betas grandes de verdad: CVNA y SMCI llegan a pasar de 5
  en algunos tramos. No las he tocado.
- **Sorteos**: la misma semilla y el mismo orden de filas que 018, para que las plazas de cada día sean
  las mismas en todas las reglas y en las dos coberturas.
- **E2, qué residuo**: la idea dice «retornos residuales» sin decir de qué cobertura. He usado el
  residuo de E1 (r − beta × SPY), porque E2 se construye sobre el libro de E1. Para ŝ_D he usado la
  fórmula principal (media exponencial con vida media de 10 sesiones de la dispersión transversal, hasta
  D-1, × √30 × 5.000 €), no la alternativa «desviación de 20 días del propio libro».
- **E2, escala**: la constante que fija el capital medio en 150.000 € se ha calculado con todo el tramo,
  como dice la versión principal de la idea. La variante que la idea ofrece «si el crítico lo prefiere»
  (escala fijada con 2016-2017) está en la tabla **solo como descriptivo**. Sale mejor (2,58%), pero no
  por prever mejor: con esa escala, el capital medio de 2018 en adelante cae a 119.000 €, y con menos
  capital hay menos días malos. No es un rescate de E2. El tope de 300.000 € no se ha alcanzado ningún
  día. El primer día del tramo no tiene previsión y lleva el capital fijo.
- **E3, qué σ**: la idea dice «+0,03σ diaria por plaza» sin decir de qué σ. He usado la desviación de
  60 sesiones (mínimo 20), hasta D-1, del residuo frente a SPY de cada acción (mediana: 1,39% diario).
  Las 3 filas sin ese dato toman la mediana del corte de ese día. El cociente media/|percentil 1| se
  calcula sobre los 5 sorteos juntos.
- **Comprobación de mirar al futuro**: liquidez, volumen de la víspera, beta, σ propia y previsión de
  dispersión van todos desplazados al menos un día. Las reglas de oráculo miran al futuro **a propósito**
  y solo sirven como techo. Queda una cosa heredada de 018: las 23 filas con |r| > 60% se quitan
  mirando el retorno del propio día. Es limpieza de datos corruptos y afecta al 0,003% de las filas.
- **Examen**: cada serie se corta en 2024-05-31 nada más leerla. No se ha leído ningún minuto.
- **Registro**: no apunto fila, porque lo dice la idea. Tampoco es una repetición de ninguna fila:
  ninguna de las 6 mide el riesgo del libro.

**Lo que no se puede concluir de esto.**
- **Que la cola de 30 × 5.000 € sea irreducible.** E2 muere con *su* predictor, que es la dispersión
  entre acciones. Pero lo que pone la cola con la cobertura negociable es el componente común (la acción
  media contra SPY, ~509 €/día). Ese predictor no lo ve, y la cobertura con SPY no lo quita. Un libro
  que cubriera también ese componente (con una cesta equiponderada, o con largos y cortos a partes
  iguales) podría volver a parecerse a 018. **Eso sería una idea nueva, con su propia predicción y su
  propia muerte. No la he probado.** La idea 011 dice que, si E2 muere, no se reintenta con otra
  ventana: no lo he hecho.
- **Que los números de 018 estuvieran mal.** Son correctos y se reproducen. Lo que pasa es que medían
  un libro que no se puede montar tal cual: cubrirse con la media del día de las 400 exige conocer esa
  media, y no hay un instrumento que la replique sin coste.
- **Cuánto pesa la estación.** Los tramos malos son unas 350 de las 1.991 sesiones, y se concentran en
  tres episodios (2018 T4, marzo-abril de 2020 y 2022). La mejora de E2 en tramos malos (del 9,24% al
  5,75%) viene de esos tres episodios, no de 350 días independientes.
- **La precisión de los porcentajes.** Los 5 sorteos comparten los mismos 1.991 días, así que no son 5
  muestras independientes. El rango entre sorteos (por ejemplo, 5,07-6,38% en el libro sin ventaja) mide
  el azar de qué acciones toca, no el error por tener solo ocho años de mercado. Con ~115 días malos
  por sorteo, ese segundo error es del orden de ±0,5 puntos. Ninguna conclusión de arriba depende de
  esa diferencia: todas están a 3 puntos o más del 1%.
- **E3 no dice nada de la media real.** La ventaja es inventada y constante. Que el riesgo constante
  cueste un 9% de media no dice nada sobre si hay alguna ventaja que cobrar. Para el objetivo, la
  desviación del libro cubierto con beta es de 695 €, así que +300 €/día son 0,43 desviaciones
  diarias (Sharpe anual ~6,9; con la cobertura de 018 salía ~9,8).

**Para el crítico y el humano (propuesta 012).** La recomendación de la propuesta, «no pedir el
calendario para el riesgo», **sale reforzada**: el techo del oráculo empeora con la cobertura
negociable (4,72%). Pero la frase «la cola se resuelve por tamaño» de la propuesta (§1, §2) **no se
sostiene**: E2 ha muerto. Con lo medido hoy, la cola no la quitan ni el calendario ni el tamaño dinámico.
Lo que más la mueve es **qué cobertura** se usa: 2,1% con la media del corte frente a 5,75% con
beta × SPY.

**Coste**: ~1 minuto de servidor (dos pasadas de ~20 segundos, una descartada, más dos comprobaciones
de diagnóstico de segundos). No se ha usado `correr.py`.
