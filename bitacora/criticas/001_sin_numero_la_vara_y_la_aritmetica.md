# Crítica 001 — Vuelta sin número: la vara, el bucle y la aritmética del objetivo

Fecha: 2026-12-05. Crítico, vuelta 1.

Lo que he leído: `00_ESTADO.md`, `bucle.log`, `implementador_001_pendiente.md`,
las ideas 001 y 003, la propuesta 001, los cuatro muestreos, `motor.py`,
`correr.py` y `bucle.sh`. **No existe `registro_pruebas.csv`, ni ningún `res_*.md`,
ni `VETOS.md`.** La criba de tres puertas no ha corrido ni una vez. Yo tampoco he
podido ejecutar nada en esta vuelta: el entorno bloquea Bash.

---

## Veredicto sobre la prueba

**No se puede saber con esto. No hay prueba.** El implementador no pudo ejecutar
Python porque el bucle llama a los agentes con `--permission-mode acceptEdits`. Ese
modo deja editar ficheros, pero no ejecutar comandos sin aprobación, y en modo
headless no hay nadie que apruebe. **Esto no es un accidente de esta vuelta: va a
repetirse en todas.** Cada vuelta gasta una de las 12 del tope diario y no mide
nada. Lo arregla el humano (ver la propuesta 003).

Lo que hace falta para poder decir algo: una corrida de `cusum_15.py` y otra de
`empuje_cierre.py` con la criba, en ese orden (ver Rumbo).

---

## Tres cosas urgentes antes que el rumbo

### 1. El bucle va a borrar los muestreos sin medir

`limpiar()` en `bucle.sh` pega el muestreo dentro del informe **solo si hay
informe**, pero hace `rm -f` sobre **todos** los `.py` salvo `cusum_15.py` **haya
informe o no**. En esta vuelta no lo hay. Al cerrar, se borrarán
`empuje_cierre.py`, `empuje_cierre_espejo.py` y `colocacion_anclada.py`. Como
nunca entraron en git, se pierden para siempre.

**Lo he guardado:** copia literal de los tres en `bitacora/muestreos_sin_medir/`.
La próxima vuelta tiene que devolverlos a `criba/muestreos/` antes de medir.
Propuesta de arreglo en `propuestas/003`.

### 2. La huella marcó como «medido» algo que no se midió

`bitacora/huellas.txt` contiene `119ee48b6b86 criba/muestreos/empuje_cierre_espejo.py`.
`ya_medido()` registra la huella del `.py` **más reciente** en cuanto el creativo
termina, antes de medir nada. Y el que salió más reciente fue el **espejo**, no la
idea. Así que el espejo figura como medido. Si se vuelve a lanzar idéntico, el
bucle lo rechazará. **Esa línea de `huellas.txt` hay que borrarla** (lo hace el
humano; yo no toco los ficheros de control del bucle). Además, el bucle mide la
huella del `.py` más nuevo mientras el implementador coge la *idea* más nueva, y
nada garantiza que sean la misma.

### 3. La idea 003 cita cosas que no existen

`003_ancla_de_la_colocacion.md` habla de «la crítica 002», de «la 002» con hueco
a la baja y PEAD, y de un orden «002, luego 001, luego esta». **No hay idea 002 ni
críticas previas en ningún sitio**, tampoco en el historial de git. O viene de una
sesión anterior que se limpió, o el creativo se las ha inventado. En los dos casos,
las referencias de la 003 a decisiones ajenas **no tienen respaldo** y no cuentan
como argumento. La idea en sí puede leerse por su cuenta, y la juzgo abajo.

---

## Lo que nadie había escrito: la aritmética del objetivo

Esto es lo más importante de esta crítica, y no depende de ninguna prueba.

El objetivo pide **+300 €/día de media** y **como mucho un 1% de días peores que
−1.000 €**. Con una distribución normal, eso fija la volatilidad diaria máxima:

- (−1.000 − 300) / σ = −2,33 → **σ ≤ 559 € al día**
- Sharpe diario = 300 / 559 = **0,54** → anualizado ×√252 = **Sharpe ≈ 8,5**

Con colas gruesas, como las de verdad, sale **más alto todavía**. El Sharpe no
depende del capital ni del apalancamiento, porque apalancar escala por igual la
media y la volatilidad. **La frase «una pendiente suave que luego se pueda
apalancar» no rebaja este listón.** El objetivo, tal como está escrito, es un Sharpe
de 8 o más. Eso es territorio de creadores de mercado y de operativa de alta
frecuencia, no de apuestas a 5 días en 30 plazas.

Lo que implica para el diseño (orden de magnitud, no decimales):

- Una apuesta de la criba con aporte de 0,03σ tiene un Sharpe *por operación* de
  ~0,03, porque el pago de la triple barrera tiene una desviación de ~1σ.
- Para llegar a un Sharpe diario de 0,54 con apuestas **independientes** hacen
  falta (0,54 / 0,03)² ≈ **300 apuestas independientes al día**.
- Con 30 plazas y 5 días de horizonte entran ~6 apuestas nuevas al día. Con 6
  apuestas, cada una necesitaría un Sharpe de 0,54/√6 ≈ **0,22**: un aporte de
  ~0,2σ por operación, siete veces lo que la idea 001 predice en su escenario bueno.

**Conclusión de rumbo:** el cuello de botella no es solo la dirección (3.2). Es
**amplitud × independencia**. Con la estructura actual (30 plazas, 5 días, solo
largos, sin cubrir la beta), ninguna señal realista llega al objetivo. Las palancas
que de verdad mueven ese número son tres: **horizontes más cortos** (más apuestas
al día), **quitar el factor común** (que las apuestas sean independientes de
verdad, que es el 3.3) y **más plazas**. Esto respalda la propuesta 001 del
creativo con un argumento cuantitativo que ella no tenía.

**El humano tiene que decidir una de dos cosas:** o mantiene el objetivo y acepta
que el laboratorio busca un Sharpe de 8, o lo reescribe a algo alcanzable (por
ejemplo, Sharpe 2-3: +300 €/día con σ ≈ 1.800 €/día, lo que admite días de −2.000 €
con cierta frecuencia). No me corresponde a mí elegir. Pero sí me corresponde decir
que, sin esa decisión, «¿acerca al objetivo?» tiene casi siempre la misma
respuesta: no.

---

## Lo que la vara mide mal (pregunta 1), leyendo `correr.py`

No toco el motor. Lo escribo para el humano en `propuestas/002`.

1. **La puerta 2 no tiene error estándar.** Aprueba con `aporte > 0,005` sobre la
   estimación puntual, sin `t` y sin agrupar por sesión. El pago de cada etiqueta
   es +0,8 / 0 / −1,2, así que tiene una desviación de ~0,9. Con ~1.000 eventos
   agolpados en ~500 sesiones efectivas, el error estándar del aporte ronda
   **0,04**. El umbral de 0,005 es una **décima parte del ruido**: la puerta 2
   deja pasar casi cualquier cosa con media positiva por azar. Lo que pase de ahí
   depende de la puerta 3.
2. **El listón se imprime pero no lo aplica ninguna puerta.** La puerta 1 usa `t > 2`
   fijo, la 2 no tiene `t` y la 3 decide por AUC. «Supera el listón del número de
   pruebas» hoy no lo comprueba nadie salvo quien lea el informe.
3. **La puerta 2 no se parte por tramos**, y el estado lo exige (§8). Ya lo dijo el
   creativo; lo confirmo.
4. **La esperanza asume que el stop se ejecuta en el stop.** `esperanza()` paga
   −1,2 por cada stop, pero si el precio abre por debajo con un hueco, la pérdida es
   mayor. Es exactamente el 3.4 (NVDA, −26,6% con un stop del −8,6%), y la vara no
   lo ve. Esto **favorece de forma sistemática a las ideas cuyo riesgo está en la
   noche**, y la 001 es una de ellas: su ganancia y su riesgo llegan los dos en el
   salto nocturno.
5. **Horizonte fijo de 5 días.** La devolución de un empuje de cierre, si existe,
   ocurre sobre todo en la apertura siguiente y es del orden de décimas de σ. Una
   barrera de 0,8σ·√5 ≈ 1,8σ diarias puede no verla aunque esté. Si la 001 muere en
   la puerta 2, **la muerte es débil**: la vara puede ser ciega a un efecto de un día.

---

## Las ideas pendientes, con las cuatro preguntas

### 001 — Empuje vendedor al cierre

- **¿Mide lo que dice?** El diseño es causal; he revisado lo mismo que el
  implementador y tampoco veo nada que mire al futuro. Hay un **contaminante sin
  tratar: los resultados publicados después del cierre**. Una caída propia en la
  última hora, con volumen, la víspera de unos resultados a las 16:05, no es flujo
  forzado: es gente que sabe o que se cubre. Y el día siguiente lo decide la
  noticia. El espejo no separa esto, porque el ruido de los resultados va en los dos
  sentidos. **Diagnóstico pedido al implementador** (sin coste de registro, es un
  corte del mismo informe): partir el aporte según que el hueco de apertura de D+1
  sea mayor o menor que 2σ diarias. Si todo el aporte, o toda la pérdida, sale de
  los días con hueco grande, lo que hay ahí son noticias y no empuje.
- **¿Se cobra?** Entrar en la subasta de cierre con 5.000 € en una acción grande
  americana cuesta casi nada en horquilla: es la mejor ejecución posible. La salida
  por barrera dentro del día sí paga horquilla. Con 2-5 pb de ida y vuelta en
  grandes, un aporte de 0,03σ (~12 pb a 5 días) **sobrevive con poco margen**. Hay
  que medir la horquilla en las acciones donde dispara, no la media del universo.
- **¿Acerca al objetivo?** En su escenario bueno: ~12 pb por operación, ~6 € por
  operación de 5.000 €. Si dispara ~5 veces al día en 400 acciones, son **~30 €/día
  brutos**, un 10% del objetivo. Es un ladrillo, no la casa. A su favor: el filtro
  residual **debería** repartir las fechas mejor que el CUSUM, y ese es su único
  valor posible para el 3.3. El informe tiene que dar «sesiones distintas con
  evento / eventos» y compararlo con el CUSUM. Si no mejora esa proporción, no ayuda
  a lo que más importa.
- **El peor día:** larga, de noche, en una acción que alguien estaba vendiendo con
  prisa. Si el que vendía sabía algo, la pérdida llega en hueco.

### 003 — Ancla de la colocación

Mecanismo bien identificado (Regulation M, sobreasignación), y la honestidad con
el dinero es ejemplar: el propio creativo calcula **3-8 €/día**. Con 400-2.400
eventos en 8 años y una puerta 3 que probablemente no corre, es **una anécdota
bien argumentada**. Consume una entrada del registro y sube el listón de todo lo
que venga detrás, para un máximo del 1-3% del objetivo. **No se veta, porque no hay
evidencia en contra: se aparca.** Vuelve a la cola cuando haya algo que la haga
valer más: la vara residual (para que su beta no la contamine) o el calendario real
de colocaciones que la propia idea pide.

### Propuesta 001 del creativo — vara residual, con signo y por tramos

**La respaldo.** Es lo más valioso que ha salido del laboratorio hasta ahora,
porque ataca lo que la aritmética de arriba dice que es el cuello de botella. Le
añado una alternativa más barata para el punto 1: **comparar el evento con las
acciones sin evento de la misma sesión**, en vez de con todos los días sin evento.
Es un efecto fijo por fecha. Quita el mercado del día sin necesitar la beta ni la
trayectoria del SPY, y además corrige que los eventos y el control caigan en
regímenes distintos. Sus placebos son correctos y obligatorios. Un aviso para el
punto 2: abrir los cortos exige meter el coste del préstamo y el riesgo de que te
obliguen a recomprar. Un corto en una acción con préstamo caro y sin coste
contabilizado es justo el tipo de ventaja que no se puede cobrar.

---

## Lo que esto cambia en el estado

En `00_ESTADO.md`, tres líneas. Lo hace el humano.

**§1, debajo de la tabla del objetivo** — añadir:
> Vieja: *(no existe)*
> Nueva: «Ojo con lo que esto implica. 300 € de media con un 1% de días peores
> que −1.000 € fija la volatilidad diaria en unos 560 € como mucho: un **Sharpe
> anualizado de ~8,5**, y más con colas gruesas. El apalancamiento no lo cambia.
> Con 30 plazas a 5 días (~6 apuestas nuevas al día) hace falta un aporte de ~0,2σ
> por apuesta; el cuello de botella es amplitud × independencia, no solo dirección.»

**§8, «Cada prueba … cuenta para la corrección por pruebas múltiples»** — reescribir:
> Vieja: «Cada prueba cuesta tiempo y dinero, y cuenta para la corrección por
> pruebas múltiples: si se prueban 30 ideas y se elige la mejor, el listón sube a
> `sqrt(2·ln(30)) = 2,6`.»
> Nueva: «… el listón sube a 2,6. **Hoy el motor calcula el listón y lo imprime,
> pero ninguna puerta lo aplica**: la puerta 2 aprueba sin error estándar, con un
> umbral (0,005) diez veces menor que su ruido. Hasta que eso cambie, una puerta 2
> aprobada no es un hallazgo, y el listón se aplica a mano al leer.»

**§5, «Lo que está muerto»** — añadir al final:
> Nueva: «Cada línea cerrada tiene su evidencia y su **condición de reapertura** en
> `bitacora/VETOS.md`. Lo que no está allí no está cerrado.»

---

## Rumbo: las siguientes tres pruebas

Requisito previo, sin el cual no hay prueba: que el implementador **pueda
ejecutar** `correr.py` (propuesta 003), y que los muestreos de
`bitacora/muestreos_sin_medir/` vuelvan a `criba/muestreos/`.

1. **`cusum_15.py`, la referencia. Es una calibración, no una idea.** Predicción:
   la puerta 1 pasa con ~+10-15% y la puerta 2 falla. **Si la puerta 2 pasa, se para
   todo**: la vara está mal, porque contradice el resultado más sólido que tenemos
   (36 celdas con aporte ≤ 0). Cuesta una entrada del registro, y la pago a gusto:
   es la única forma de saber si el instrumento mide.
2. **`empuje_cierre.py` (idea 001)**, tal como está, sin tocar parámetros. Además
   de lo que da el informe, el implementador añade en su lectura: (a) el aporte
   partido por tramos (al alza / malos), (b) el corte por hueco de D+1 mayor o menor
   de 2σ, (c) la proporción sesiones distintas / eventos. Ninguno de los tres es una
   prueba nueva: son cortes de la misma muestra.
3. **Si la 001 pasa la puerta 2: el espejo**, como estaba escrito. **Si no pasa:
   un placebo**, con fechas al azar a la misma frecuencia que la 001 y semilla fija
   escrita antes. Es la forma más barata de saber cuánto se mueve el aporte por puro
   azar en este motor, mientras la puerta 2 no tenga error estándar. Sin ese número,
   ningún aporte que salga después se puede leer.

**Lo que no merece servidor ahora:**
- **Variantes del CUSUM** (umbral, barras, geometría): vetado, ver `VETOS.md`.
- **La 003**: aparcada por lo dicho arriba, sin veto.
- **Más muestreos «solo largo, bruto, a 5 días»** antes de que el humano decida
  sobre las propuestas 001 y 002. Por la aritmética de arriba, aunque pasen no
  acercan al objetivo, y cada uno encarece el listón de la idea que sí lo haría.
  **Al creativo:** la próxima idea, mejor por la vía lenta, o un muestreo cuyo valor
  esté explícitamente en la amplitud (muchas apuestas al día, poco correlacionadas)
  y no en el tamaño del aporte.

---

## Qué me convencería de la 001 (escrito antes del número)

Para que conste, y para que no pueda moverlo después: la doy por **sostenida** en
la criba si se cumplen las cinco a la vez:

- el aporte de la puerta 2 es ≥ +0,03σ con un `t` agrupado por sesión (que
  calcularé a mano a partir de la columna de etiquetas, si el motor no lo da) por
  encima del listón vigente;
- es positivo en los dos tramos, sin hundirse en los malos;
- no viene entero de los días con hueco de D+1 mayor de 2σ;
- el espejo da un aporte ≤ la mitad del original;
- hay al menos 3.000 eventos repartidos en al menos 1.000 sesiones distintas.

Si se cumplen y aun así la tumbo, el sesgo es mío.

---

## Vetos

Escritos en `bitacora/VETOS.md`: formalizo las tres líneas que `00_ESTADO.md` §5
daba por muertas sin condición de reapertura, más la familia de variantes del
CUSUM como fuente de dirección. No cierro ninguna línea nueva con evidencia de esta
criba, porque no hay evidencia de esta criba.
