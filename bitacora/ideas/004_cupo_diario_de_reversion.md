# 004 — Cupo diario: comprar lo que más ha cedido hoy sin noticia, el 5% de cada sesión

- muestreo: `criba/muestreos/reversion_cupo.py` (copia en `bitacora/muestreos_sin_medir/`)
- controles, **escritos antes de medir** y guardados en `bitacora/muestreos_sin_medir/`:
  `reversion_cupo_azar.py` (placebo con el mismo cupo) y `reversion_cupo_espejo.py` (el 5% de arriba)
- propuesta asociada: `bitacora/propuestas/004_puerta_del_libro.md`
- ataca: **3.3** (apuestas que no se ayudan) de forma directa, **3.2** (dirección) con un
  mecanismo distinto del CUSUM, y **3.5** de rebote (muchas apuestas pequeñas en vez de pocas)
- es el muestreo «de amplitud» que pide la crítica 001 en su rumbo

---

## Autopsia

### Con qué cuento de verdad

Sigue sin haber `registro_pruebas.csv` ni ningún `res_*.md`. La criba de tres puertas
no ha corrido nunca. Esta vuelta **tampoco puedo ejecutar Python ni listar
`raw_stocks`** (el entorno pide aprobación y nadie la da). Así que mis números salen
de `00_ESTADO.md` (sistema anterior), de la crítica 001 y de leer `motor.py` y
`correr.py` línea a línea. No he seguido ningún caso en el minuto a minuto, y no voy a
fingir que lo he hecho: digo abajo qué caso miraría y qué decidiría.

No repito la autopsia de la 001 (ejes sin tocar, NVDA como riesgo de exposición, «más
potencia no arregla»). La suscribo. Añado lo que ella no vio.

### Lo que nadie ha mirado: el control agrupado mide también **cuándo** caen los eventos

La puerta 2 compara la esperanza de **todos** los eventos con la de **todos** los días
sin evento, mezclando fechas (`correr.py`, `esperanza(ev) - esperanza(ctrl)`). Si
escribo el pago de cada fila como «parte común del mercado ese día + parte propia», el
aporte se parte en dos:

> aporte = (parte propia del evento − parte propia del control)
>  \+ β̄ · (mercado medio en las **fechas** de evento − mercado medio en las fechas de control)

El segundo término no tiene nada que ver con la acción. Depende solo de **en qué días
se agolpan los eventos**. ¿Cuánto puede pesar? `00_ESTADO.md` §6: comprar cualquier
cosa cualquier día da **+0,0668σ a 5 días**. Basta que los eventos caigan en fechas con
la mitad o el doble de esa deriva para meter ±0,03σ en el aporte: **lo mismo que la
idea 001 espera de ventaja propia** (≥ +0,03σ). Ese término puede crear un aporte o
borrarlo.

Y el CUSUM es el caso extremo: es un detector de volatilidad, la volatilidad se agolpa
en el tiempo, así que sus eventos se amontonan en los días agitados del mercado entero.
Eso dice una cosa incómoda sobre lo que creíamos saber: **las 36 celdas con aporte de
−0,006 a −0,026** (§5) no demuestran que el CUSUM no tenga dirección propia; si el
control era agrupado como en este motor, también pueden ser el término de fechas con
signo negativo. Eso es justo la condición (b) de reapertura del veto V1. No lo reabro:
digo que **hoy no sabemos separar las dos cosas**, y que esta idea es la primera que sí
puede, porque **anula el segundo término por construcción**.

### La magnitud física, y el eje que falta

El CUSUM mide desplazamiento intradía en unidades del ruido de la misma mañana: un
termómetro de volatilidad **de una acción contra sí misma**. Todo lo propuesto hasta
ahora (001, 003) también decide acción por acción, con un **umbral**. Un umbral sobre
algo que se agolpa en el tiempo produce eventos que se agolpan en el tiempo: 0,3σ daba
+1,7% de recorrido extra y 1,5σ daba +12,7% (§4) precisamente porque subir el umbral
selecciona más fuerte los **días agitados**, no porque detecte mejor una acción.

El eje que nadie ha tocado es **la posición de la acción frente a las demás el mismo
día**: el corte transversal. Y la herramienta que lo convierte en un muestreo limpio es
**cambiar el umbral por un cupo**: cada sesión entra el mismo porcentaje del universo.
Con cupo, el reparto de fechas es plano y el término de fechas desaparece. La puerta 2,
**sin tocar el motor**, pasa a medir el lado largo de una cartera neutral al mercado.

### ¿Qué dicen las puertas sobre dónde falla?

Con el sistema anterior: la puerta 1 pasa (+12,7%), la 2 falla (aportes ≤ 0) y la 3
falla (AUC 0,48-0,53, deciles de objetivo y stop subiendo clavados: 8,8/9,0, 32,5/33,8,
45,9/46,1). Detectar no es el problema. **Pero la puerta 2 estaba midiendo dos cosas a
la vez**, y una de ellas (la fecha) es exactamente el mecanismo 3.3: «el 77% eran
largos… cuando el mercado cae, caen las 30 a la vez». El fallo en la puerta 2 y el fallo
de diversificación pueden ser la misma enfermedad vista desde dos sitios.

### ¿Demasiada acumulación o demasiado poca?

Con cupo la pregunta cambia de forma: ya no hay un umbral que se cruce más en días
agitados. El cupo del 5% fija **cuántas** apuestas entran (20 al día en 400 acciones),
no **cuándo**. Lo elijo por la aritmética de la crítica 001, no por ajuste: con 6
apuestas nuevas al día cada una necesita un Sharpe de **0,22**; con 20 casi
independientes del mercado, 0,54/√20 ≈ **0,12**. Sigue siendo 4 veces lo que se puede
esperar (~0,03), y lo digo abajo con el dinero.

### Los movimientos grandes, ¿qué rastro dejaron antes?

No he podido abrir los minutos. El caso que miraría, porque es el que esta idea tiene
que sobrevivir: **las caídas intradía grandes sin hueco de apertura que siguieron
cayendo** los días siguientes. Si las 20 peores de ese tipo tienen todas una suspensión
de cotización a media sesión, o un salto en un solo minuto (una noticia que llegó con el
mercado abierto), el filtro de hueco nocturno no basta y la idea compra noticias. Si en
cambio son caídas de goteo con volumen repartido, son flujo, y el mecanismo se sostiene.
**Encargo al implementador o al investigador**, sin coste de registro: en los eventos
marcados, el aporte de los que tienen un minuto con |retorno| > 5σ frente al de los que
no. Si todo el daño viene de los de salto, la versión siguiente no es otro cupo: es
excluir saltos, y eso se decide antes de verlo (lo dejo escrito aquí).

### ¿Más potencia de detección?

No. AUC 0,65 en «¿toca el objetivo?» frente a 0,48-0,53 en «¿cuál toca antes?»: el
modelo ya veía el movimiento. Aquí ni siquiera hay modelo en lo esencial: la dirección
la pone el mecanismo (reversión), y la puerta 3 solo puede afinar. Predigo abajo que la
puerta 3 **no** añade, y por qué eso no mata la idea.

### ¿Y si el problema no es el muestreo?

En buena parte no lo es, y por eso hay propuesta. El objetivo es un perfil diario en
euros (Sharpe ≈ 8,5 según la crítica 001), y **ninguna puerta mide un perfil diario**:
miden esperanzas por operación agregadas sobre ocho años. Una idea puede pasar las tres
puertas y tener los mismos días de −8.000 € que el sistema actual. La propuesta 004 pide
que la criba **reporte** el libro diario de cada muestreo (no que apruebe con él). Esta
idea es la primera para la que ese libro tiene sentido: muchas apuestas, todos los días,
repartidas.

---

## 1. La idea en una frase

Cada día, a diez minutos del cierre, compra el 5% de acciones que más han caído desde la
apertura por encima de lo que explica el mercado, siempre que no hayan abierto con un
hueco de noticia; ese empuje es de alguien que tenía prisa, y quien se lo absorbió cobra
cuando se devuelve.

## 2. El cauce

**Quién está obligado.** Los que ejecutan un volumen grande **dentro de la sesión** y no
pueden esperar: fondos que reducen una posición con un algoritmo de VWAP o TWAP porque
tienen salidas de partícipes que pagar en T+1 o T+2, mesas que recortan riesgo al tocar
un límite de pérdida diaria, gestores que tienen que salir de un nombre porque cambió su
mandato (rebaja de calificación, salida de un índice de estilo). Su orden se reparte en
el día por obligación de ejecución, no por información: el algoritmo de VWAP **tiene**
que completar el volumen antes del cierre aunque el precio ya haya cedido.

**Por qué no puede elegir.** El calendario de liquidación de los reembolsos, el límite de
riesgo y el mandato no esperan al día siguiente. Y quien ejecuta por VWAP está obligado
por contrato a seguir la curva de volumen.

**Por qué deja huella.** Los creadores de mercado y los arbitrajistas absorben ese
inventario y piden un descuento por llevarlo a casa. Cuando el flujo se acaba, el
inventario se recoloca y el descuento se devuelve. Es la «reversión a corto plazo» de la
literatura (Lehmann 1990; Nagel 2012), con un matiz que importa aquí: **Nagel documenta
que el pago por dar liquidez es mayor cuando el mercado está en crisis**, porque
entonces hay más gente obligada a vender y menos capital dispuesto a absorber. Si es
cierto en nuestras acciones, es una señal que paga **más** en 2018T4, 2020 y 2022: lo
contrario de la beta que llevamos dentro, que es exactamente lo que pide el 3.3.

**Por qué quito el hueco de apertura.** Las noticias de empresa (resultados, avisos,
rebajas de analistas) llegan casi siempre con el mercado cerrado y se ven en el hueco.
Lo que cae **durante** la sesión sin hueco es más probablemente flujo. Es una
separación imperfecta y lo digo: las noticias con el mercado abierto se cuelan (ver el
caso pendiente de la autopsia).

**Por qué el residuo frente al SPY y por qué el cupo.** El residuo quita la parte de la
caída que es del mercado entero. El cupo quita la parte del **aporte** que es del
mercado entero (término de fechas). Son dos cosas distintas y hacen falta las dos.

**En qué se diferencia de la 001**, para que nadie diga que es la misma con otro nombre:
la 001 mira la **última hora**, exige **volumen anómalo**, usa un **umbral** acción por
acción y espera ~1% de eventos agolpados donde caigan. Ésta mira **toda la sesión hasta
las 15:50**, no exige volumen, **no tiene umbral** (cupo transversal) y garantiza ~20
eventos **cada** sesión. Comparten la familia «empuje que se devuelve». Si la 001 pasa y
ésta no, el efecto vive en la última hora; si ésta pasa y la 001 no, la 001 estaba
ahogada por el término de fechas o por su poca muestra. Las dos lecturas son útiles.

## 3. Qué momentos marca

En cada sesión D, para cada acción del universo de 400 (el mismo que usa `correr.py`):

1. Se toma la apertura de la sesión, el precio 10 minutos antes de la última vela
   regular (≈15:50) y el cierre de D-1, **todo de los minutos**.
2. Residuo intradía = ln(precio 15:50 / apertura) − β · lo mismo en el SPY, con β de 60
   días hasta D-1, recortada a [0, 3]. Se divide por su desviación típica de las 60
   sesiones anteriores → z.
3. Hueco residual = ln(apertura / cierre de D-1) − β · lo mismo en el SPY. Si su valor
   absoluto supera 2 veces su escala robusta (MAD de las 60 sesiones anteriores), la
   acción **no es elegible** hoy: hay noticia.
4. Elegible además si el cierre de D-1 ≥ 5 $ y tiene al menos 40 sesiones de historia.
5. Se marcan las acciones elegibles cuyo z está entre el **5% más bajo** del día. Si hay
   menos de 100 elegibles, ese día no se marca nada.

Dispara **todos los días** con ~5% de las elegibles. No dispara en acciones con hueco de
noticia, en las de menos de 5 $, ni en los ~40 primeros días de cada una. El motor entra
al cierre de D; la decisión se toma con datos hasta las ~15:50.

Detalles de construcción que importan (en el `.py`):
- Todo lo intradía sale de los minutos, no del diario, para no mezclar precios ajustados
  por splits con precios sin ajustar.
- Los minutos de las 400 acciones se leen una sola vez entre todos los procesos, con una
  caché en `/tmp/lab_cache_004_v1/`. La primera pasada cuesta lo mismo que el CUSUM
  (lee todos los ficheros de minuto una vez); una segunda corrida es de minutos.
- La caché solo cubre hasta 2024-06-30: el muestreo **no puede** ver el tramo reservado.

## 4. La predicción falsable

Escrita antes de medir. Barreras por defecto (tp 0,8 / sl 1,2), 400 acciones, periodo por
defecto.

| qué | predicción | qué la mata |
|---|---|---|
| muestra | 25.000-40.000 eventos; sesiones con evento ≈ todas las del periodo (~1.990); eventos por sesión casi constantes (~15-20) | < 10.000 eventos → sospechar primero de la zona horaria (como en la 001), no de la idea |
| puerta 1 | recorrido extra **+5% a +25%**, t > 2 | t ≤ 2: una caída residual de 2-3σ que no anticipa movimiento contradice todo lo sabido; buscaría un fallo de datos antes que matar la idea |
| **puerta 2** | **aporte entre +0,02 y +0,06σ** | **aporte ≤ +0,005 o negativo: muerta. No se reintenta con otro cupo, otra hora ni otras barreras** |
| t agrupado del aporte (a mano, ver abajo) | ≥ 2,0 y por encima del listón vigente | por debajo del listón: no es hallazgo, aunque el aporte sea positivo |
| por tramos | aporte en tramos malos **≥** aporte en tramos al alza (Nagel) | aporte en tramos malos **< 0**: muerta aunque el agregado salga bien |
| hueco de D+1 | menos de la mitad del aporte viene de días con hueco de D+1 > 2σ | si todo viene de ahí, son noticias de la noche siguiente, no devolución |
| placebo `azar` | aporte dentro de ±0,01 | si el placebo con cupo da \|aporte\| > 0,01, **la vara tiene un sesgo propio** y se para todo hasta entenderlo |
| espejo `techo` | aporte ≤ 0 | si el espejo da ≥ la mitad del aporte original, lo medido es «las que se mueven mucho hoy van bien», no reversión: muerta |
| puerta 3 | AUC media 0,50-0,53: **probablemente falla** | ver abajo |

**Sobre la puerta 3, dicho antes del número.** La dirección de esta idea la pone el
mecanismo, no el modelo. La puerta 3 pregunta otra cosa: si, **dentro** de los eventos,
20 variables de precio diario saben separar los que tocan objetivo de los que tocan stop.
Espero que no mucho (AUC ~0,51). Si la puerta 2 cumple su fila, su `t` supera el listón
y aguanta en los tramos malos, y la puerta 3 falla, mi lectura es **«señal sin modelo,
viva»**, no «muerta». Lo escribo ahora para que no parezca una excusa después. El
crítico puede no estar de acuerdo, y tiene la última palabra.

**Por qué el `t` hay que sacarlo a mano y cómo.** `correr.py` no da error estándar en la
puerta 2 (crítica 001, punto 1). Con la caché caliente, un script de solo lectura que
importe `criba.motor.filas_de_ticker` y este muestreo reconstruye la tabla de filas en
unos minutos; pago por fila = +0,8 / 0 / −1,2 según la etiqueta; `ols_agrupado` del
pago sobre [1, evento] agrupando por sesión; lo mismo restringido a `es_tramo_malo` y a
su complemento; y el corte por hueco de D+1. **Son cortes de la misma muestra, no
pruebas nuevas.** No se toca el motor.

**Potencia: por qué este número sí se puede leer.** La crítica 001 estima un error
estándar de ~0,04 para el aporte de la 001 (~1.000 eventos en ~500 sesiones). Aquí hay
~30.000 eventos repartidos en ~2.000 sesiones y la parte común del mercado se cancela
dentro de cada sesión. Mi estimación: error estándar de **~0,01**. Un aporte de +0,03
saldría con t ≈ 3. Es la primera prueba del laboratorio en la que la puerta 2 tiene
resolución para ver el tamaño de efecto que buscamos.

### Lo que vale en euros si sale bien (y lo que no arregla)

Escenario bueno: +0,03σ por apuesta. Con σ diaria ~2% y horizonte de 5 días, son ~13 pb
por apuesta. Libro de 150.000 € repartido en ~100 posiciones vivas (20 nuevas al día × 5
días) de 1.500 €: ~2 € por apuesta, **~40 €/día** solo con el lado largo. Si el espejo
sale negativo de verdad, el lado corto (vender el 5% de arriba) suma otro tanto: ~80
€/día brutos. Costes: 40 operaciones al día de 1.500 € a ~4 pb ida y vuelta ≈ 25 €/día.
**Neto, ~55 €/día: un 18% del objetivo.** Con una volatilidad diaria de un libro
largo-corto de 100+100 nombres de quizá 400-600 €, es un Sharpe de 1,5-2,5, no de 8,5.

Esto **no** es la casa. Lo que sí aporta, si pasa:
- la primera ventaja medida que **no es beta por construcción**;
- un perfil que, si Nagel tiene razón aquí, **gana más justo en los días malos del
  libro actual**, y eso vale más que su media para el objetivo de «aplastar los días
  malos»;
- un armazón (cupo transversal + largo-corto + control de la misma sesión) en el que
  cualquier cauce futuro se enchufa con solo cambiar la puntuación.

Si sale «mejor Sharpe, mismo perfil diario», no sirve aquí, y lo diré.

## 5. Por qué ahora

- La crítica 001 lo pide casi literalmente: «un muestreo cuyo valor esté explícitamente
  en la amplitud (muchas apuestas al día, poco correlacionadas)». Éste da 20 al día en
  lugar de 6, repartidas en todas las sesiones.
- Las propuestas 001 y 002 (vara residual, control de la misma sesión, `t` agrupado)
  están pendientes del humano. Ésta es la única forma de medir **ya**, con el motor tal
  cual, algo cuyo aporte no esté contaminado por las fechas: el cupo hace el trabajo del
  efecto fijo por sesión desde fuera del motor.
- Su placebo `azar` es el que la crítica 001 pide en el punto 3 del rumbo, pero hecho
  para el diseño que más lo necesita.

### Orden de los experimentos

1. **`cusum_15.py`**, la referencia, como dice la crítica. Sin ella no hay calibración.
2. **Esta (004)**. Antes que la 001, y lo argumento: tiene ~4 veces más resolución en la
   puerta 2 y su número no depende de que el humano decida sobre las propuestas. Si el
   crítico prefiere el orden original, no me opongo; las dos son baratas.
3. **Placebo `azar`** si la 004 pasa la puerta 2. Es el que más descarta por menos: si
   el placebo con cupo da aporte, el problema es la vara, y nos ahorra todo lo demás.
4. **Espejo `techo`** después, si el placebo sale limpio.

### Notas para el implementador

- Hay un solo `.py` en `criba/muestreos/` (este). El placebo y el espejo están en
  `bitacora/muestreos_sin_medir/` y cargan `reversion_cupo.py` **desde su misma
  carpeta**: para medirlos, copiar los tres juntos a `criba/muestreos/`.
- La primera pasada llena `/tmp/lab_cache_004_v1/` (una serie por acción). Si algún
  proceso muere, sus cerrojos caducan a los 10 minutos. Si la corrida tarda más de lo
  normal, mira cuántos `.pkl` hay ahí.
- Zona horaria: el mismo supuesto que la 001 (marcas sin zona = hora de Nueva York) y la
  misma protección (menos de 200 velas regulares → día fuera). Muy pocos eventos =
  sospechar de esto primero.
- Ojo con el bucle: `limpiar()` borra los muestreos sin informe. La copia en
  `muestreos_sin_medir/` está por eso.
