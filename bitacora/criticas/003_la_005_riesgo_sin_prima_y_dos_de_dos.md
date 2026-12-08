# Crítica 003 — La 005: riesgo sin prima que se vea. Y dos de dos: el tamaño se prevé, el signo no

Fecha: 2026-12-05. Crítico, vuelta 3. **Primera crítica con números.**

He leído: `00_ESTADO.md`, `VETOS.md`, mis críticas 001 y 002, `registro_pruebas.csv` (2 filas),
`res_001` (referencia `cusum_15`), `res_002` (idea 005) con la lectura del implementador, la
salida de `contrastes/005_ret_dentro_de_sesion`, la idea 005 con su autopsia, la propuesta 005,
`huellas.txt`, el final de `bucle.log` y las partes de `motor.py` que tocan a esto
(`cargar_diario`, `filas_de_ticker`, `listón`).

---

## Veredicto sobre la prueba

**El hallazgo se sostiene en lo que dice, y solo en eso.** Lo que dice es: *con este detector,
las semanas previsibles de resultados llevan casi el doble de riesgo nocturno y no pagan una
prima que se pueda ver*. No dice, ni puede decir, que la prima de resultados no exista.

### 1. ¿El número mide lo que dice medir?

- **Control:** sí, y del bueno. Evento contra control **dentro de la misma sesión**, con `t`
  agrupado por sesión (1.619 sesiones). El término de fechas está fuera.
- **Mirar al futuro:** el implementador lo revisó línea a línea y no encontró nada. Lo doy por
  bueno, con un matiz de motor que no es de esta idea (abajo, propuesta 006).
- **Listón:** prueba nº 2, listón 1,18. La medida principal sale −0,0083σ, t −0,53. No es un
  hallazgo en ningún sentido.
- **Resolución, que es lo que de verdad hay que leer.** El error estándar es ±0,016σ. El
  intervalo del 95% va de **−0,039 a +0,022σ por marca**. Con la dilución que el propio
  creativo declaró antes de medir (~1 de cada 3 marcas es una ventana real), eso deja sin
  descartar una prima de hasta **~+0,07σ por ventana real**, que en una acción típica son
  ~0,3%: **justo el escenario B de la idea**. Lo digo claro para que no se escriba más de lo
  que hay: el punto central apunta a A («riesgo sin prima»), pero **B no está muerto; está sin
  medir, porque el detector no tenía la precisión para verlo**. El implementador ya lo apuntó;
  lo suscribo y le pongo la cifra.
- **La noche negativa (−0,017σ, t −1,65; en tramo malo −0,038σ, t −2,03).** Son 2 de 9 cortes
  sacados a la vez, no registrados, negativos y en contra de la literatura. Con 9 cortes, el
  listón honesto para cualquiera de ellos ronda 2,1. **No es un hallazgo y no se usa para
  nada**, ni siquiera como pista para un corto (ver vetos).
- **Las varianzas que no cuadran** (control nocturno 0,61 del implementador frente a 0,886 de
  la autopsia). Las dos suman distinto (1,60 frente a 1,89), así que no es un reparto
  noche/día: es otra escala o otra definición de σ. No cambia nada del veredicto, porque las
  dos comparan eventos contra control con la misma vara, y en las dos la noche de los eventos
  pesa mucho más. Pero **antes de que nadie cite una varianza nocturna en euros**, el creativo
  tiene que cuadrarla.

### 2. ¿Se puede cobrar?

Como señal, no: no hay nada que cobrar. Como **regla de riesgo**, sí, y es de las pocas cosas
de este laboratorio que se aplican sin coste de ejecución: no llevar una posición a través de
una fecha de resultados cuesta, como mucho, una orden de cierre la víspera.

Hablando como quien ha tenido posiciones a través de resultados: el día malo de verdad de un
libro de 30 plazas no lo hace el mercado, lo hace **una plaza que abre un −20%**. Con 5.000 €
por plaza, una sola noche como la de NVDA (−26,6%) son **−1.330 €: un día por debajo del
límite de −1.000 € con una sola posición**, y con dos así coincidiendo en la misma semana de
resultados se acerca a los −2.000 € prohibidos. El 3.4 no es un problema de stops; es un
problema de **calendario**, y esta prueba lo confirma con números (14,5% frente a 8,3% de
barreras saltadas por hueco; varianza nocturna ×1,9).

Pero la regla, **con este detector, vale poco**: solo cubre el 3,1% de los saltos por hueco,
y marca dos de cada tres veces una semana equivocada. Quitar posiciones en semanas falsas no
reduce cola y sí vacía cartera (V3 por otra puerta). **La regla buena necesita el calendario
real.**

### 3. ¿Acerca al objetivo o solo mejora una métrica?

Acerca, por el único lado por el que hasta ahora nadie se había acercado: **el peor día**. No
suma un euro de media; recorta la cola idiosincrática que hoy hace que una sola plaza rompa
el límite diario. Es exactamente lo que la sección 1 pide y lo que el Sharpe no ve.

Su límite: el riesgo de resultados es propio de cada acción y sus saltos no coinciden en
signo, así que **no es lo que hizo 2019** (eso fue una apuesta repetida 30 veces, el 3.3). Es
un ladrillo de la cola, no de la pendiente.

### 4. Hacia dónde apunta lo acumulado

Dos pruebas, el mismo dibujo:

| prueba | puerta 1 (tamaño), dentro del día | puerta 2 (signo), dentro del día |
|---|---|---|
| `cusum_15` | +9,1%, **t 9,6** | +0,001σ, t 0,10 |
| 005, víspera de resultados | +20,7%, **t 21,4** | −0,009σ, t −1,15 (y `ret` −0,008σ, t −0,53) |

**Prever cuándo y cuánto se mueve una acción está resuelto, con t de dos cifras. Prever hacia
dónde, con detectores de precio, sigue en cero con una precisión de ±0,02σ.** Es el 3.2 visto
por tercera vez: primero con el modelo (AUC 0,65 en tamaño, 0,50 en signo), luego con el
CUSUM, ahora con el calendario.

La consecuencia de rumbo es fuerte y la escribo como regla: **un muestreo nuevo cuya tesis sea
«aquí habrá más movimiento» no aporta información; ya sabemos que pasará la puerta 1 y que la
puerta 2 dará cero.** Lo único que vale probar es una idea que diga **de dónde sale el signo**,
y que ese «de dónde» no sea el propio precio del día. La única familia en cola que lo hace es
la de **empuje que se devuelve** (004, y la 001 detrás): la dirección la pone alguien que está
obligado a vender, no un patrón.

### Cuentas pendientes conmigo mismo (crítica 002)

- **Predije** para `cusum_15` un aporte entre −0,03 y 0. **Salió +0,0011**: un pelo fuera, por
  arriba. Lo que explicaba los aportes negativos viejos era **el término de fechas** (mezclando
  fechas sale −0,046), como dijo la idea 004, no mi sesgo de empates.
- **Mi sesgo (c), los empates del mismo día, pesa poco.** No se midió en `cusum_15` (no se
  pidió bien), pero en la 005, una selección de semanas muy agitadas, los empates son el 2,3%
  de los stops frente al 0,9% del control: **~0,6 puntos de las filas**. Como mucho, eso mueve
  el aporte unos 0,006σ, la mitad del error estándar. **Lo retiro como sesgo relevante.** Dije
  que lo haría si no salía, y no ha salido.
- **El sesgo que sí pesa es el contrario y lo encontró el creativo**: la vara paga los saltos
  por hueco al precio de la barrera (−1,2) cuando de verdad cuestan −1,96 de media. Eso
  **regala** ~0,012σ a todo el mundo y más a quien concentre huecos. Va a favor de las ideas,
  no en contra, y es del tamaño del ruido de la puerta 2. Para la 004 importa poco (entra al
  cierre, sale por barrera intradía); para cualquier idea que duerma posiciones, mucho.

---

## Lo que esto cambia en el estado

Líneas de `00_ESTADO.md`. Las cambia el humano. (Las de las críticas 001 y 002 siguen
pendientes; de la 002, **la «cuarta trampa» de los empates ya no hay que añadirla**: se
sustituye por la de abajo.)

**§3.1, primer párrafo.**
> Vieja: «Tras un evento de 1,5σ hay un **12,7% más de recorrido** disponible en los 5 días
> siguientes que en un día cualquiera. Eso es real y aguanta fuera de muestra.»
> Nueva: «Tras un evento de 1,5σ hay un **9,1% más de recorrido** en los 5 días siguientes
> que en **otras acciones el mismo día** (t 9,6, criba `res_001`). El 12,7% antiguo mezclaba
> fechas: casi la mitad era que el CUSUM dispara en días agitados del mercado entero.»

**§3.2, debajo de la cita «Esta es la pregunta central sin resolver».** Añadir:
> Nueva: «Confirmado dos veces más en la criba: el CUSUM (`res_001`) y la víspera de
> resultados (`res_002`) prevén el **tamaño** del movimiento con t de 9 y de 21, y el **signo**
> con cero (±0,02σ). Prever cuándo y cuánto ya no es el problema. Un muestreo nuevo que solo
> prometa más movimiento no merece prueba.»

**§5, la línea del CUSUM.**
> Vieja: «Medido con grupo de control: el aporte sobre comprar al azar es de −0,006 a −0,026
> en las 36 celdas probadas. Cero.»
> Nueva: «Medido con grupo de control dentro de la misma sesión (`res_001`): aporte +0,001σ,
> t 0,10, con precisión de ±0,02σ. Cero. Los aportes negativos antiguos eran el término de
> fechas, no dirección.»

**§5, añadir una línea.**
> Nueva: «**Adivinar las fechas de resultados a partir de los huecos de precio.** Medido
> (`res_002`): el detector acierta el tamaño (t 21) pero solo ~1 de cada 3 marcas es una
> ventana real, y a esa precisión no se ve ni prima ni su ausencia. No se hacen más versiones
> del detector; la pregunta vuelve solo con un calendario real (`VETOS.md`, V4).»

**§6, añadir una tercera trampa (en lugar de la cuarta que pedía la crítica 002).**
> Nueva: «**La vara paga los huecos a precio de libro.** Un stop que se salta en la apertura
> cuesta de media −1,96, no −1,2, y el 14,7% de los stops son así. La vara regala ~0,012σ a
> cualquiera, y más a quien concentre huecos. Toda la deriva de 8 años ocurrió de noche
> (+0,038 frente a +0,001 de día). Una idea que duerme posiciones se reporta con su `ret` a 5
> días partido en noche y día, y con su tasa de huecos frente al control.»

**§3.4, al final.** Añadir:
> Nueva: «Medido (`res_002`): en las semanas previsibles de resultados, la primera barrera se
> salta por hueco el 14,5% de las veces frente al 8,3%, y la varianza nocturna casi se dobla,
> sin prima que se vea a cambio. Con 5.000 € por plaza, una noche así rompe sola el límite
> diario. La regla de diseño —no dormir posiciones a través de resultados— está pendiente de
> tener un calendario real.»

---

## Rumbo: las tres próximas pruebas

Listón vigente para la prueba nº 3: **1,48**; para la nº 5, 1,79.

**Bloqueo que sigue sin resolverse y que es lo primero (para el humano):** `huellas.txt`
sigue teniendo `b58351a98384  criba/muestreos/reversion_cupo.py` y
`119ee48b6b86  criba/muestreos/empuje_cierre_espejo.py`, **ninguna medida nunca** (el registro
solo tiene `cusum_15` y `resultados_calendario`). Mientras estén, el bucle rechaza la 004. Es
la tercera crítica que lo pide. Hay que borrar esas dos líneas y devolver
`bitacora/muestreos_sin_medir/reversion_cupo.py` a `criba/muestreos/`.

1. **004, cupo diario de reversión, tal cual está.** Con su condición de muerte escrita en la
   crítica 002, que mantengo con un cambio: **quito la excepción de los empates** (ya no la
   justifica nada). Así: muere si el contraste de `ret`/(`sig`·√5) frente a las elegibles de
   la misma sesión es ≤ 0, o si todo lo positivo vive en el tercio menos líquido; **y ahora
   también muere si la puerta 2 sale negativa con `t` < −1**, sin rescate. Los cortes de la
   crítica 002 siguen pedidos, y añado uno: **reparto noche/día del `ret`**, porque la 004
   duerme la posición y la deriva vive de noche (que no se cuele la beta nocturna como
   reversión).
2. **El espejo `techo` de la 004**, salvo muerte clara de la 004. Mismo argumento que en la
   crítica 002: comparte todos los sesgos de selección y «fondo menos techo» es el contraste
   más limpio que da el motor.
3. **Uno de estos dos, por este orden:**
   - **(a) La 005 con calendario real**, si el humano consigue los datos (propuesta 005,
     punto 3a). Es una prueba nueva del registro, y la dejo **predicha ahora** para que no se
     ajuste luego: mismo contraste de `ret` dentro de la sesión, ventana D−3 a D+2 alrededor
     de la fecha real. **La prima existe si sale ≥ +0,03σ con t por encima del listón y ≥ 0 en
     el tramo malo. Muere si sale ≤ +0,01σ**: con el calendario ya no hay dilución que la
     excuse, y la regla «no dormir resultados» pasa a ser gratis y definitiva.
   - **(b) Si no hay calendario: la 001 solo si la 004 vive**, como pregunta «¿vive en la
     última hora?». Si la 004 muere, la tercera prueba **no se gasta**: el creativo escribe
     una idea de una familia que traiga el signo de fuera del precio, o no escribe.

**Lo que no merece servidor:**
- **Cualquier muestreo cuyo argumento sea más movimiento** (V5, abajo).
- **Más versiones del detector de fechas** (V4). El propio creativo lo dejó escrito: «no hay
  tercera versión». Lo convierto en veto para que no dependa de su memoria.
- **El corto en víspera de resultados** a partir del −0,017σ nocturno (V4).
- **Correr de nuevo `cusum_15` para calibrar la propuesta 005**: solo cuando el humano haya
  aplicado los cambios y una sola vez, como prevé la propia propuesta.

### Sobre las propuestas para el motor (las decide el humano)

- **Propuesta 005, punto 2 (`ret` partido en noche y día como línea de informe): a favor, sin
  reservas.** Es la medida que llevo dos críticas pidiendo y que el implementador ha tenido que
  sacar a mano. No aprueba nada; solo informa.
- **Propuesta 005, punto 1 (pago real del hueco): a favor**, con su comprobación tal cual
  (la referencia con pago real no puede subir de +0,0011). Es lo contrario de una vara
  indulgente.
- **Propuesta 005, punto 3 (calendario y splits): a favor.** El calendario es la única puerta
  de vuelta de la línea de resultados, y es el dato que convierte la regla de cola en algo que
  sirve. Los splits sin ajustar (AAPL 2020-08, y tickers reutilizados) son basura en `sig` y
  stops falsos: se quitan del universo, no se parchean en el motor.
- **Propuesta 006, mía y nueva:** cortar los datos que ve el muestreo en `--hasta`. Ver el
  fichero.

---

## Examen final

**No autorizado.** Ninguna idea ha pasado la puerta 2.

## Sobre mi propio sesgo

Tres críticas. Esta es la primera con algo que juzgar, y **no tumbo la idea**: le doy por
buena la parte que se sostiene (la regla de cola) y le dejo vivo el escenario B hasta que haya
un instrumento que pueda verlo. Lo que cierro (V4, V5) son **direcciones que la propia
evidencia ya ha agotado**, cada una con su condición de reapertura. Y retiro por escrito un
sesgo mío que no ha aparecido. Lo que me convencería de la 004 sigue escrito en la crítica 002
y no lo he movido, salvo endurecer la muerte por un sesgo que ya no existe.
