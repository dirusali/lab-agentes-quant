# res_008 — El salto de la subasta de cierre, devuelto por la noche (idea 012)

> **Este informe NO lo ha escrito el motor.** La idea 012 (§7) no se puede medir con `criba/correr.py`:
> la apuesta va del cierre de D a la **apertura** de D+1, cada evento lleva su propio signo, y la decisión
> usa el cierre oficial de D (es un techo, no una estrategia). Se ha medido con el contraste
> `bitacora/contrastes/021_medida_de_la_012.py`, que usa `ols_agrupado`, `dentro_de_sesion`, `listón` y
> `TRAMOS_MALOS` del motor sin tocarlos. Lo que sigue hasta «Lectura del implementador» es la salida
> literal de ese script (`021_medida_de_la_012.salida.txt`; las líneas de progreso están quitadas).
> **No hay puertas 1, 2 ni 3 de la criba.**
>
> Está apuntado como **prueba n.º 7** de `registro_pruebas.csv` (listón |t| 1,97), como pide la idea (§5).
> Las columnas `rango_extra`, `t1` y `aporte` van vacías: son medidas de la criba que aquí no existen.

**Veredicto según las reglas de la idea (§4): MUERE por su medida principal (resultado 1).** El pago
del décimo superior es **+0,036σ de la noche**, con t 4,12. El efecto existe (t por encima del listón
de 1,97), pero la idea fijó la muerte en < +0,08σ_n y predijo +0,12. El intervalo del 95% llega hasta
~+0,054, así que no cabe +0,08. Además, el libro en euros sin cubrir tiene un 4,3% de noches peores que
−1.000 € (> 1%), que según la propia idea mata también los resultados 2 y 3.

```
acciones-dia (top 400 liquidez): 796800 | acciones distintas: 575 | sesiones: 1992
filas con |r del dia| > 60% que se quitan: 23
filas sin noche siguiente (ultima sesion del tramo o fin de serie): 406
noches con |simple| > 60% que se quitan (TIE, BMC, splits): 16
noches cuya sesion siguiente no es la de SPY (huecos en la serie) que se quitan: 9
filas sin beta de 60 noches (beta = 1): 18398 (2.31%)
filas sin sigma_n (menos de 20 noches) que se quitan: 2
[11s] diario listo: 796344 filas
[440s] minutos leidos
sin vela de 09:30: 18382 | con menos de 3 velas con volumen en 15:49-15:53 o 15:54-15:58 (incluye medias sesiones): 7380
dias con |k - 1| > 2% (diario y minutos no casan) que se quitan: 98736 (13.51%)
elegibles: 632078 de 796344 (79.4%), sesiones: 1981
filas sin sigma diaria (solo afecta a las columnas en sigma diaria): 340
sigma_n mediana 0.659% por noche; sigma diaria mediana 1.383%
salto: mediana |salto| 6.7 pb; p99 43.9 pb; en el decimo superior mediana |salto| 16.9 pb, mediana |z| 0.36 sigma_n
eventos (decimo superior): 64108, por sesion: mediana 32; al alza 32795, a la baja 31313

## Medida principal (P en sigmas de la noche, decimo superior, menos la media de las elegibles de la sesion)

| corte | eventos | sesiones | P | t |
|---|---|---|---|---|
| **todo 2016-06 a 2024-05** | 64108 | 1981 | +0.0364 | 4.12 |
| sin restar la media de la sesion (P bruto, descriptivo) | 64108 | 1981 | +0.0495 | 4.54 |
| en sigmas DIARIAS (descriptivo) | 64072 | 1981 | +0.0140 | 4.25 |
| tramos malos | 10952 | 352 | +0.0269 | 1.17 |
| resto (al alza) | 53156 | 1629 | +0.0383 | 4.02 |
| M4 saltos al alza (se vende) | 32795 | 1854 | +0.0421 | 3.26 |
| M4 saltos a la baja (se compra) | 31313 | 1863 | +0.0304 | 2.12 |
| año 2016 | 3834 | 126 | +0.0640 | 1.58 |
| año 2017 | 7689 | 249 | +0.0267 | 1.07 |
| año 2018 | 7751 | 249 | +0.0586 | 1.93 |
| año 2019 | 7952 | 250 | +0.0675 | 2.39 |
| año 2020 | 8261 | 253 | +0.0693 | 3.10 |
| año 2021 | 8428 | 252 | +0.0417 | 2.03 |
| año 2022 | 7728 | 250 | +0.0013 | 0.06 |
| año 2023 | 8729 | 248 | +0.0062 | 0.27 |
| año 2024 | 3736 | 104 | -0.0260 | -0.71 |

(descriptivo) dentro_de_sesion del motor, decimo superior contra el resto de elegibles: +0.0405 sigma_n, t 4.12
liston para la prueba n.º 7: 1.97

## Pendientes dentro de la sesion: residual de la noche ~ salto + placebo (todas las elegibles)

fraccion devuelta del salto (subasta): +21.1% (t de la pendiente -6.46)
fraccion devuelta del placebo (continuo): +11.2% (t -3.05)
(descriptivo, solo decimo superior) salto +27.1% (t -4.78), placebo +9.7% (t -1.53)
M1: subasta +21.1% frente a 1,5 x placebo = +16.9% -> CUMPLE
(descriptivo) P del decimo superior de |placebo/sigma_n|, apostando contra el placebo: +0.0325 sigma_n, t 3.62, 64108 eventos

## M2 — dosis: P por quintiles de |salto/sigma_n| dentro de la sesion

| quintil | eventos | sesiones | P | t |
|---|---|---|---|---|
| Q1 | 125601 | 1977 | -0.0133 | -3.42 |
| Q2 | 126424 | 1978 | -0.0140 | -4.06 |
| Q3 | 126429 | 1980 | -0.0080 | -2.47 |
| Q4 | 126424 | 1978 | +0.0069 | 1.88 |
| Q5 | 127200 | 1981 | +0.0281 | 5.24 |
monotona creciente: no

## M3 — calendario de obligaciones (terceros viernes trimestrales, ultimo viernes de junio, ultimo dia habil del mes)

sesiones del calendario: 129 de 1981
|salto| medio (todas las elegibles): calendario 13.1 pb, resto 9.0 pb, cociente 1.45
|salto/sigma_n| medio: calendario 0.200, resto 0.139, cociente 1.44
| corte | eventos | sesiones | P | t |
|---|---|---|---|---|
| decimo superior, dias de calendario | 4128 | 129 | +0.0549 | 1.73 |
| decimo superior, resto de dias | 59980 | 1852 | +0.0351 | 3.83 |

## E — lo que queda de la apertura al cierre de D+1 (en sigmas diarias, decimo superior)

| corte | eventos | sesiones | E | t |
|---|---|---|---|---|
| E, todo | 64072 | 1981 | +0.0006 | 0.12 |
| E, tramos malos | 10952 | 352 | +0.0116 | 0.86 |
| E, resto | 53120 | 1629 | -0.0016 | -0.29 |

## Libro techo en euros: cada noche los eventos del decimo superior se reparten 150.000 EUR

apuestas por noche: mediana 32, min 1, max 37; EUR por apuesta mediana 4,688
| libro | media EUR/noche | sd | Sharpe anual | % noches < -1.000 | noches < -2.000 | peor noche | asimetria | media en tramos malos |
|---|---|---|---|---|---|---|---|---|
| sin cubrir, bruto | +84.8 | 976 | 1.38 | 4.29 | 21 | -8,933 (2020-03-11) | 5.59 | +213.4 |
| sin cubrir, neto de 0.35 $/orden | +62.1 | 976 | 1.01 | 4.75 | 21 | -8,955 (2020-03-11) | 5.59 | +191.6 |
| sin cubrir, neto de 1.00 $/orden | +20.1 | 977 | 0.33 | 5.10 | 22 | -8,997 (2020-03-11) | 5.60 | +151.2 |
| cubierto beta x SPY (descriptivo), bruto | +44.4 | 379 | 1.86 | 0.71 | 0 | -1,912 (2020-03-11) | 2.09 | +35.5 |
| cubierto beta x SPY (descriptivo), neto de 0.35 $/orden | +21.8 | 379 | 0.91 | 0.76 | 0 | -1,935 (2020-03-11) | 2.11 | +13.7 |
| cubierto beta x SPY (descriptivo), neto de 1.00 $/orden | -20.3 | 379 | -0.85 | 0.81 | 0 | -1,976 (2020-03-11) | 2.16 | -26.8 |

peores 5 noches del libro sin cubrir (bruto):
  2020-03-11: -8,933 EUR (32 apuestas)
  2020-03-06: -6,366 EUR (30 apuestas)
  2020-02-27: -4,195 EUR (32 apuestas)
  2020-06-15: -4,169 EUR (34 apuestas)
  2022-12-12: -3,487 EUR (31 apuestas)
contribucion por año al libro sin cubrir neto de 0,35 $ (EUR/noche):
  2016: +20, 2017: +57, 2018: +89, 2019: +41, 2020: +231, 2021: +57, 2022: +4, 2023: -5, 2024: +11

## Diagnostico (descriptivo, no decide nada): ¿casan el diario y los minutos?

dias quitados por |k-1| > 2%, por año (% de las acciones-dia de ese año):
  2016: 18.4%, 2017: 17.0%, 2018: 16.1%, 2019: 15.0%, 2020: 14.5%, 2021: 13.4%, 2022: 10.1%, 2023: 8.7%, 2024: 7.3%
  mediana de k en los quitados: 0.5000 | % con k < 1: 95.3%
  acciones con mas dias quitados: AVGO 1975, CMCSA 1975, FAST 1975, LRCX 1974, ORLY 1973, ILMN 1971, WDC 1968, LEN 1964, APH 1951, NOW 1950
|k-1| en las elegibles: mediana 0.0 pb, p90 0.0 pb; en el decimo superior: mediana 0.0 pb, p90 0.0 pb
| corte del decimo superior por |k-1| | eventos | sesiones | P | t |
|---|---|---|---|---|
| |k-1| en [0.0%, 0.1%) | 62730 | 1981 | +0.0347 | 3.88 |
| |k-1| en [0.1%, 0.5%) | 1224 | 743 | +0.1214 | 1.85 |
| |k-1| en [0.5%, 2.1%) | 154 | 111 | +0.0516 | 0.33 |
corr(salto, log k) en las elegibles: +0.010

## Veredicto por las reglas de la idea (§4)

| medida | prediccion | resultado | que la mata | ¿muere? |
|---|---|---|---|---|
| P decimo superior | +0,12 sigma_n | +0.0364 (t 4.12; liston 1.97) | < +0,08 | SI |
| fraccion devuelta (subasta) | ~35% | +21.1% | < 15% | no |
| M1 placebo continuo | <= 10%; subasta >= 1,5 x placebo | placebo +11.2%; 1,5 x = +16.9% | subasta < 1,5 x placebo | no |
| M2 dosis | monotona | -0.013, -0.014, -0.008, +0.007, +0.028 | plana o al reves | falla |
| tramos | los dos >= 0 | malos +0.0269 (t 1.17); resto +0.0383 (t 4.02) | uno < 0 con t < -1 | no |
| M4 simetria | los dos > 0 | alza +0.0421, baja +0.0304 | uno <= 0 | no |
| M3 calendario | |salto| >= 1,5x y P no menor | 1.45x; P +0.0549 vs +0.0351 | no mayor -> mecanismo debil | debil |

[444s] fin
```

## Lectura del implementador

**Qué ha pasado, en una frase.** Cuando el cierre oficial se separa del precio de los cinco minutos
anteriores, la noche sí devuelve parte de esa separación: alrededor de una quinta parte. El efecto se
ve claramente (t 4,1). Pero apostar contra el décimo de acciones con más salto paga **+0,036σ de la
noche por apuesta**, un tercio de lo que predijo la idea (+0,12) y menos de la mitad de su umbral de
muerte (+0,08). Desde 2022 no paga nada.

Más despacio:

- **El tamaño.** La σ de la noche de una acción típica es del 0,66%, así que +0,036σ_n son unos
  **2,4 puntos básicos por apuesta**. En σ diarias son +0,014σ (t 4,25), que es el número comparable con
  las siete pruebas anteriores (todas entre −0,011 y +0,011σ diarias). Es lo más alto que ha medido el
  laboratorio, y la primera vez que una medida de signo pasa el listón, pero queda lejos de lo que pide
  la cuenta del objetivo.
- **El mecanismo, a medias.**
  - La subasta devuelve el **21%** de su salto (predicción ~35%; muere por debajo del 15%: no muere).
  - El movimiento continuo de las 15:49-15:53 a las 15:54-15:58 devuelve el **11%**. M1 pide que la
    subasta devuelva al menos 1,5 × 11% = 16,9%. **Pasa, pero por poco:** 21,1% frente a 16,9%.
  - Hay un dato que matiza M1, y que no estaba entre sus reglas: si en vez de pendientes se mira el
    **pago** del décimo superior, apostar contra el movimiento continuo da +0,033σ_n (t 3,62), casi lo
    mismo que contra la subasta (+0,036). Por apuesta, la subasta añade poco a «los últimos minutos
    se devuelven».
- **M2 (dosis): falla por la regla literal, aunque la forma es casi la predicha.** Por quintiles de
  |salto|/σ_n: −0,013, −0,014, −0,008, +0,007, +0,028. La regla pide que suba siempre, y Q2 es 0,0007
  más bajo que Q1, una diferencia muy por debajo de su error. De Q2 a Q5 sí sube. Que Q1-Q3 sean
  negativos es mecánico: a cada apuesta se le resta la media de todas las elegibles de su sesión, así
  que los quintiles suman cero.
- **M3 (calendario): mecanismo débil por la regla literal.** En los días de vencimiento trimestral,
  reconstitución de Russell y fin de mes, el |salto| medio es **1,45 veces** el del resto; la idea pedía
  ≥ 1,5. El pago esos días es mayor (+0,055 frente a +0,035), pero con 129 sesiones y t 1,73.
- **M4 (simetría): cumple.** Saltos al alza +0,042 (t 3,26); a la baja +0,030 (t 2,12).
- **Tramos: cumple.** Malos +0,027 (t 1,17); resto +0,038 (t 4,02).
- **E (lo que se puede ejecutar con OHLCV): cero, como predijo la idea.** Entrando en la apertura de
  D+1 conociendo el salto queda +0,0006σ diarias (t 0,12). Ya en la apertura no queda nada que
  cobrar: todo lo que hay se lo lleva la noche.
- **Euros (libro techo, 150.000 € repartidos cada noche entre las ~32 apuestas).**
  - **Sin cubrir**: +85 €/noche brutos, +62 € netos con 0,35 $ por orden, +20 € netos con 1 $. La
    desviación es de 976 €/noche, y el Sharpe anual neto queda entre 0,3 y 1,0, frente al 6-10 de la
    idea. Un **4,3%** de las noches pierden más de 1.000 €, 21 noches más de 2.000 €, y la peor es el
    11-mar-2020 con −8.933 €.
  - **Cubierto con β × SPY** (descriptivo; la idea no lo pedía): +44 € brutos y +22 € netos a 0,35 $,
    con desviación de 379 € y un 0,71% de noches < −1.000 €. Con 1 $ por orden, pierde 20 €/noche.
  - La idea esperaba una desviación de ~190 € suponiendo apuestas independientes y un libro neutral
    «sin forzarlo». Salen 976 €: **el libro no es neutral noche a noche.** Lo más probable, aunque no lo
    he medido, es que el salto tenga el mismo signo en muchas acciones la misma noche (la subasta mueve
    al mercado entero), y el libro quede comprado o vendido de mercado justo esa noche.
  - La cola **no** es izquierda, que era lo que temía la idea: la asimetría es de +5,6 sin cubrir y de
    +2,1 cubierto.

**Lo que he tenido que decidir yo.**
- **No he usado `correr.py`**, aunque el encargo de la vuelta decía «córrela con la criba a 400
  acciones». La idea no trae muestreo, y dice por qué (§7): `correr.py` mide de cierre a cierre a 5
  sesiones, y esta apuesta dura una noche. Lo he medido como la 010 y la 011: con un contraste aparte y
  el mismo universo de 400 acciones por liquidez. Coste: ~15 minutos, no 26.
- **VWAP**: precio típico (máximo + mínimo + cierre)/3 de cada vela, ponderado por el volumen. La idea
  no decía con qué precio de la vela.
- **Velas necesarias**: la vela de las 09:30 (para k) y al menos 3 de 5 velas con volumen en cada
  ventana (15:49-15:53 y 15:54-15:58). Con esto caen las medias sesiones, que cierran a las 13:00.
  Se pierden 18.382 días sin vela de las 09:30 y 7.380 con pocas velas.
- **Noches rotas**: la regla de 019 (|r| > 60%) también la aplico a la propia noche (16 noches: TIE,
  BMC, el split 4:1 de AAPL de agosto de 2020 y el dividendo especial de KDP de 2018) y la quito de las
  ventanas de β y σ. Se decide mirando la noche misma: es limpieza de datos, como las 23 filas de 019.
- **La sesión siguiente** de la acción tiene que ser la siguiente de SPY (se quitan 9 noches con hueco).
- **β de la noche**: 60 noches con 60 obligatorias. Sin ella (2,31% de las filas), β = 1. σ_n se
  calcula con el residual de cada noche usando la β de esa fecha, como en 019.
- **Décimo superior**: percentil > 0,90 de |salto/σ_n| entre las elegibles de cada sesión. Salen ~32
  apuestas por noche y no 40, porque el 20% de las 400 no es elegible.
- **Efecto fijo por sesión**: a cada apuesta le resto la media de P de **todas** las elegibles de esa
  sesión, cada una con el signo que le tocaría. Es mi lectura de §6.6. La alternativa del motor
  (`dentro_de_sesion`, décimo frente al resto) da +0,0405 con el mismo t.
- **Pendientes**: regresión sobre todas las elegibles, en logaritmos, con las tres variables centradas
  por sesión y sin recortar extremos. M1 se aplica literalmente: subasta ≥ 1,5 × placebo.
- **M2**: quintiles de |salto/σ_n| dentro de cada sesión, sobre todas las elegibles.
- **M3**: tercer viernes de marzo, junio, septiembre y diciembre; último viernes de junio; última sesión
  con datos de cada mes. Todo a partir del calendario, no de los datos. La regla se decide con el
  |salto| en bruto (la versión en σ_n da lo mismo: 1,44).
- **E**: residual de apertura a cierre de D+1 frente a β × SPY, con β de 60 sesiones de apertura a
  cierre. «σ diaria» es la desviación de 60 sesiones del residual de cierre a cierre hasta D−1.
- **Euros**: los 150.000 € se reparten a partes iguales entre las apuestas de cada noche. Dos órdenes por
  apuesta y 1 $ = 1 €, como hace la idea. El libro principal va sin cubrir, porque la idea dice que sale
  neutral «sin forzarlo». La versión cubierta es solo descriptiva.
- **Dos arreglos, escritos.**
  - La primera ejecución murió al arrancar los procesos, porque Python 3.14 usa *forkserver* y
    reejecuta el script. No llegó a calcular nada.
  - En la primera pasada completa, las filas en σ diarias salían `nan`, porque 340 filas no tienen σ
    diaria. Lo arreglé quitando esas filas solo de esas columnas. La medida principal no cambia ni en
    un decimal (`contrastes/021_primera_pasada_con_nan.salida.txt`).
  - En la segunda pasada añadí además el diagnóstico de k, que es solo descriptivo. No he cambiado
    ningún parámetro.
- **Comprobación de mirar al futuro**: la liquidez, β, σ_n, σ diaria y β de apertura a cierre van
  todas desplazadas un día y solo usan noches o sesiones que ya han terminado. El salto y el décimo
  usan el cierre oficial de D **a propósito**: es el techo que la idea declara. Lo único que mira la
  propia noche es la limpieza de las 16 noches rotas.
- **Examen**: los diarios se cortan en 2024-05-31 al leerlos. Solo se abren ficheros de minutos con
  fecha ≤ 2024-05-31, y se filtra por el nombre del fichero **antes** de abrirlo.
- **Registro**: no es repetición de ninguna fila. La más cercana es la 6 (SPY de 15:30 al cierre, otra
  hora y otra apuesta) y la 001 (empuje de la última hora, nunca medida, en V6). Va como prueba n.º 7.

**Lo que no se puede concluir de esto.**
- **Que el efecto desaparezca o siga vivo.** Por años: 2016-2021 entre +0,027 y +0,069; **2022
  +0,001, 2023 +0,006, 2024 (5 meses) −0,026.** Todo el resultado viene de antes de 2022. A mediados de
  2021 cambia la fuente de los minutos (Alpha Vantage → Polygon), y con ella dónde cae la subasta (vela
  de las 15:59 frente a la de las 16:00, idea §6.2). La ventana 15:54-15:58 debería estar limpia en las
  dos, pero **no puedo separar** «el mercado cambió en 2022» de «algo de los datos cambió con la
  fuente». No lo he investigado: sería otra pregunta.
- **Que la subasta sea la causa.** M1 pasa por poco en pendientes, y por pago el placebo continuo
  cobra casi lo mismo (+0,033 frente a +0,036). M3 se queda en 1,45×. Lo medido es compatible con
  «los últimos minutos del día, sean subasta o no, se devuelven algo por la noche», que está cerca
  de lo que cierra V6.
- **Que el universo sea las 400 más líquidas de verdad.** El 13,5% de las acciones-día se quitan porque
  el diario y los minutos no casan. Son **splits**: el diario está ajustado y los minutos no (k mediano
  0,5; AVGO, CMCSA, FAST, LRCX, ORLY, ILMN… pierden toda la serie anterior a su split). El universo
  pierde, sobre todo en 2016-2019 (15-18% quitado), las acciones caras que luego se partieron. En los
  días que se quedan, el diario y los minutos casan exactos (|k−1| mediano 0 pb). Los pocos eventos
  con |k−1| entre 0,1% y 2% (1.378) no cambian el resultado.
- **Que la versión ejecutable cobre +0,036.** Es un techo: decide con el cierre oficial, que no se
  conoce hasta después del cruce. La versión real cobrará menos, y E dice que con OHLCV solo no queda
  nada.
- **La precisión del euro.** 21 noches < −2.000 € es poco, y las cinco peores están en
  febrero-marzo y junio de 2020 y en diciembre de 2022. El año 2020 aporta +231 €/noche, más que la
  suma de 2016, 2017 y 2019.
- **Para el crítico.** La idea entró sin magnitud verificada en la fuente (lo dice ella misma, §5;
  condición de V10 sobre V9 a). Ahora ya hay número propio: +0,036σ_n, IC95% de +0,019 a +0,054.
  También queda pendiente de juzgar si la unidad σ_n es legítima (propuesta 014). En σ diarias son
  +0,014.

**Coste**: ~15 minutos de servidor (un arranque fallido de 25 s y dos pasadas completas de ~7,5
minutos con 7 procesos, la primera con las columnas en σ diaria en `nan`). No se ha usado `correr.py`.
