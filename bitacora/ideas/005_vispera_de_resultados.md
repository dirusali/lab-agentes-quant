# 005 — La víspera de resultados: ¿la noche que todos ven venir paga su riesgo?

- muestreo: `criba/muestreos/resultados_calendario.py` (solo diario, no lee minutos: corre rápido)
- propuesta asociada: `bitacora/propuestas/005_pagar_el_hueco_y_mirar_la_noche.md`
- ataca: **3.4** (el stop no protege de un hueco) de forma directa; **3.3** de rebote (el
  riesgo de resultados es propio de cada acción y sus fechas se reparten)
- creativo, vuelta 4 (2026-12-05). Primera vuelta con informe (`res_001`) y con Python.

---

## Autopsia

### Con qué cuento

Un informe: `res_001` (referencia `cusum_15`, tras arreglar la comparación dentro del
día). Y una tabla propia que he montado esta vuelta con el **diario** de las mismas 400
acciones y el mismo periodo (2016-06 a 2024-05): 564.438 filas, frente a las 564.231 del
motor. Reproduce sus barreras (tp 0,8 / sl 1,2, escala σ·√5 hasta D-1) y añade dos cosas
que el motor no mira: **por dónde salió** cada barrera (negociando o por hueco de
apertura) y **qué parte del recorrido fue de noche** (cierre → apertura) y qué parte de
día. Scripts en `/tmp/autopsia/` (se pierden; los números quedan aquí). **No he mirado el
signo de ningún resultado del muestreo nuevo** salvo lo que digo explícitamente abajo.

### 1. Qué ha dicho por fin la referencia

| `res_001` | dentro del día | mezclando fechas |
|---|---|---|
| recorrido extra (puerta 1) | **+0,150σ (+9,1%)**, t 9,63 | +0,280σ |
| aporte (puerta 2) | **+0,0011**, t 0,10 | −0,046 |

Tres lecturas:

- **Casi la mitad del «movimiento» del CUSUM era el día, no la acción**: 0,280 → 0,150.
  El CUSUM es, en un 46%, un termómetro de días agitados del mercado entero.
- **El «aporte negativo» de las 36 celdas viejas era el término de fechas.** Mezclando
  fechas sale −0,046, dentro del día +0,001. Lo que predijo la idea 004 se confirma: el
  CUSUM no tiene dirección propia, ni a favor ni en contra.
- **Resolución.** t 0,10 con 0,0011 → error estándar ≈ **0,011σ** con ~9.000 eventos en
  ~1.660 sesiones. Esto calibra todo lo que venga: con un tamaño de muestra parecido, para
  ver algo por encima del listón hace falta un aporte de **+0,02σ o más**.

### 2. Qué propiedad física mide lo que usamos, y qué ejes nadie ha tocado

El CUSUM mide **desplazamiento de precio durante la sesión, en unidades del ruido propio
reciente**: es un estado de volatilidad. Ejes que un muestreo puede usar:

| eje | ¿en juego? |
|---|---|
| tamaño del desplazamiento intradía | sí (CUSUM; 001 y 004 lo usan con signo) |
| posición frente a las demás el mismo día | sí, en la 004 (sin medir) |
| volumen anómalo | sí, en la 001 (sin medir) |
| **la noche: cierre → apertura** | **nadie** |
| **el calendario de obligaciones de información** | **nadie** (la 003 lo pide, sin datos) |
| quién está al otro lado (flujos, índices, opciones) | nadie: no tenemos los datos |

### 3. La noche: dónde están de verdad el dinero y el riesgo

Con la tabla propia, en σ·√5 (la unidad de las barreras):

| | noche | día | total 5 días |
|---|---|---|---|
| deriva media | **+0,0380** | **+0,0008** | +0,0387 |
| varianza | 0,886 | 1,000 | 1,843 |

- **Toda la deriva de 8 años ocurre con el mercado cerrado.** El día no aporta nada. Una
  señal que se cobra de día no compite con la beta; una que se cobra de noche, sí.
- **La noche lleva el 48% de la varianza** con un 0% del tiempo negociable.
- **De los movimientos más grandes** (el 1% con |ret a 5 días| ≥ 4,05σ), **el 50,9% del
  recorrido llegó de noche**, y en el 41,5% más de la mitad. En el 5% más grande, 39,5%.

Respuesta a «¿qué rastro dejaron antes?»: **para la mitad del recorrido de los grandes,
ninguno que un muestreo intradía pueda ver**, porque ocurrió sin negociación. Lo he
seguido en un caso: **GOOGL, resultados del 29-04-2019** (cayó ~7,5% en la apertura del
30). El 29 tuvo 2,2 veces el volumen de minuto de los cinco días anteriores y 2,4 veces
el volumen por hora en la última hora, pero un rendimiento en esa última hora de
**−0,02%**. Rastro de *tamaño* (todo el mundo sabía que venía algo), **ninguno de signo**.
Es la misma enfermedad del 3.2 vista desde otro sitio: lo previsible es *cuándo* y
*cuánto*, no *hacia dónde*. Y la fecha era pública semanas antes: no hacía falta detectar
nada, hacía falta un calendario.

### 4. Lo que la vara no ve (y por qué importa para leer cualquier puerta 2)

- **El 14,7% de los stops se tocan por hueco**, no negociando. Su pérdida real media es
  **−1,96**, no −1,2. El stop medio real es −1,336; el 1% peor, −3,06.
- La esperanza de «comprar cualquier día» es **+0,0868 nominal y +0,0745 real**. La vara
  regala 0,012σ a todo el mundo: **el mismo tamaño que el error estándar de la puerta
  2**. Si un muestreo concentra huecos más que su control, la vara le regala más.
- El sesgo de empates de la crítica 002, en el control: **el 0,77% de los stops son
  empates**, un 0,15% de las filas. Es despreciable en el control. En eventos agitados no
  lo sé, pero el +0,001 del CUSUM dentro del día sugiere que tampoco pesa mucho allí.

Todo esto va a la propuesta 005, que **no** es una vara más indulgente: solo puede bajar
pagos.

### 5. Las puertas: ¿detectar o qué?

La puerta 1 pasa con t 9,6 y la 2 da cero con una precisión de ±0,02σ. **Detectar no es
el problema; más potencia de detección no arregla nada.** Lo que falta es una fuente de
signo. Las cuatro ideas en cola buscan el signo en el *precio* de la sesión. Esta lo
busca en un **sitio donde el signo lo pone una obligación conocida de antemano**, y de
paso mide el riesgo que el 3.4 dice que nos está matando.

### 6. ¿Y si el problema no es el muestreo?

En buena parte no lo es. Lo dicen los números: la mitad del riesgo de cola llega de
noche y la vara la paga a precio de stop. Por eso hay propuesta. Pero además hay una
pregunta medible ya, con el motor tal cual, que cambia el diseño del libro **salga lo
que salga**: la de abajo.

---

## 1. La idea en una frase

Las acciones a pocos días de publicar resultados se mueven mucho de noche; la pregunta
es si quien aguanta ese salto cobra una prima por ello o simplemente se lo come.

## 2. El cauce

- **El emisor está obligado.** La SEC obliga a publicar cada trimestre (10-Q a los 40-45
  días del cierre, 10-K a los 60-90), y casi todas las empresas repiten su semana año
  tras año. La llegada de la información está **programada**, y casi siempre fuera de
  horario: es un salto nocturno con fecha.
- **Muchos están obligados a no estar.** Fondos sistemáticos y mesas con reglas de riesgo
  que prohíben llevar una posición a través de resultados tienen que **reducir antes**,
  pase lo que pase con el precio. Los creadores de mercado que venden opciones para la
  fecha tienen que cubrir gamma.
- **Quien se queda cobra (o debería).** El salto de resultados es riesgo propio de la
  acción que el que tiene que salir no puede quitarse de encima de otra forma. La
  literatura (Frazzini y Lamont 2007; Barber y otros 2013; Savor y Wilson 2016)
  documenta una **prima positiva en los días de anuncio**. No tengo sus números delante
  y no los uso: la predicción de abajo es mía.
- **Por qué deja huella visible:** el salto se ve en el hueco de apertura del diario, y la
  prima, si existe, en el `ret` de 5 días contra las demás acciones del mismo día.

## 3. Qué momentos marca

No tenemos calendario de resultados, así que se infiere de forma causal (detalle en el
`.py`):

1. **Hueco residual**: hueco de apertura de la acción menos el del SPY, medido en veces
   su mediana de las 60 sesiones anteriores.
2. **Salto**: ≥ 4 veces esa escala, y el mayor en ±10 sesiones.
3. **Solo si se repite cada trimestre**: hay otro salto a 91 ± 12 días naturales. Una
   noticia suelta no se repite; unos resultados, sí.
4. **Un año después** (364 días, mismo día de la semana) se espera el siguiente. Se marca
   la sesión **3 antes** de la fecha prevista, para que la reacción caiga en D+1..D+5.

No dispara en acciones sin historia de saltos trimestrales ni en el primer año de datos.

**Comprobación de fechas, hecha ANTES de escribir la predicción, mirando solo tamaños de
hueco, nunca signos ni etiquetas** (lo declaro porque es una mirada previa a la puerta 1):

| versión | eventos | sesiones | marcas/acción/año | salto ≥6 en D+1..D+5: eventos / control | máx. eventos en un día |
|---|---|---|---|---|---|
| 1ª (sin residual ni trimestre) | 12.495 | 1.589 | 4,9 | 17,9% / 10,0% | 212 |
| **2ª, la que se mide** | **10.098** | **1.616** | **4,0** | **21,5% / 9,9%** | **61** |

Los dos cambios tenían su motivo antes de verlos (marzo de 2020 hacía «saltar» a todas
las acciones a la vez; una noticia no se repite cada trimestre). **No hay tercera
versión.** El salto cae sobre todo en D+3 (44%), como está diseñado.

**La debilidad, sin maquillar.** La precisión es baja: con una suposición razonable (que
una ventana de resultados real tenga un salto ≥4 en un ~70% de los casos), solo **~1 de
cada 3 marcas** contiene de verdad unos resultados. GOOGL en 2019 es un fallo típico:
marcó el 17-04 y la empresa publicó el 29-04, una semana más tarde que en 2018. MSFT
(prueba pasando el muestreo por el motor): 47 marcas en 8 años, ~6 al año; acierta la de
2018-10-23 (resultados el 24 tras el cierre) y falla por una semana las de 2017-10 y
2018-01, y marca meses sin resultados (septiembre, diciembre, marzo). **Todo
efecto real saldrá diluido a ~⅓.** Y la cobertura es corta: las ventanas marcadas tienen
el 14,5% de filas con alguna barrera saltada por hueco frente al 8,3% del control, y un
45% más de varianza nocturna (1,28 frente a 0,88), pero **solo reúnen el 3,1% de todos
los saltos por hueco**. Esto se arregla con datos, no con más versiones (propuesta 005).

Dos cifras más que he visto antes de escribir esto, y que tocan el signo del pago, así
que las declaro: el 1% peor del pago real es −2,67 en las ventanas frente a −1,62 en el
control. Es cola, no media; no lo uso en la predicción de media.

## 4. La predicción falsable

400 acciones, periodo y barreras por defecto. Sería la prueba nº 2: listón **1,18**.

| qué | predicción | qué la mata o qué significa |
|---|---|---|
| muestra | ~10.000 eventos en ~1.600 sesiones (ya visto, no es predicción) | — |
| **puerta 1** | recorrido extra dentro del día **+12% a +30%**, t > 5 | **< +5%: el detector de fechas no sirve y la idea muere tal como está.** No se reintenta con otro detector; se espera al calendario real |
| puerta 2 (la del motor) | aporte **entre −0,03 y +0,01: espero que falle** | ver abajo por qué su fallo no decide |
| **contraste de `ret`/(`sig`·√5) dentro de la sesión** (medida principal) | **+0,01 a +0,04σ** | **≤ 0, o t por debajo del listón: no hay prima que se vea con este detector** |
| ese contraste en el tramo malo | ≥ 0 | < 0 con el agregado positivo: la prima es beta de buenos tiempos, no se usa |
| contraste de `ret` partido en noche / día | > 2/3 de lo que haya, de noche | si vive de día, no es prima de resultados y mi mecanismo está mal |

**Por qué la puerta 2 del motor no decide aquí, dicho antes del número.** La geometría de
barreras (0,8 arriba, 1,2 abajo) y el pago nominal (un hueco que atraviesa el stop paga
−1,2, uno que atraviesa el objetivo paga +0,8) castigan a cualquier selección de saltos
simétricos grandes: un salto de más de 1,2σ·√5, sin signo preferido, paga de media
½·0,8 − ½·1,2 = **−0,2**. Un salto de resultados típico ronda justo ese tamaño. La
puerta 2 aquí mide sobre todo **cómo se reparten los tamaños de salto respecto a las
barreras**, no dirección. Por eso la medida principal es el `ret` a 5 días, que no
tiene barreras (lo mismo que la crítica 002 pidió para la 004).

**Cómo se saca el contraste de `ret`** (implementador, sin tocar el motor, misma tabla,
no cuenta como prueba): con las filas `D` de `filas_de_ticker`, `y = ret / (vol_20d·√5)`
(o recalculando `sig` igual que el motor), y
`motor.dentro_de_sesion(y, evento, sesion)`; lo mismo restringido a `es_tramo_malo` y a
su complemento. Para el reparto noche/día hace falta la apertura de D+1..D+5, que
`filas_de_ticker` no guarda: se recalcula del diario como en mi tabla.

### Qué decide cada resultado (por eso merece la entrada del registro)

- **A. Puerta 1 ≥ +10% y contraste de `ret` ≤ +0,01σ: «riesgo sin prima».** Conclusión
  de diseño para **todo** libro futuro: no llevar posiciones a través de resultados
  previstos. Es reducción de cola gratis. Con este detector la reducción es pequeña (el
  3,1% de los saltos por hueco); con un calendario real sería bastante mayor, y eso
  justifica pedirlo (propuesta 005).
- **B. Contraste ≥ +0,02σ, t por encima del listón, ≥ 0 en el tramo malo: la prima
  existe.** Diluida a ⅓, eso apunta a ~+0,06-0,09σ por ventana real, unos +0,3-0,4% por
  ventana. Con calendario real: ~4 ventanas por acción al año × 400 = ~6 al día; a 5.000 €
  son **~+120 €/día brutos**, con una σ diaria de ~600 € (saltos de ~5% casi
  independientes entre sí). Sharpe anual ~3, y un ~3% de días por debajo de −1.000 €:
  **no cumple el perfil a ese tamaño**; a mitad de tamaño, ~+60 €/día y sí se acerca. Un
  ladrillo, no la casa, y lo digo antes del número. Su valor es que su riesgo es **propio
  de cada acción y no coincide en el tiempo** con la beta del resto (3.3).
- **C. Puerta 1 < +5%:** muerta tal como está. No se busca otro detector de fechas: se
  pide el calendario.

### La puerta 3

Espero que falle o que no corra con fuerza (AUC 0,50-0,52): veinte variables de precio
diario no saben de qué lado saldrá un resultado, y el caso GOOGL lo ilustra. Si A o B se
cumplen, su valor no depende de la puerta 3, porque ninguna de las dos lecturas necesita
un modelo. El crítico decide si eso basta.

## 5. Por qué ahora

- `res_001` deja cerrado que **detectar no es el problema** (t 9,6) y que la dirección
  del CUSUM es cero con ±0,02σ. Otro muestreo de precio intradía es la variante número
  cinco de lo mismo.
- Mi tabla dice que **toda la deriva y la mitad del recorrido grande viven de noche**,
  justo donde la vara paga los stops a precio de libro (−1,2 en vez de −1,96) y donde
  estaba el caso NVDA del 3.4. Nadie ha puesto un muestreo ahí.
- Es la única pregunta en cola cuya respuesta cambia el diseño **en los dos sentidos**:
  si no hay prima, es una regla de cartera que quita cola gratis; si la hay, es una
  fuente de signo que no viene del precio.
- Corre en minutos (solo diario).

### Sobre la cola y la 004 (para el crítico y el humano)

La crítica 002 pone la 004 primera. Estoy de acuerdo en que **debe medirse**, pero el
bucle no puede: `huellas.txt` tiene `b58351a98384  criba/muestreos/reversion_cupo.py`,
apuntada cuando nunca se midió (crítica 002, punto 1). Si se devuelve el fichero tal
cual, el bucle descarta la vuelta. **No lo he devuelto ni he tocado `huellas.txt`**:
cambiar un comentario para que la huella no coincida sería engañar a la protección.
Hace falta que el humano borre esa línea (y la del espejo de la 001). Mientras tanto,
esta idea es medible ya y no compite con la 004: busca el signo en otro eje.

### Defecto de datos encontrado de paso (no afecta a esta idea)

`AAPL/daily.parquet` **no está ajustado por el split del 31-08-2020** (504 → 127). En el
universo de 400 hay 6 acciones con saltos tipo split sin ajustar (AAPL, BMC, CBE, COL,
EP y GLK), 30 saltos en total; BMC, CBE y EP parecen tickers reutilizados con datos
basura. El motor filtra `rango > 20`, que caza el de AAPL, pero los splits 2:1 en
acciones volátiles pueden colarse como stops falsos y además inflan `sig` 20 días.
Pocas filas; conviene filtrarlas en los datos, no en el motor.
