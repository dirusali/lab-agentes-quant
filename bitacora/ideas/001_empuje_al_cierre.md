# 001 — El empuje vendedor de la última hora, y su devolución

- muestreo: `criba/muestreos/empuje_cierre.py`
- control del mecanismo: `criba/muestreos/empuje_cierre_espejo.py` (solo si el original pasa la puerta 2)
- propuesta asociada (vía lenta): `bitacora/propuestas/001_vara_residual_y_con_signo.md`
- ataca: **3.2** (dirección) de forma directa, y **3.3** (apuestas que no se ayudan) de forma indirecta

---

## Autopsia

### Con qué contamos de verdad

Es la primera vuelta. **No existe `registro_pruebas.csv` y no hay ningún
`res_*.md`**: la criba de tres puertas no ha corrido nunca, ni siquiera con la
referencia `cusum_15.py`. Todos los números de esta autopsia salen de
`00_ESTADO.md` (sistema anterior, no de esta criba) y de leer `criba/motor.py` y
`criba/correr.py`. En esta vuelta **no he podido ejecutar código** (el entorno
bloquea Python y la lectura de `raw_stocks`), así que el seguimiento de un caso
concreto en el minuto a minuto queda pendiente y lo explico más abajo. No lo
invento.

### ¿Qué propiedad física mide lo que hemos usado?

El CUSUM de 1,5σ en barras de dólar mide **cuánto se ha desplazado el precio en
una sesión, en una dirección, comparado con el ruido de esa misma mañana**. Es un
**segundo momento con signo descartado**: dispara igual hacia arriba que hacia
abajo, y `cusum_15.py` devuelve solo la fecha, sin decir hacia dónde fue. Es un
termómetro de *cuánto pasa*, no de *por qué pasa*.

Ejes que un muestreo de precio podría usar, y cuáles están en juego:

| eje | ¿lo usa alguien? |
|---|---|
| magnitud del desplazamiento intradía | **sí** (CUSUM) |
| signo del desplazamiento | **no**: se pierde al devolver solo la fecha |
| **cuándo** dentro de la sesión ocurre (apertura, mediodía, última hora) | **no** |
| precio movido por dólar negociado (elasticidad, liquidez) | **no** (las barras de dólar normalizan el tiempo, pero nadie mira cuánto precio compra cada dólar) |
| **propio vs. mercado** (residuo frente a SPY) | **no**: el CUSUM salta igual si cae la acción sola que si cae todo el índice |
| hueco nocturno vs. movimiento negociado | **no** |
| calendario de obligaciones (fin de mes, vencimientos, rebalanceos de índices) | **no** |
| dónde cierra dentro del rango del día | **no** (solo `rango_atr` y `pos_rango` del día anterior, en las variables) |

El CUSUM ocupa una sola fila de las ocho. Las otras siete no las ha tocado nadie.

### ¿Qué dicen las tres puertas sobre dónde falla?

Con las cifras de `00_ESTADO.md`:

- **Puerta 1, pasa**: +12,7% de recorrido sobre el control a 1,5σ, y aguanta fuera
  de muestra.
- **Puerta 2, falla**: «seguir la dirección del evento» da un aporte de **−0,006 a
  −0,026 en las 36 celdas**. Cero, o un poco peor.
- **Puerta 3, falla**: «qué barrera se toca antes» da una AUC de **0,48-0,53**. Los
  deciles de la tabla 3.2 (9,0 / 33,8 / 46,1 % de stop frente a 8,8 / 32,5 /
  45,9 % de objetivo) suben **clavados**.

Así que el diagnóstico es claro: **detectar no es el problema**. Lo que falta es
dirección. Leyendo `correr.py` se ve además por qué la familia CUSUM **tiene que**
morir en la puerta 2: la puerta 2 solo mide comprar (línea 177, «los cortos están
descartados») y el muestreo mezcla eventos al alza y a la baja. Si tras un tipo de
evento hubiera continuación y tras el otro reversión, en la puerta 2 se anularían.
**Cualquier muestreo que mida magnitud sin signo va a morir en la puerta 2 por la
misma razón**, sea cual sea su umbral, sus barras o su geometría. No vale la pena
gastar servidor en la variante siguiente de esa familia.

### ¿El umbral pide demasiada acumulación, o demasiado poca?

Lo que hay medido: 0,3σ → +1,7% de recorrido extra; 1,5σ → +12,7%; 3σ-5σ
(«vender tras caídas extremas») → señal que **cambia de signo fuera de muestra**.
Subir el umbral compra más *movimiento* y nada de *dirección*: por encima de 1,5σ
lo único que apareció fue minería de datos. El umbral **no es el mando que falta**.
Moverlo es mover la puerta 1, que ya pasa.

### Los movimientos grandes que no capturamos: ¿qué rastro dejaron antes?

El único caso documentado es NVDA, 20-23 nov 2026 (sección 3.4): el lunes abrió en
167,03 desde un viernes que tocó 124,50, **por una noticia publicada a las 08:55 del
lunes**, con el mercado cerrado. Ese movimiento **no podía dejar rastro previo en
el precio**: la información no existía el viernes. No es un fallo del filtro, y
ningún muestreo más fino lo habría evitado. La conclusión es otra: **una parte de
las pérdidas grandes es riesgo de exposición** (tener la posición abierta cuando
llega información con el mercado cerrado), y eso se gobierna con el tamaño, la
cobertura y la cartera, no con el «cuándo mirar».

Pendiente, porque no he podido ejecutar nada: coger los 20 mayores huecos de
apertura de 2016-2024 en las 60 acciones de la criba y mirar si los 60 minutos
anteriores al cierre del día previo tenían volumen o desplazamiento anómalo. Si no
lo tenían (lo que espero), se confirma que esos golpes son ruido de información,
no algo que un muestreo pueda ver venir. Se lo dejo apuntado al investigador.

### ¿Más potencia de detección lo resolvería?

No. La puerta 1 **ya pasa** y la AUC direccional es de 0,48-0,53 con un modelo que
*sí* sabía ordenar por volatilidad (AUC 0,65 en «¿toca el objetivo?»). El modelo
no es ciego: ve perfectamente que va a pasar algo. Lo que no hay en los datos que
le damos es el **signo**. Una red neuronal sobre las mismas variables sacaría lo
mismo; el estado ya lo dice («el algoritmo da igual»).

### ¿Y si el problema no es el muestreo?

**En gran parte no lo es**, y lo digo con números:

1. **El objetivo diario es incompatible con una cartera solo larga.** 30 plazas
   × 5.000 € = 150.000 € largos con beta ≈ 1. Un día en que el índice cae un
   1,33% cuesta unos −2.000 € *solo por beta*, antes de ninguna ventaja. Entre
   2016 y 2024 el SPY ha tenido muchos días así (estimo un 5-8% de las sesiones;
   el implementador lo puede contar en una línea). El objetivo dice **ninguno**.
   Con la puerta 2 midiendo solo largos y retornos brutos, ningún muestreo puede
   acercarnos a ese perfil. Esto es el mecanismo 3.3 visto desde la vara de medir.
2. **La puerta 2 premia la beta.** Mide el retorno bruto contra un control de días
   sin evento. Un muestreo que dispare cuando *todo el mercado* acaba de caer
   comprará rebotes del índice; en 2016-2024 (mercado al alza) eso sale positivo y
   es exactamente el «has encontrado beta» que el estado prohíbe.
3. **La puerta 2 no se parte por tramos**, aunque el estado lo exige para todo
   resultado. Solo la puerta 3 mira los tramos malos.

Por eso esta vuelta trae también una propuesta para cambiar la vara (ver arriba).
Y por eso la idea de abajo **está diseñada para que no dependa de la beta**:
dispara con el **residuo** frente al SPY, no con el precio bruto.

---

## 1. La idea en una frase

Cuando una acción cae mucho más que el mercado en la última hora y con mucho
volumen, suele ser alguien obligado a vender al cierre, no alguien que sabe algo,
y ese empuje se devuelve en los días siguientes.

## 2. El cauce

**Quién está obligado.** Todo el que tiene el **precio de cierre como referencia**
y no puede elegir otra hora:

- los fondos indexados y los ETF, que liquidan creaciones y reembolsos al cierre;
- los fondos de inversión con salidas de partícipes, que venden a valor
  liquidativo, es decir, al cierre de ese día;
- los programas de ejecución referenciados al cierre (MOC) de mesas que reducen
  riesgo por límites de margen o de pérdida diaria, que se disparan al final de la
  sesión porque es cuando se calcula el riesgo.

**Por qué no puede elegir no hacerlo.** Su mandato o su contrato fija el precio de
referencia. Un fondo indexado que vende a las 11:00 en vez de al cierre está
incumpliendo su seguimiento del índice. Una salida de partícipes se paga al valor
del día, no al de mañana.

**Por qué deja huella.** La última hora concentra flujo que no responde a
información sobre la empresa. Quien da liquidez a ese flujo (creadores de mercado,
arbitrajistas) exige un descuento por quedarse el inventario de un día para otro,
y ese descuento se devuelve cuando el inventario se recoloca. Es un empuje de
liquidez, no una noticia, y los empujes de liquidez se devuelven; las noticias no.

**Por qué el residuo frente al mercado.** Si cae todo el índice en la última hora,
el vendedor es el mercado entero (desapalancamiento general), y comprar ahí es
comprar beta en el peor momento. Exigir que la acción caiga **más de lo que explica
el SPY** separa el empuje propio del pánico común, y de paso hace que los eventos
se repartan por fechas distintas en vez de agolparse el mismo día de caída (3.3).

**Por qué con volumen.** Una caída residual sin volumen en esa ventana es precio
que se desliza solo, sin nadie obligado detrás. El cauce es **flujo con impacto**.

## 3. Qué momentos marca

En la sesión D, mira la ventana que va de **70 a 10 minutos antes del cierre**. La
ventana acaba 10 minutos antes porque la orden al cierre hay que mandarla antes de
las 15:50; así se entra al cierre de D sabiendo solo lo que se podía saber.

Dispara cuando se cumplen las tres a la vez:

- el retorno de la acción en esa ventana, **menos beta × retorno del SPY en la
  misma ventana**, está **2 desviaciones por debajo** de lo normal *para esa misma
  ventana en esa acción* (desviación calculada con las 60 sesiones anteriores);
- el volumen en dólares de la ventana es al menos **1,5 veces** la mediana de esa
  ventana en las 20 sesiones anteriores;
- la acción cerró el día anterior por encima de 5 $.

No dispara cuando la acción cae con el mercado, cuando cae sin volumen, cuando el
movimiento es al alza (eso es el espejo, el control), ni en las primeras ~60
sesiones de cada acción (sin historia no hay escala).

La beta es la de 60 días hasta D-1, recortada a [0, 3]. Los parámetros (2,0 / 1,5 /
60 min / 10 min) están **fijados antes de medir y no se barren**.

Frecuencia esperada: entre el 0,7% y el 2% de las parejas acción-sesión. Con 400
acciones y ~2.000 sesiones salen del orden de 5.000-15.000 eventos, por encima
del mínimo de 1.200 operaciones para entrenar en la puerta 3. Si salen menos de
3.000, la puerta 3 se queda corta en los primeros años y hay que decirlo al leer
el resultado.

## 4. La predicción falsable

Escrita antes de medir. Contra el control del motor (días sin evento), barreras
por defecto (tp 0,8 / sl 1,2):

| puerta | predicción | qué la mata |
|---|---|---|
| 1 | recorrido extra **entre +5% y +15%**, `t > 2` | `t ≤ 2` o recorrido extra ≤ 0: la ventana no tiene suficiente sustancia |
| 2 | **aporte ≥ +0,03 sigmas**, con más objetivos que stops respecto al control | **aporte ≤ +0,005 o negativo: idea muerta. No se reintenta con otra ventana, otro z ni otras barreras** |
| 2 (espejo) | el espejo (empuje comprador) da **aporte ≤ 0** | si el espejo sale con aporte ≥ la mitad del original, lo que se mide no es la devolución del empuje sino «última hora agitada → largo», y la idea muere aunque el original haya pasado |
| 3 | AUC media **0,52-0,55**; AUC en los tramos malos > 0,50 | AUC media ≤ 0,52 o hundimiento en 2018T4 / 2020 / 2022 |

Además, que no es puerta pero hay que leerlo en el informe: **sesiones distintas
con evento / eventos** tiene que ser claramente mayor que con el CUSUM de
referencia (más dispersión de fechas). Si los eventos se agolpan en los mismos días
igual que con el CUSUM, el filtro residual no está haciendo su trabajo.

**Lo que esta idea NO arregla, dicho ya:** aunque pase las tres puertas, sigue
siendo una cartera solo larga con riesgo de hueco nocturno (3.4) — de hecho, el
beneficio esperado llega justo en el salto nocturno. Para el perfil diario del
objetivo hace falta cubrir la beta, y eso es la propuesta 001, no este muestreo.
Si mejora el Sharpe pero deja el perfil diario igual, no sirve aquí.

## 5. Por qué ahora

- La familia «magnitud sin signo» está diagnosticada como muerta en la puerta 2
  por construcción (sección de autopsia). Lo siguiente con sentido es un muestreo
  **que lleve el signo dentro y lo justifique con un mecanismo**.
- De los siete ejes sin tocar, éste combina tres a la vez (**signo, hora del día,
  residuo frente al mercado**) en una sola hipótesis con un solo juego de
  parámetros: es la prueba que más descarta por una sola entrada en el registro.
- Es la primera entrada del registro: listón por azar todavía bajo (√(2·ln 2) ≈
  1,18). Conviene gastar esa entrada en algo con mecanismo, no en recalibrar el
  CUSUM.

### Orden de los experimentos

1. **`cusum_15.py` primero**, como referencia: sin ella no hay contra qué comparar
   y el registro está vacío. Es la prueba nº 1 (no cuenta como idea mía).
2. **`empuje_cierre.py`**. Si muere en la puerta 2, se acaba aquí: no se toca la
   ventana ni el z.
3. **`empuje_cierre_espejo.py`**, solo si el 2 pasa la puerta 2. Es el que más
   descarta por menos dinero: veinte minutos para saber si lo que se ha visto es el
   mecanismo o un artefacto.

### Nota para el implementador

- `empuje_cierre.py` asume que las marcas de minuto sin zona horaria están en hora
  de Nueva York y filtra a 09:30-16:00. **Verifícalo en un fichero antes de
  lanzar**: si las horas van en UTC, la ventana cae dos horas antes del cierre y el
  muestreo mide otra cosa. Si el filtro deja menos de 200 velas, el día se salta
  (mejor no marcar nada que marcar mal).
- Lee el diario del SPY directamente de `LAB_DATOS` y sus minutos con
  `cargar_minutos("SPY", dia)`, con caché por proceso.
