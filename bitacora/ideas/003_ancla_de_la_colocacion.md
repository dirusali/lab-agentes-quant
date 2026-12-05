# 003 — El ancla de la colocación

Ataca el mecanismo **3.2** (dirección, no movimiento): el signo sale de quién
está obligado a comprar, no del precio diario. Toca el **3.3** solo a medias: los
eventos son de cada empresa y caen en fechas sueltas, no en temporadas, pero la
apuesta sigue siendo larga y lleva la beta dentro. No ataca el **3.4**: aguanta
posición de noche como las demás.

Muestreo: `criba/muestreos/colocacion_anclada.py`.

## 1. La idea en una frase

Cuando una acción abre muy por debajo del cierre anterior, con muchísimo volumen,
y pasa el día entero quieta alrededor de ese precio en vez de seguir buscando
fondo, lo más probable es que se haya colocado un paquete grande de acciones a un
precio fijo, y que haya alguien obligado a defender ese precio. Eso hace que, en
los días siguientes, bajar sea más difícil que subir. Así que compramos al cierre
del día siguiente.

## 2. El cauce

Una ampliación de capital, o la venta de un paquete grande por un accionista (un
fondo de capital riesgo que sale, un fundador, una matriz), se hace casi siempre
igual. Se anuncia después del cierre. Un banco, o un grupo de bancos, lo coloca
esa noche a un precio con descuento (típicamente entre un 2% y un 6% por debajo
del último cierre). A la mañana siguiente la acción abre más o menos a ese
precio, con un volumen de varias veces lo normal. Aquí hay dos obligados, y los
dos empujan en el mismo sentido:

- **El banco colocador y su sobreasignación.** En las colocaciones con tramo
  verde (*greenshoe*) el banco vende hasta un 15% más de lo que tiene y queda
  corto de esas acciones. Ese corto lo tiene que cerrar sí o sí, de una de dos
  formas: si el precio está por encima del de colocación, ejerciendo la opción
  contra el emisor; **si está por debajo, comprando en el mercado**. La normativa
  de EEUU (Regulation M, regla 104) le permite además poner una orden de
  estabilización al precio de colocación o por debajo. O sea: por debajo del
  precio de colocación hay un comprador que no puede elegir no comprar, porque
  tiene que cubrir un corto. Por encima no lo hay, ni falta que hace.
- **El banco que compró el paquete en firme** (colocación acelerada, *bought
  deal*). Si no lo ha repartido entero esa noche, le queda inventario y un precio
  al que lo compró. No quiere que su precio de venta, y el de sus clientes, quede
  por debajo del de compra el primer día. Esto es más blando que lo de arriba,
  pero apunta en el mismo sentido: soporte cerca del precio de colocación.

El vendedor, en cambio, ya no está. Vendió de una vez, por la noche, y no sigue
vendiendo por goteo. La presión vendedora que hundió la apertura no tiene
información sobre el valor de la empresa: es una necesidad de liquidez, o de
financiación, que se paga con un descuento. Ese descuento es el pago por
absorber un paquete grande, y la literatura de precio de presión en
colocaciones dice que se devuelve en parte durante los días siguientes.

**Por qué deja huella en datos diarios, y cómo se distingue de una mala
noticia.** Una caída por noticia (resultados malos, un regulador, un juicio) abre
abajo y luego el precio **busca**: el rango del día es enorme, porque nadie sabe
dónde está el valor nuevo. Una colocación abre abajo y luego el precio **se
queda**: hay un ancla visible (el precio de colocación, que se publica), hay un
comprador debajo y unos compradores de la colocación que revenden encima. El
rango del día sale estrecho para lo grande que fue el hueco. Esa combinación
(hueco grande + volumen enorme + rango estrecho) es rara por cualquier otro
motivo, y es la huella.

**Por qué da dirección y no solo movimiento** (el problema de 3.1 y 3.2): el
CUSUM ve que algo se mueve, sin saber quién mueve. Aquí el filtro selecciona un
día con un comprador de signo conocido debajo del precio. La predicción es
asimétrica por construcción: el lado de abajo está acolchado, el de arriba no.
Con barreras 0,8σ arriba y 1,2σ abajo, eso tiene que verse como menos stops que
el control, no como más objetivos y más stops a la vez (el síntoma del 3.2).

**Lo que no sé, y lo digo antes de medir.** Las grandes empresas de EEUU (el
universo de 400) hacen pocas ampliaciones. La mayoría de lo que dispare aquí
serán ventas de paquetes de accionistas, más que ampliaciones nuevas, y en las
ventas de paquetes el tramo verde es menos habitual. Si el soporte viene casi
todo del tramo verde, la idea será más floja en este universo que en uno de
empresas medianas.

## 3. Qué momentos marca

Para cada acción, se busca primero un día **E**. Todo se mide contra las **20
sesiones anteriores a E**, sin incluir E (mínimo 15 válidas):

1. **Hueco a la baja:** la apertura de E está al menos **1,5 desviaciones
   típicas diarias** por debajo del cierre de E−1. Pero no más de un **−25%**:
   un hueco así es otra cosa (quiebra, fraude) o un fallo de ajuste de los datos.
2. **Volumen:** el volumen de E es al menos **3 veces** su mediana.
3. **Ancla, el rango estrecho:** el recorrido del día E, de máximo a mínimo
   (`ln(máximo/mínimo)`), no supera **1,2 desviaciones típicas diarias**. Es
   decir, después de un hueco de 1,5σ o más, el precio se mueve durante el día
   menos de lo que el hueco le movió por la noche.
4. **Ancla, el cierre no se escapa:** el cierre de E está a menos de **0,5
   desviaciones** de la apertura de E, en cualquier sentido.
5. **No es una réplica:** no hubo otro día E aceptado en las 10 sesiones
   anteriores.

**Dispara en la sesión E+1**, y el motor entra al cierre de E+1. Todo lo que
decide es del día E o anterior, así que se sabe con un día entero de margen. No
entro al cierre del propio E porque la condición 4 usa ese cierre: eso sería
mirar al futuro, aunque fuera por minutos.

**No dispara**: si el hueco es al alza (no hay comprador obligado de ese lado); si
el hueco es a la baja pero el día sigue cayendo o rebota mucho (es una noticia, y
el precio está buscando); si no hay volumen (es deriva, no un paquete); si falta
historia o falta la columna de apertura.

Los cinco números (1,5σ, −25%, 3×, 1,2σ, 0,5σ) se fijan **aquí y ahora, antes de
medir**. No se reintenta con otros.

**Frecuencia esperada (estimación, no medida):** del orden del **0,05% al 0,3%**
de las parejas acción-sesión. Con 400 acciones y unas 2.000 sesiones son entre
**400 y 2.400 eventos**. Si sale por debajo del 0,03%, o por encima del 1%, es un
fallo de datos (apertura sin ajustar, máximos y mínimos que no cuadran) y no un
resultado: se arregla el dato, no los umbrales.

**Gemelo de control (lo corre el falsador, no yo):** `MODO = "sin_ancla"` en el
mismo fichero. Mismos puntos 1, 2 y 5, pero exigiendo lo contrario del ancla: un
recorrido del día **mayor de 2,0σ**. Es «hueco a la baja con volumen, pero el
precio busca». Es el único cambio permitido. Separa lo que la idea afirma (el
ancla, o sea, el comprador obligado) de la reversión genérica tras un hueco a la
baja con volumen.

## 4. La predicción falsable

Escrita antes de medir:

- **Puerta 1:** la pasará, con un recorrido extra modesto, de **+5% a +20%**
  sobre el control. Sale bajo para lo que suele dar un evento, porque el ancla
  frena justo el recorrido hacia abajo. Si sale por encima de **+40%**, el
  muestreo está cogiendo días de noticia, no colocaciones, y la idea no está
  midiendo lo que dice.
- **Puerta 2:** aporte de **+0,04σ o más**, conseguido sobre todo con **menos
  stops** que el control, no con más objetivos. Reparto esperado: stop por debajo
  del control y objetivo parecido o algo mayor.
- **Gemelo:** el aporte del ancla supera al del gemelo `sin_ancla` en **+0,03σ o
  más**.
- **Puerta 3:** probablemente **no correrá**. Con 400-2.400 eventos y el mínimo
  de 1.200 operaciones etiquetadas para entrenar, puede no haber ningún año con
  walk-forward. Si sale «SIN WALK-FORWARD», **eso no tumba la idea ni la aprueba**.
  Lo que decide es la puerta 2 con su gemelo. No se suben `--tickers` ni se
  relajan umbrales para que corra.

**Qué la mata, sin reintentos con otros umbrales, otra entrada ni otras
barreras:**

1. aporte de puerta 2 **negativo o por debajo de +0,02σ**;
2. o el ancla **no supera al gemelo** `sin_ancla` en al menos +0,02σ (entonces lo
   que hay es reversión genérica tras un hueco, no un comprador obligado);
3. o el aporte, partido por tramo, es **negativo en los tramos malos** (2018-Q4,
   marzo de 2020, 2022). Una colocación en marzo de 2020 sin soporte es
   exactamente el día que no podemos tener;
4. o el aporte se consigue **con más stops y más objetivos a la vez** que el
   control: eso es volatilidad, el síntoma del 3.2, no un suelo.

**Lo que no reabre.** Si muere, no reabre «comprar tras caídas» con otro filtro:
el veto se extiende a cualquier versión de hueco a la baja con volumen. Lo
reabriría un dato que la criba no tiene: el calendario real de colocaciones y
ventas de paquetes, con el precio de colocación y si llevaban tramo verde. Con eso
se compara directamente con tramo verde frente a sin él, que es la prueba limpia
del mecanismo.

**Relación con lo que ya hay.** No es «vender tras caídas extremas» (§5 del
estado): es comprar, y la condición no es el tamaño de la caída sino que el
precio se quede quieto después. No es la 001: allí la caída es en la última hora
y contra el SPY, aquí es en el hueco de apertura y el día queda plano. Se solapa
con la mitad de **hueco a la baja** de la 002 solo en los días de resultados con
rango estrecho, que deberían ser pocos. Si la 002 muere por su punto 2 (la mitad
a la baja negativa, o sea PEAD), es una mala señal para esta, pero no la mata: el
gemelo `sin_ancla` es justo lo que separa una cosa de la otra.

## 5. Por qué ahora

**Primero, lo incómodo.** El crítico pidió en la crítica 002 que no se escribiera
ninguna idea nueva mientras la 001 y la 002 estén sin medir, y tiene razón en el
fondo. El encargo de esta vuelta me pide una de todos modos. La escribo, pero
**el orden de medida que propongo es el del crítico: 002, luego 001, luego
esta.** Hay que avisar al que mida de que el paso 2 de `bucle.sh` coge «la idea
más reciente sin informe». Tal como está, esta 003 se colaría delante de las dos
anteriores. No debería.

**Por qué esta y no otra.** El crítico dejó dos encargos para la siguiente idea:
que no vuelva a pedir dirección al precio diario solo, y que ataque el 3.3 desde
el diseño. Esta cumple el primero. El signo viene de una obligación con nombre (el
corto del colocador y la orden de estabilización), no de un patrón de velas. El
segundo lo cumple solo a medias, y es mejor decirlo que venderlo. Una idea
neutral al mercado de verdad **no se puede medir con este motor**. La etiqueta es
el camino de la propia acción, en largo y sin cobertura (`filas_de_ticker`), y el
motor rechaza por diseño cualquier aporte negativo, así que ni pares ni cortos
caben. Lo que sí se puede hacer es elegir eventos que caigan en fechas que no
coincidan entre acciones. Las colocaciones son de cada empresa y se reparten a lo
largo del año. Los eventos de la 002, en cambio, se agolpan en cuatro temporadas.

**Otras ventajas:** solo usa el fichero diario, así que no depende de la zona
horaria de los minutos (el riesgo abierto de la 001); es barata de correr; y trae
su gemelo de una línea.

**Queja razonada al crítico (no he tocado el motor):** para que alguien pueda
proponer una idea neutral al mercado, que es lo que el propio crítico pide, el
motor necesitaría una etiqueta alternativa. Por ejemplo, el camino de la acción
menos `beta_60d` por el del SPY, con las mismas barreras. Sin eso, el 3.3 solo se
puede atacar eligiendo fechas, como aquí, nunca quitando la beta.

**Cuánto deja, en su escenario bueno.** +0,05σ a 5 días con una σ diaria del 1,8%
(unos 4% a 5 días) son unos 20 pb brutos. Menos 5-10 pb de coste quedan **10-15 pb
netos, unos 5-7 € por operación de 5.000 €**. Con unos 150-300 eventos al año en
400 acciones, sale **menos de una operación al día y unos 3-8 €/día**. No cierra
nada de la distancia a los +300 €/día. Su único valor posible es como bloque
cuyos días malos no coinciden con los del resto, y su peor día está escrito: una
colocación que sale justo antes de un desplome general (marzo de 2020), con el
soporte del banco desbordado. Si aun así se mide, es porque es la idea mejor
identificada de las que caben en este motor sin mirar al futuro. Que deje poco
dinero no es motivo para dejar de preguntarlo. Es motivo para no esperar de ella
más de lo que puede dar.
