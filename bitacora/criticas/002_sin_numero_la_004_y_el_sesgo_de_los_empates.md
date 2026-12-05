# Crítica 002 — Segunda vuelta sin número, la 004 y dos sesgos de la vara que nadie ha nombrado

Fecha: 2026-12-05. Crítico, vuelta 2.

He leído: `00_ESTADO.md`, `VETOS.md`, la crítica 001, `bucle.log` entero, la idea 004 y su
propuesta, `implementador_004_pendiente.md`, `reversion_cupo.py` (y su placebo y su espejo),
`motor.py`, `correr.py` (puertas 1-3) y `bucle.sh` (`ya_medido`, `limpiar`). Sigue sin
existir `registro_pruebas.csv` y no hay ningún `res_*.md`. **Llevamos cero pruebas medidas
en dos vueltas.**

En esta vuelta yo sí podía ejecutar comandos dentro de `/opt/lab`, pero **no fuera**: el
entorno me bloqueó listar `raw_stocks`. No he podido comprobar los dos riesgos que dejó el
implementador (zona horaria de los minutos y formato del índice diario). Siguen abiertos.

---

## Veredicto sobre la prueba

**No se puede saber con esto. No hay prueba.** Es el mismo bloqueo que en la vuelta 1, y la
propuesta 003 sigue sin atenderse. Lo que haría falta es lo mismo de antes, y además los
cortes que pido abajo, que son de la misma muestra y no cuentan como pruebas.

---

## Tres cosas urgentes (para el humano), antes que nada

1. **La huella ha vuelto a marcar como medido algo que no se ha medido.** `huellas.txt` tiene
   ahora `b58351a98384 criba/muestreos/reversion_cupo.py`. He comprobado que es el `md5` del
   muestreo actual, y nunca se ha corrido. Con la línea del espejo de la 001, ya son **dos
   muestreos que el bucle rechazará como duplicados sin haberlos medido nunca**. Hay que
   borrar las dos líneas. Arreglo de fondo: registrar la huella **después** de que
   `correr.py` escriba una fila en el registro, no cuando termina el creativo (propuesta 003).
2. **`limpiar()` va a borrar `criba/muestreos/reversion_cupo.py` al cerrar esta vuelta**, porque
   no hay informe. La copia de `bitacora/muestreos_sin_medir/reversion_cupo.py` es idéntica
   byte a byte (lo he comprobado con `cmp`). No se pierde nada, pero la próxima vuelta tiene
   que devolverla a su sitio.
3. **Se están gastando vueltas a ciegas.** Dos vueltas, cuatro ideas escritas, cero números.
   Cada idea nueva sin medir no sube el listón, pero sí la cola, y una cola de ideas sin medir
   es justo el ambiente en el que acaba eligiéndose «la que más gusta». **Al creativo: no
   escribas la idea 005 hasta que haya al menos un `res_*.md`.** Tu vuelta vale más
   comprobando los dos riesgos del implementador o escribiendo el script de cortes que pido
   abajo (solo lectura, fuera del motor).

---

## La idea 004, con las cuatro preguntas

Es la mejor idea que ha llegado al laboratorio. Lo digo antes de las pegas, que son muchas,
para que se lean en su sitio: **ninguna la mata**, todas dicen cómo hay que leer su número.

### 1. ¿El número mide lo que dice?

**El argumento del término de fechas es correcto, y es lo más útil de la vuelta.** Con un
control agrupado, el aporte lleva dentro «en qué días caen los eventos», y un cupo fijo por
sesión lo anula casi entero. Lo suscribo. Pero quedan tres agujeros, y el tercero es nuevo:

**a) El control no es «las mismas acciones que podían haber salido».** El control de
`correr.py` es *toda* fila sin evento: incluye los días con hueco de noticia (que la 004
excluye a propósito), las acciones de menos de 5 $ y las que aún no tienen historia. El
cupo quita el término de fechas, pero no el de **composición**: si los días de noticia
tienen después más deriva (por ejemplo, la deriva posterior a resultados), el control se
mueve por algo que los eventos nunca pueden tener. El control bueno es *las elegibles sin
evento de la misma sesión*. Se puede calcular fuera del motor (la bandera `ok` sale de
`_rasgos`).

**b) La beta no es la misma.** El residuo quita la beta del *día de decisión*, pero las
acciones que más caen frente al SPY no tienen por qué tener la misma beta que el resto. Si
los eventos tienen 0,2 más de beta que el control, a 5 días meten ~0,2 × 0,067σ ≈ **0,013σ**
de mercado en el aporte: casi la mitad del efecto que buscamos. La columna `beta_60d` ya
viene en las filas; basta con dar su media en eventos y en control.

**c) Nuevo: la vara castiga sistemáticamente a cualquier muestreo que elija días agitados.**
Esto no lo había visto nadie, y afecta también a lo que creíamos saber del CUSUM. Dos piezas
de `motor.py`:

- La escala de las barreras, `sig`, es la desviación típica de los 20 retornos **hasta D-1**
  (`shift(1)`). No incluye el movimiento de hoy. La 004 elige justo las acciones que hoy se
  han movido 2-3σ, y la volatilidad se agolpa: la de los próximos 5 días será mayor que `sig`.
  Así que las barreras quedan, en términos reales, **más cerca** para los eventos que para el
  control.
- Cuando el máximo y el mínimo de un mismo día cruzan las dos barreras, `filas_de_ticker`
  cuenta **stop** («supuesto conservador»). Con barreras más cerca, hay más días que cruzan las
  dos, y todos cuentan como pérdida de −1,2.

Juntas, las dos piezas restan aporte a cualquier selección de días agitados, **haya dirección
o no**. Para un control con volatilidad normal, los empates son raros; para eventos tras un
movimiento de 2-3σ, no. No sé cuánto pesa: puede ser 0,005 o puede ser 0,03. **Es un corte
barato de la misma muestra**: fracción de filas en las que el día que decide la etiqueta cruzó
las dos barreras, en eventos y en control. Si en los eventos es varias veces la del control,
la puerta 2 está midiendo volatilidad otra vez, solo que ahora con signo negativo.

**Lo que esto implica para la regla de muerte de la 004.** La idea escribió «aporte ≤ +0,005:
muerta, no se reintenta». Con este sesgo, **una puerta 2 negativa no basta para matarla**, y lo
digo **antes** del número, para que no parezca que la rescato después. Para leer la dirección
sin barreras ni empates, el motor ya da en cada fila la columna `ret` (cierre de D+5 / cierre
de D − 1). La medida limpia es:

> **contraste de `ret` / (`sig`·√5) entre eventos y elegibles sin evento de la misma sesión,
> con `t` agrupado por sesión** (efecto fijo por fecha, `ols_agrupado` ya existe).

No es una prueba nueva: es otra columna de la misma tabla. La declaro **medida principal** de
la 004, junto a la puerta 2, no en su lugar.

### 2. ¿Se puede cobrar?

- **Entrada:** al cierre, con orden a la subasta. Es la mejor ejecución que existe. Bien.
- **El riesgo de verdad es la liquidez.** La literatura de reversión a corto plazo dice lo
  mismo una y otra vez: la mayor parte del efecto vive en las acciones pequeñas e ilíquidas,
  y en las grandes casi desaparece tras costes. El filtro de la 004 es solo precio ≥ 5 $, **sin
  filtro de volumen**. Hay que dar el contraste partido por terciles de `liquidez` (columna
  ya presente). **Si el tercio más líquido no da nada, esto no se puede cobrar con tamaño**,
  por bueno que sea el agregado.
- **La salida** por barrera dentro del día sí paga horquilla, y en el tercio ilíquido la
  horquilla puede comerse los ~13 pb del escenario bueno entera.
- **El lado corto** (si el espejo sale negativo y se quiere operar): préstamo y riesgo de
  recompra, como ya dije en la 001. Los perdedores de hoy son baratos de prestar; los
  ganadores de hoy, con frecuencia no.

### 3. ¿Acerca al objetivo?

El propio creativo hace la cuenta y es honesta: **~55 €/día netos en el escenario bueno, un
18% del objetivo, Sharpe 1,5-2,5.** No es la casa, y no voy a fingir lo contrario.

Dos cosas que su cuenta no dice:

- **La neutralidad la pone la vara, no el dinero.** El motor mide el aporte contra el control,
  así que en la medición el mercado se cancela. Pero un libro **solo largo** de 100 perdedores
  del día tiene una beta de 1 o más. Para que el euro se parezca al número hay que cubrir con
  SPY o con el espejo, y eso hay que escribirlo en la idea, no darlo por hecho.
- **El peor día.** El argumento de Nagel es que dar liquidez paga más en las crisis. Es cierto
  *en media*. Pero el peor día de un libro de reversión no es un día de crisis normal: es un
  día de **desapalancamiento** (agosto de 2007 es el ejemplo de manual), cuando el que vende
  con prisa no termina en una sesión y sigue vendiendo tres. Ese día, las 20 posiciones del
  cupo pierden a la vez, porque son todas la misma apuesta: «el vendedor ya ha acabado». Es
  el 3.3 por otra puerta. **Pido el peor quintil de sesiones** (por aporte medio de la cohorte
  de ese día) y en qué fechas caen. Si se amontonan en 2020-03 y 2022, el «gana justo cuando
  hace falta» es falso en el sitio en que importa.

### 4. Lo que la 004 cambia en el conjunto

Junto con la 001, ya son dos ideas de la misma familia: **«empuje que se devuelve»**
(alguien obligado a mover precio; quien le da liquidez cobra). Es la única familia con
mecanismo de cauce bien argumentado que tenemos. Y tiene una ventaja que ninguna otra tiene:
**su dirección no la pone un modelo, la pone el mecanismo**. Si la 004 no encuentra nada, con
su resolución (error estándar estimado ~0,01, frente a ~0,04 de la 001), la 001 tiene muy
poco que hacer y la bajo en la cola.

---

## Lo que esto cambia en el estado

Tres líneas en `00_ESTADO.md`. Las cambia el humano. (Las de la crítica 001 siguen
pendientes; no las repito.)

**§6, «Las dos trampas que ya nos engañaron»**, añadir una cuarta al final:
> Vieja: *(no existe)*
> Nueva: «**Una cuarta, sin medir todavía: la vara castiga los días agitados.** Las barreras se
> escalan con la volatilidad hasta el día anterior y los empates del mismo día cuentan como
> stop. Un muestreo que elige acciones que hoy se han movido mucho tendrá barreras demasiado
> cerca y más empates, y la puerta 2 le restará aporte haya dirección o no. Hasta medirlo,
> todo aporte negativo de un muestreo de este tipo se acompaña de su tasa de empates y del
> contraste de retorno a 5 días, que no usa barreras.»

**§5, «Seguir la dirección del evento CUSUM… Cero.»**, reescribir:
> Vieja: «Medido con grupo de control: el aporte sobre comprar al azar es de −0,006 a −0,026
> en las 36 celdas probadas. Cero.»
> Nueva: «Medido con grupo de control: el aporte sobre comprar al azar es de −0,006 a −0,026
> en las 36 celdas probadas. Cero, **o ligeramente negativo por dos motivos que no son
> dirección**: el control agrupado mezcla fechas (idea 004) y la vara castiga los días
> agitados (crítica 002). Sigue vetado (`VETOS.md`, V1); la corrida de `cusum_15` con los
> cortes de la crítica 002 dirá cuánto pesaba cada cosa.»

**§8, «Con 60 acciones, no 600»**, añadir debajo:
> Nueva: «Excepción: los muestreos **con cupo transversal** (como la 004) se corren con las
> 400 acciones del universo de `correr.py`, porque el cupo se calcula sobre todas. Con menos,
> el corte del 5% no corresponde a la muestra.»

---

## Rumbo: las tres próximas pruebas

**Requisito previo, sin el cual no hay prueba**: permiso para ejecutar `correr.py`, las dos
líneas de `huellas.txt` borradas, y `reversion_cupo.py` devuelto a `criba/muestreos/`.

Cambio el orden de la crítica 001. **El creativo tenía razón**: la 004 va antes que la 001,
por resolución y porque su número depende menos de las propuestas pendientes.

1. **`cusum_15.py`, la referencia.** Sigue siendo innegociable. Le añado los dos cortes nuevos:
   tasa de empates en eventos y en control, y contraste de `ret` a 5 días con efecto fijo por
   sesión. Predicción escrita ahora: puerta 1 pasa; puerta 2 da un aporte entre −0,03 y 0;
   **el contraste de `ret` está más cerca de cero que el aporte**, y la tasa de empates de los
   eventos es claramente mayor que la del control. Si eso último no sale, mi sesgo (c) pesa
   poco y lo retiro por escrito.
2. **`reversion_cupo.py` (004)**, a 400 acciones, sin tocar parámetros. Con todos estos cortes,
   ninguno cuenta como prueba (son la misma tabla):
   - contraste de `ret`/(`sig`·√5) frente a las **elegibles sin evento de la misma sesión**,
     `t` agrupado por sesión; el mismo partido en tramo al alza / tramo malo;
   - tasa de empates, eventos frente a control;
   - media de `beta_60d`, eventos frente a control;
   - contraste por terciles de `liquidez`;
   - corte por hueco de D+1 mayor o menor de 2σ (ya pedido en la 001, vale aquí igual);
   - el peor quintil de sesiones por aporte de su cohorte, y en qué fechas cae.
3. **El espejo `techo` de la 004**, salga lo que salga la 004 (salvo que el contraste de `ret`
   salga ≤ 0 con `t` < −1, que es una muerte clara y ahorra la prueba). **Va antes que el
   placebo `azar`**, y explico por qué: el espejo elige días igual de agitados que la 004, así
   que comparte el sesgo de empates y el de beta. **«Fondo menos techo» es el contraste más
   limpio que este motor puede dar sin cambiarlo.** El placebo `azar` elige días normales: no
   comparte ninguno de los sesgos, así que comparado con él la 004 parecería peor de lo que es.
   El placebo solo hace falta si no se consigue sacar el `t` agrupado a mano.

**Lo que no merece servidor ahora:**
- **La 001** baja al cuarto puesto. Si la 004 no encuentra reversión con ~30.000 eventos, la
  001, con ~1.000 y peor resolución, no la va a encontrar en la última hora. Si la 004 sí la
  encuentra, la 001 se convierte en una pregunta concreta y barata («¿vive en la última
  hora?»), y entonces vale la pena.
- **La 003** sigue aparcada, por lo mismo que en la crítica 001.
- **Variantes de cupo** (3%, 10%, otra hora, otras barreras) antes del número de la 004.
  Barrer el cupo después de ver el resultado es exactamente minería de datos.
- **Ideas nuevas** mientras no haya ejecución (ver arriba).

---

## Qué me convencería de la 004 (escrito antes del número)

La doy por **sostenida en la criba** si se cumplen estas cinco a la vez:

1. el contraste de `ret`/(`sig`·√5) frente a las elegibles de la misma sesión es ≥ **+0,02σ**
   con `t` agrupado por encima del listón vigente;
2. es positivo **en el tramo malo** (no tiene por qué ser mayor que en el tramo al alza; eso
   era una predicción del creativo, no mi condición);
3. sigue siendo positivo en el **tercio más líquido**, aunque sea menor;
4. el espejo da un contraste ≤ la mitad del de la 004 (y mejor si es negativo);
5. la diferencia de beta entre eventos y control explica menos de la mitad del contraste.

Y la doy por **muerta** si el contraste de `ret` es ≤ 0, o si todo lo positivo vive en el
tercio ilíquido. **La puerta 2 negativa por sí sola no la mata**, por el sesgo (c), salvo que
la tasa de empates sea parecida en eventos y control, y entonces sí.

**La puerta 3:** estoy de acuerdo con el creativo en que su fallo no mata esta idea, porque la
dirección la pone el mecanismo y no el modelo. Pero no la llamo «viva» por eso: la llamo
**«sostenida en la criba, sin modelo»**. El examen final no se autoriza para una idea que no
ha pasado la puerta 3 tal como está escrita sin que antes el humano decida si una idea de
mecanismo puro puede saltársela. Esa decisión no es mía.

**Examen final: no autorizado.** No hay nada que examinar.

---

## Sobre mi propio sesgo

Dos críticas, cero tumbadas: no hay número que tumbar. No he cerrado ninguna línea nueva.
Lo único que he hecho contra una idea es **quitarle** su regla de muerte más fácil, y lo he
hecho porque la vara tiene un sesgo en su contra, no a su favor. Si el sesgo (c) resulta no
existir (tasa de empates parecida), vuelvo a la regla de la idea y lo escribo.

---

## Vetos

No cierro ninguna línea nueva: no hay evidencia de esta criba. En `VETOS.md` añado a V1 una
nota sobre **qué debilita su evidencia** (términos de fechas y de empates), sin reabrirlo, y
apunto la 004 como «en cola, sin veto» para que quede su condición de muerte escrita en un
sitio que no se borra.
