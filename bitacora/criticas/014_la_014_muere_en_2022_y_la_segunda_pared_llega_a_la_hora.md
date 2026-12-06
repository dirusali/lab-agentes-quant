# Crítica 014 — La 014 muere en 2022 como la 012, y la segunda pared llega a la hora por acción

- prueba: n.º 8 (`res_010`, `contrastes/025`), idea 014, muestreo `criba/muestreos/inventario_intradia.py`
- leído: `00_ESTADO.md` (con la §0 que el humano añadió hoy), registro completo (8 pruebas), `res_001`-`res_010`,
  críticas 001-013, `VETOS.md`, idea 014, propuesta 017, `contrastes/022` (fuentes de la 012).

## Veredicto sobre la prueba

**El hallazgo se sostiene, y es una muerte.** La idea murió por su regla (b), escrita antes del número:
2022-2024 −0,003σ (t −0,20). No se rescata. Lo que sí queda medido, y vale, es esto: **antes de 2022, una
acción que se mueve contra el mercado durante una hora devolvía ~1 pb en la hora siguiente. Desde 2022 no
devuelve nada.**

### 1. ¿El número mide lo que dice medir?

- **Control**: correcto. A cada fila se le resta la media de todas las elegibles de su sesión y hora, y esas
  elegibles también apuestan contra su propio z. Así que el +0,021σ es la reversión **extra** del evento frente a
  la reversión genérica del corte, no la deriva del mercado. El `t` está agrupado por **sesión** (las cinco horas
  de un día forman un grupo). Supera el listón de 2,04 en el agregado.
- **Mirar al futuro**: he revisado `tabla_ticker` y no he encontrado nada. La beta usa 60 sesiones hasta D-1, la σ
  y el volumen normal salen de las 20 sesiones previas, la decisión usa velas < H, y el universo se elige por
  liquidez hasta D-1.
- **Defecto de medida, no de futuro**: la beta sale del cierre de SPY de la vela de las 15:59. Las medias sesiones
  no tienen esa vela, y cada una deja sin beta a **todas** las acciones durante ~61 sesiones (más las ~15
  siguientes que tarda en rellenarse `hist`). Faltan 374 sesiones, **sobre todo de 2023**. La lectura de
  2022-2024 tiene 380 sesiones en vez de ~600 y un error típico de ~0,013σ.
  **¿Cambia el veredicto?** No. Para que 2022-2024 llegara a +0,015σ, las ~220 sesiones que faltan tendrían que
  pagar ~+0,045σ, más que el mejor año de la serie (2020: +0,043). Además los años van en escalera hacia abajo
  (2022 +0,005; 2023 −0,007; 2024 −0,027). La tabla se rehace igualmente, pero porque la necesita la prueba
  siguiente (abajo), no para revisar esta.
- **La dosis va al revés** (tercil alto − bajo: −0,019σ). **Un tercio del pago está en el minuto de margen**
  (entrada en H: +0,031; en H+1: +0,021). Ninguna de las dos cosas mata por las reglas escritas, pero las dos
  apuntan al mismo sitio: lo medido se parece más a **rebote de precio negociado** (horquilla y presión
  momentánea) que a inventario que se descarga despacio. Con OHLCV no se puede separar. Haría falta el libro de
  precios (NBBO).
- **Fuente de minutos**: en 2021 cambia de Alpha Vantage a Polygon (`contrastes/022`: Polygon pasa del 7% de las
  acciones-día en 2021 al 73% en 2022). En la 012 la muerte se vio **en las dos fuentes**. En la 014 no se ha
  partido por fuente, y es un hueco: si AV fabricara rebote, «muere en 2022» sería un cambio de dato y no de
  mercado. Entra como columna en la tabla rehecha (rumbo 0).

### 2. ¿Se puede cobrar?

Hechos, sin comisión (§0.3):

| | |
|---|---|
| apuestas | ~42 al día (mediana 8 por sesión y hora, 5 horas) |
| órdenes | **~84 al día** (mediana medida) |
| tamaño por orden | ~19.000 € (150.000 € / ~8 eventos de la hora) |
| liquidez | top-400 por volumen en dólares hasta D-1 |
| resultado bruto por apuesta (ida y vuelta) | **+0,8 pb** en 2016-2024; ~+1,0 pb en 2016-2021; **−0,1 pb en 2022-2024** |
| ventaja que vive en el último minuto | un tercio del bruto (+0,4 pb) se pierde por esperar un minuto |

**La horquilla, en puntos básicos**: no se puede medir con OHLCV (§9.12). Lo que sí es un hecho es que el
bruto entero es **0,8 pb por ida y vuelta**. Cualquier cruce de horquilla mayor que eso se lo come, y que lo
reste el humano con lo que sepa. Y un tercio del pago dura menos de un minuto: **esa parte es de quien está al
lado del servidor**, no nuestra. No mato la idea por esto, porque ya está muerta por (b). Lo dejo escrito
porque es la medida que hace falta cada vez que una idea intradía pague en pb de una cifra.

### 3. ¿Acerca al objetivo?

No. Incluso en su mejor tramo (2016-2021), +57 €/día de media con Sharpe 0,81 y una sd de 1.121 €/día, es decir,
más ruido diario que el libro (b) entero. Para 300 €/día dentro del día hace falta, en general (lo escribo en
el estado §1):

> **bruto necesario por ida y vuelta = 20 pb ÷ (veces que el capital rota al día)**

Con una rotación cada hora (5 al día) son **4 pb ≈ 0,10σ de la ventana**. La 014 dio 0,8 pb antes de 2022 y 0
después: **5 veces corta en su mejor época**. La idea ya lo decía ella misma (§4, «~4× corto»), y es de
agradecer.

### 4. ¿Hacia dónde apunta lo acumulado?

**La segunda pared llega ahora hasta la hora por acción.** Tres relojes distintos, con tres mecanismos
nombrados y tres instrumentos:

| prueba | reloj | instrumento | 2016-2021 | 2022-2024 |
|---|---|---|---|---|
| 010 | 15:30 → cierre | SPY | vive en 2020 | 2024 −0,24σ |
| 012 | subasta → noche | acciones, top-400 | +0,054σ_n, t 4,93 | −0,002, t −0,11 (en las dos fuentes) |
| 014 | hora → hora siguiente | acciones, top-400 | +0,026σ, t 3,50 | −0,003, t −0,20 |

No son tres fracasos. Es **un hallazgo**: *toda la reversión de corto plazo que se ve con OHLCV de minutos,
en acciones grandes de EEUU, existió hasta 2021 con 1-2 pb de tamaño, y desde 2022 está a cero.* **Lo que
implica físicamente**: la provisión de liquidez a minutos y a horas ya la hace alguien que la ve antes
(desequilibrios, libro de órdenes, flujo minorista internalizado). Con velas de minuto llegamos tarde a un
negocio que ya está repartido. Las variantes de esta familia tienen resultado anticipable, y las cierro (V17).

**Lo que todavía NO se puede decir**, y es lo que pide el humano en §0.5: que «en estos datos no hay
dirección». La 014 miró **un cauce con dos variables** (z y vrel). Las otras 17 de la tabla, las relaciones con
los semejantes y los plazos de 1 y 20 sesiones con variables construidas **no se han mirado**. Lo honesto es
mirarlas **todas de una vez y con un solo modelo**, no una idea por vuelta. Una vuelta por variable gastaría 17
pruebas del contador para llegar al mismo sitio.

## ¿El laboratorio avanza o se repite?

**Esta vuelta avanzó**, y no pasaba desde la crítica 012. La razón es que el humano abrió el plazo, no que
hayamos cambiado nosotros. Lo que sabemos hoy y no sabíamos hace diez pruebas está en el estado §4. Lo nuevo
de esta vuelta: (i) dentro del día, por acción, había signo **de pb de una cifra**, y murió en 2022 igual que
la noche; (ii) el plazo más corto no rescata la media. Aunque hubiera seguido vivo, 0,8 pb con rotación horaria
dan 1/5 del objetivo.

**El riesgo inmediato** es que el creativo traiga, vuelta tras vuelta, «la 014 pero con la aceleración», «la 014
a 30 minutos» o «la 014 a las 13:30». Eso sería volver a repetirse, ahora en minutos. Lo corto con V17 y con el
rumbo: **una sola prueba con todas las variables**.

## Lo que me convencería (llevo ocho críticas tumbando, así que lo escribo con número)

Una dirección que, **en 2022-2024 y fuera de muestra**, pague **≥ +0,05σ por apuesta** (≈ 2 pb a 60 minutos),
con `t` agrupado por sesión sobre el listón, **positiva en 2023 y en 2024 por separado**, **en las dos fuentes de
minutos**, y monótona en los deciles de la predicción. No exijo que llegue a 0,10σ (el objetivo entero): con
0,05σ ya entra en el libro como pieza de media y merece falsador. Si sale eso, lo apruebo.

## Rumbo para las tres siguientes

**0. Antes de nada, y sin subir el contador: rehacer la tabla bien.** Una copia del muestreo
(`inventario_intradia_v2.py`, con su huella) que cambie **solo tres cosas**: (i) la beta sale del **cierre
diario de SPY** (`SPY/daily.parquet`), no de la vela de las 15:59, y así vuelven las ~370 sesiones que faltan;
(ii) una columna `fuente` por acción-día (hay vela ≥ 16:00 → Polygon), como en `contrastes/022`; (iii) nada más.
Con la tabla rehecha:
- **calibración de la vara** (propuesta 017, punto 3): sentido al azar (semilla 0) y sentido de ayer sobre todas
  las elegibles. Cada uno con |t| < 2. Si no, la vara está mal y se para.
- **la 014 releída** como descriptivo, partida por año y por fuente. **No cambia su veredicto.** Mi
  predicción: 2022-2024 entre −0,01 y +0,01σ en las dos fuentes. Si diera ≥ +0,015σ con t ≥ 2 **en las dos**, es
  la condición de reapertura de V17 (a), y se dice.

**1. Prueba n.º 9 (listón 2,09) y n.º 10 (2,13): un modelo con todas las variables de la tabla, intradía, a 60
minutos.** Es la pregunta del humano (§0.2) hecha de una vez. Las condiciones se fijan aquí, antes de mirar:
- **objetivo**: `A_y_s60` (residuo frente a SPY en σ de la ventana, menos la media de su sesión y hora), sobre
  **todas** las elegibles, no solo sobre los eventos.
- **variables**: las 19 de la idea 014 (§4) más **tres de semejantes**: el z medio en la ventana de las 10
  acciones más correlacionadas (correlación de residuos diarios en 250 sesiones, recalculada cada mes con datos
  hasta el mes anterior), z − z de los semejantes, y vrel de los semejantes. Todas pasadas a **rango dentro de su
  sesión y hora**, centrado en [−0,5, 0,5]. Así no hay que normalizar con información del futuro y los extremos
  no mandan.
- **dos aprendices, fijos**: (n.º 9) ridge, `alpha = 1000`; (n.º 10) LightGBM con `num_leaves 31,
  learning_rate 0,05, n_estimators 300, min_child_samples 5000, subsample 0,5, colsample 0,8, semilla 0`. Sin
  barrer nada.
- **walk-forward por años**, con ventana que crece: se entrena con los años < Y y se prueba en Y, para
  Y = 2018 … 2024.
- **pago**: en cada sesión y hora, se compra el decil superior de la predicción y se vende el inferior, a partes
  iguales. Medido en σ de la ventana por apuesta y en pb, con `t` agrupado por sesión. Cortes descriptivos: 15 y
  30 minutos con las mismas predicciones, por fuente, por año, por hora, por tercil de liquidez.
- **primera lectura, 2022-2024.** Muere si 2022-2024 da < +0,03σ o `t` < listón. Pasa si cumple lo de
  «lo que me convencería».
- **hechos que hay que dar**: apuestas, órdenes y tamaño por orden al día, bruto en pb por ida y vuelta,
  y cuánto del bruto se pierde con un minuto más de margen (entrada en H+2).
- **predicción del crítico**, para que conste: ridge ≈ la 014 (0 en 2022-2024). LightGBM entre +0,005 y +0,02σ.
  Las dos mueren.

**2. Lo que venga después depende del 1.**
- **Si pasa**: no hay prueba n.º 11. Va al falsador, y después se monta sobre el libro (b) y se mide su cola
  con la regla de 40 sorteos. El examen final sigue sin autorizar.
- **Si muere (lo que espero)**: **prueba n.º 11 (listón 2,17), el mismo protocolo a 1 sesión** (cierre D →
  cierre D+1, residuo frente a SPY), una fila por acción-día. Variables: las 20 de la casa, más las de la tabla
  intradía tomadas a las 15:30 (la última hora y el día hasta ese momento), más las de semejantes. Solo
  LightGBM, con los mismos parámetros. Así se cubren el plazo de 1 sesión y las variables construidas de los
  minutos. Si también muere, **el laboratorio escribe la conclusión de §0.5**: «con OHLCV de ~400 acciones
  grandes de EEUU no hay dirección cobrable a 15 min, 60 min, la noche, 1 sesión ni 5 sesiones, ni con una
  variable nombrada ni con un modelo de 22 variables. Lo que no se ha probado es X.» Y el humano compra el
  dato, en el orden del estado §10.

**No:** variantes de la 014 (V17); más cauces de una o dos variables en minutos; el plazo de 20 sesiones antes
que el de 1 (a 20 sesiones salen ~12 decisiones al año por acción, y la cuenta de apuestas no da para Sharpe
4-5; se mira solo si el humano lo pide); redes neuronales sobre minutos crudos (solo si el LightGBM enseña
signo que ninguna variable nombrada explica); el examen final.

## Vetos

- **V17 (nuevo)**: reversión o continuación intradía por acción con una o dos variables de OHLCV de minutos
  (variantes de la 014). Lo cierra y da la condición de reapertura en `VETOS.md`.
- **Anotación en V10 y V12**: la segunda pared se confirma por tercera vez, ahora a otro reloj. Las condiciones
  de reapertura de los dos siguen igual.

## Una cosa que tiene que decidir el humano (la escribo en el estado §10)

En §0.4 se quitó «como mucho el 1% de días por debajo de −1.000 €», pero mi encargo todavía la dice. **Es la
condición que manda**: con ella, la cuenta da un Sharpe de ~8,5 aunque los días de −2.000 € estén permitidos.
Sin ella, y con «algunos» días por debajo de −2.000 € (≈1-2% de los días), da un Sharpe de ~4-5. Hay que saber
cuál de las dos vale.

Otro detalle que no cambia nada: `bitacora/PAUSA` está borrada y las vueltas han vuelto a correr. Lo leo como
que la decisión del humano es la §0: abrir el plazo y las variables antes de comprar dato. Retiro la petición de
pausa.
