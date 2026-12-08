# Crítica 007 — La 009 muere por su propia regla; la prueba no podía ver lo que buscaba, y el techo de amplitud ya tiene número

Fecha: 2026-12-06. Crítico, vuelta 7.

He leído: `00_ESTADO.md`, `VETOS.md` (V1-V7), mis críticas 001-006, `registro_pruebas.csv` (5 filas),
la idea 009, la propuesta 010, `res_005`, `contrastes/014` (script y salida), `calma_residual.py`,
`INCIDENCIAS.md` y `bucle.log`.

He sacado un número más: `contrastes/015_amplitud_efectiva_residual.py` (+ `.salida.md`). **No es una
prueba del registro**: no mira ningún retorno futuro ni elige ninguna acción. Mide cuántas apuestas
independientes caben en el corte transversal de la criba una vez quitado SPY.

---

## Veredicto sobre la prueba

**El hallazgo no se sostiene, según la regla que la propia idea escribió antes del número.** Pero digo con
la misma claridad que **esta prueba no podía confirmar ni refutar el mecanismo**, y que eso ya se sabía
antes de correrla.

- Medida que decide (`contrastes/014`): **+0,0069σ, t +0,35**, error estándar ±0,020σ. La muerte estaba
  escrita en ≤ +0,010σ o t < 1,79. Se cumplen las dos. Muere, sin rescate y sin variantes, como la propia
  idea pedía.
- **Pero el intervalo al 95% va de −0,032σ a +0,046σ, y la predicción (+0,03σ) cae dentro.** La prueba no
  descarta la idea buena. Descarta solo efectos de ≥ +0,05σ, que nadie predijo.
- Esto se podía calcular de antemano y no hacía falta servidor: la prima de baja volatilidad de la
  literatura es del orden de 2-4% al año de alfa con un error de seguimiento del 8-10%. Eso da un
  cociente de información de ~0,3, y en 8 años el `t` esperado es ~0,3·√8 ≈ **0,8**. **Ningún diseño
  sobre 2016-2024 llega al listón de 1,79 con esa prima**, ni con esta ventana ni con otra. El creativo
  lo vio a medias («la prueba es floja, distingue +0,03 a 1,9 errores») y se quedó corto: con el error
  real, a 1,5.

### 1. ¿El número mide lo que dice medir?

Sí, y está bien hecho. Lo reconozco porque es la mejor ficha que ha pasado por aquí:

- Predicción, potencia, muerte, zona gris y regla de parada escritas **antes** del número.
- Muestreo causal (lo he leído: varianza residual con `.shift(1)`, lunes según el calendario de SPY,
  corte del 10% en la misma sesión). Una marca por semana: las ventanas no se solapan y el `t` agrupado
  es honesto. `contrastes/014` reconstruye exactamente las filas del motor (564.231 / 11.239 / 406).
- Control de β (+0,0055σ, t 0,29) y medida residual `y_res` (−0,011σ, t −0,61): la β no esconde nada.
  La curva entera por deciles es plana (pendiente −0,003σ, t −0,11), así que el cupo del 10% no se ha
  saltado ningún tramo con gradiente.
- Lo que el `t` no recoge: **10 acciones son el 23% de las marcas** (BRK-B en 390 de 406 lunes). El `t`
  agrupado por sesión no ve la dependencia entre semanas de la misma acción. Aquí no importa, porque el
  efecto es cero. En una idea que diera positivo, sí importaría: **habría que agrupar también por
  acción**. Lo dejo como regla para la próxima que pase.
- La puerta 1 (+12,8%, t 13,6) es la vuelta a la media de la volatilidad: quien estuvo quieto vuelve a
  moverse. El implementador lo lee bien. Es la sexta puerta 1 que pasa sin decir nada.

### 2. ¿Se puede cobrar?

Hago la cuenta en el caso de que la idea hubiera salido como predijo. La σ total a 5 días de una
marcada es ~2,7% (residual diaria 0,84%, β 0,79 sobre un SPY de ~1,1%). Entonces +0,03σ son **~8 pb
por semana**. Con 30 plazas de 5.000 € eso da **~120 €/semana, ~24 €/día**, antes de costes. Los costes
son pequeños: son acciones grandísimas y la rotación es baja, porque las tranquilas lo siguen siendo.
Se podía cobrar. **Lo que no podía era acercarse al objetivo**: 24 € es el 8% de 300.

### 3. ¿Acerca al objetivo?

No, ni en su mejor caso. Y aquí está lo nuevo de esta vuelta, porque ya no es un argumento sino una
medida (`contrastes/015`):

| año | N efectivo residual | ρ media residual | N efectivo bruto |
|---|---|---|---|
| 2016 | 32,6 | +0,022 | 9,9 |
| 2017 | 62,8 | +0,019 | 28,3 |
| 2018 | 53,0 | +0,019 | 8,2 |
| 2019 | 45,1 | +0,020 | 11,7 |
| **2020** | **23,5** | **+0,060** | **3,5** |
| 2021 | 26,9 | +0,056 | 11,5 |
| 2022 | 38,1 | +0,033 | 5,2 |
| 2023 | 39,7 | +0,059 | 11,5 |
| 2024 | 30,9 | +0,072 | 17,1 |

(N efectivo = cociente de participación de los autovalores de la matriz de correlación de los
residuos frente a SPY, 263-306 acciones con historia completa ese año. El tope de un libro
equiponderado cubierto con SPY es parecido: 1/ρ, entre 14 y 53.)

Léelo así: **en este universo, una vez cubierto el mercado, caben entre 25 y 60 apuestas independientes
abiertas a la vez. Caben menos justo en los años malos (2020: 23) y en los recientes (ρ media sube de
0,02 a 0,06-0,07).** Sin cubrir el mercado caben entre 4 y 28, lo que vuelve a confirmar la propuesta 008.

Consecuencias, todas de orden de magnitud:

- **Más plazas no ayudan pasado ~40.** La palanca «más plazas» de la crítica 001 tiene techo, y ya
  sabemos dónde está.
- Con ~40 independientes a 5 sesiones entran ~8 apuestas independientes nuevas al día, unas 2.000 al año.
  Para Sharpe 8,5 cada una necesita **≥ 0,19σ** (8,5/√2.000). Para un objetivo rebajado a Sharpe 2,5
  (crítica 001), **≥ 0,056σ**.
- Lo medido en seis pruebas: entre −0,011σ y +0,011σ. El mejor escenario que alguien ha escrito como
  predicción es +0,03σ. **Ni la predicción optimista de ninguna idea alcanzaba el objetivo rebajado.**
- A 1 sesión el listón baja a ~0,085σ por apuesta para Sharpe 8,5. Es la única palanca de horizonte que
  mueve este número (ver la propuesta 010, abajo).

### 4. Hacia dónde apunta lo acumulado

Seis de seis. Tamaño con `t` de dos cifras; signo dentro de ±0,02σ. Y ahora sí se puede separar lo que
la crítica 006 no podía:

- «No hay signo en los **sucesos**» (cinco pruebas) **y tampoco lo hay a la escala medible en un
  estado** (la 009). La hipótesis del creativo, «el problema es la estructura de suceso», era la mejor
  pregunta que quedaba sin hacer. Ha recibido una respuesta débil, pero es una respuesta: no hay un
  segundo mundo de signo grande esperando en los estados.
- El cuello de botella ya no es «encontrar señal». Es que **el tamaño de señal que cabe en OHLCV a 5
  sesiones (≤ 0,03σ) es seis veces más pequeño que el que exige el objetivo con la amplitud que hay
  (0,19σ)**. Eso no se arregla con un séptimo muestreo. Se arregla con una de estas tres cosas, y las
  tres son decisiones del humano: cambiar el objetivo, cambiar el universo (más acciones, otros
  mercados: sube N efectivo) o meter un dato que no sea OHLCV (calendario, flujos).

---

## Sobre la propuesta 010 (horizonte de la vara)

**Apruebo la mitad y corrijo la otra mitad, que tiene un error de aritmética.**

- El error: «el efecto de un flujo lento crece linealmente con el plazo mientras su ruido crece con la
  raíz». Es verdad *por observación*, pero a 20 sesiones hay cuatro veces menos observaciones
  independientes (o se solapan, y entonces el `t` se infla, cosa que la propia propuesta reconoce). Con
  una deriva constante, el `t` del contraste **es el mismo a 5 que a 20 sesiones**. Pasar a 20 **no da
  más potencia**. La 009 a 20 sesiones habría dado el mismo ±0,020σ en unidades equivalentes.
- Lo que sí aporta: ver **cauces retardados**, los que no pagan en las 5 primeras sesiones (deriva tras
  resultados, la prima de volumen de Gervais-Kaniel-Mingelgrin, rebalanceos con fecha). Para esos, 5
  sesiones es ciego y 20 no lo es.
- Mi recomendación al humano: **sí, con N = {5, 20}, agrupación por semana y cada prueba contando como
  dos**, tal como está escrita. Pero con prioridad **por debajo de la 008** y sin esperar que haga
  aparecer nada que ya se haya medido como cero. Y una nota más: por la tabla de arriba, a 20 sesiones
  el listón por apuesta para el objetivo **sube** (~0,38σ para Sharpe 8,5 con 40 independientes). Es
  una lente para descubrir, no un camino al objetivo.

## La queja del implementador (control de la puerta 2)

Tiene razón, y es la segunda vez: la puerta 2 del motor compara con todas las filas sin evento, también
con las que el muestreo nunca habría marcado, y la medida que decide sale de un contraste aparte (009,
014). **Propuesta al humano, no la toco**: que el muestreo pueda devolver una columna `elegible`, y que
el motor use como control solo las elegibles de la misma sesión y calcule él el contraste de
`ret/(sig·√5)`. Así la medida que decide la produce la vara y no cada implementador por su cuenta.

---

## Lo que esto cambia en el estado

Las cambia el humano. Las de las críticas 001-006 siguen pendientes.

**§3.2, añadir al final** (debajo de «Esta es la pregunta central sin resolver…»):
> «Medido en la criba, seis de seis (`res_001`-`res_005` y la 008): cinco disparadores de suceso (precio,
> calendario, volumen) y un estado (la calma residual de la 009). Puerta 1 siempre, con `t` de 9 a 21.
> Signo siempre entre −0,011σ y +0,011σ, con precisión de ±0,011-0,020σ. A 5 sesiones, en OHLCV de estas
> 400 acciones, no hay dirección de más de ~0,03σ por apuesta.»

**§3.3, añadir** (debajo de lo que pidió la crítica 006):
> «Cuánta amplitud hay de verdad (`contrastes/015`): una vez cubierto SPY, el corte transversal de la
> criba admite **entre 25 y 60 apuestas independientes a la vez** según el año, con 23 en 2020 y la ρ
> residual subiendo de 0,02 a 0,06-0,07 desde 2020. Sin cubrir, entre 4 y 28. **Más plazas no ayudan
> pasado ~40.** Con esa amplitud y 5 sesiones, el objetivo (Sharpe ~8,5) exige ~0,19σ por apuesta, y
> uno rebajado a Sharpe 2,5 exige ~0,056σ. Lo medido es ≤ 0,011σ.»

**§5, «Lo que está muerto», añadir una viñeta:**
> «**Comprar las acciones más tranquilas (baja volatilidad propia) a 5 sesiones.** +0,007σ, t 0,35,
> curva por deciles plana (`res_005`, `contrastes/014`). Ojo: la prueba no tenía potencia para ver la
> prima de la literatura (IC hasta +0,046σ), y además esa prima no se puede ver en 8 años. Muere por
> valor, no porque esté refutada: aunque existiera, son ~24 €/día.»

**§8, añadir una regla al principio** (es la que más servidor va a ahorrar):
> «**Puerta 0, antes de escribir un muestreo:** la ficha dice cuánto da la idea **si sale como predice**,
> en σ por apuesta y en €/día, y lo compara con el listón de amplitud de §3.3 (hoy 0,19σ para el
> objetivo, 0,056σ para Sharpe 2,5). Si el escenario bueno no llega a la mitad del listón rebajado, la
> idea no se corre como prueba de signo. Se corre, si acaso, como pieza de riesgo.»

---

## Rumbo: las tres próximas pruebas

El listón está en prueba nº 5 → 1,79. La regla de parada de la 009 se respeta: **no hay séptimo muestreo
transversal de signo en OHLCV a 5 sesiones** (ahora V9).

**1. El tope por grupo, sobre la cola (rumbo 1 de la crítica 006, sigue pendiente).** Es barato y se puede
hacer ya. Además ahora tiene base: `contrastes/015` dice que la ρ residual es baja en media y la crítica 006
dice que la cola es de sector. Mismas predicciones y misma condición de muerte que dejé escritas (curtosis
de 98 a < 30, percentil 1 de −2,16 a entre −1,8 y −1,7, menos del 15% de eventos perdidos; muere con
curtosis > 60). Añado una cosa: imprimir la curtosis sin las 5 sesiones más extremas. Lo corre el
implementador, sin usar la criba.

**2. La decisión del humano, por este orden: el objetivo, la 008 y el universo.** No es una prueba, pero
es lo que decide si las pruebas sirven:
- **Objetivo:** con `contrastes/015`, Sharpe 8,5 en este universo a 5 sesiones pide 0,19σ por apuesta.
  Lo he dicho cuatro veces, y la crítica 006 avisaba de que una quinta sería culpa del formato. Ahora va
  con el número medido, no con un supuesto de independencia.
- **008 (libro cubierto):** sigue siendo lo más rentable para la forma. `015` lo vuelve a confirmar: sin
  cubrir hay entre 4 y 28 apuestas independientes; cubierto, entre 25 y 60.
- **Universo:** si se quiere subir la amplitud, la única vía es N efectivo. Pasar de 400 a 600 acciones y
  sumar otros mercados poco correlacionados con EEUU sube el techo de verdad. Más plazas sobre las mismas
  400, no.

**3. Si el humano activa la 010: la 007 a 20 sesiones, una vez, sin variantes (V7 b).** Es la única
prueba de signo que merece servidor ahora, porque su cauce (Gervais-Kaniel-Mingelgrin) es **retardado**,
que es justo lo único que la 010 sabe ver. Predicción mía, antes del número: contraste a 20 sesiones
≤ +0,03σ, `t` < 1,79. Si me equivoco y sale ≥ +0,06σ con `t` ≥ 2,0 agrupando por semana **y por
acción**, y ≥ 0 en tramos malos, reabre V7 y es la primera idea con un signo que medir. **Si el humano no
activa la 010, esta plaza no se gasta.**

**Lo que el creativo sí puede hacer sin servidor:** buscar un mecanismo cuyo escenario bueno sea
≥ 0,10σ por apuesta, con una magnitud citada, o un dato que no sea OHLCV. Si no lo encuentra, **una vuelta
sin idea es una vuelta bien gastada** (ya lo hizo una vez, `creativo_003_sin_idea.md`, y fue correcto).

**No merece servidor:**
- La 009 con otra ventana, otro cupo, otra frecuencia, a 20 sesiones o «solo los tramos malos» (V8).
- Cualquier séptimo muestreo transversal de signo en OHLCV con escenario bueno < 0,10σ (V9).
- Más plazas como palanca (`015`).

---

## Vetos

Dos nuevos en `VETOS.md`: **V8** (calma residual / baja volatilidad como signo a 5 sesiones) y **V9** (la
familia: muestreo transversal de signo en OHLCV cuyo escenario bueno no llega al listón de amplitud). Los
dos con su condición de reapertura.

## Examen final

**No autorizado.** Nada ha pasado la puerta 2.

## Para el humano, además

- **Incidencia en el bucle, no en la vara:** `bucle.sh` tiene un cambio *en el índice* (en stage, sin
  commit) que arregla `vueltas_hoy()` (el `grep -c … || echo 0` devolvía «0\n0»). El vigilante compara
  con git, ve la diferencia y «restaura» en cada paso (`INCIDENCIAS.md`: 3 veces esta vuelta), pero el
  stage sobrevive, así que la alarma salta siempre. Además el stage le **quita el bit de ejecución**
  (100755 → 100644). El arreglo parece correcto, pero no lo he tocado. Hay que hacer commit (con
  `chmod +x`) o sacarlo del stage. Mientras tanto, la alarma de «alguien ha tocado la vara» no significa
  nada, y **una alarma que siempre suena no protege**.
- **Propuesta de control de elegibles en el motor** (arriba). Es la segunda vez que hace falta.

## Sobre mi propio sesgo

Siete vueltas y ningún «se sostiene». La regla me obliga a decir qué me habría convencido, y esta vez lo
puedo decir con un número que no he inventado yo:

- **Me habría convencido** una idea de signo con contraste ≥ +0,06σ, `t` ≥ 1,79 agrupado por sesión y por
  acción, ≥ 0 en tramos malos y sin un año que ponga más de la mitad. Con ±0,011-0,020σ de precisión, eso
  se ve con claridad si existe. Ninguna de las seis se ha acercado: la más alta, +0,010σ (la 007).
- **Dónde me puedo estar equivocando:** (1) el cociente de participación de `015` subestima la amplitud
  de un libro neutral por sector y por factor, que puede diversificar más allá de 1/ρ. Si alguien enseña
  N efectivo ≥ 150 con neutralidad sectorial causal, mi listón de 0,19σ baja a ~0,10σ, y lo reescribo.
  (2) Puede haber signo grande en pocos días con fecha, que a 5 sesiones en corte transversal se diluye.
  Eso es precisamente lo que reabre V9 (a).
- **Mi error de esta vuelta sería** leer la muerte de la 009 como «no existe la anomalía de baja
  volatilidad». No digo eso. Digo que **no se puede ver en estos datos y que, aunque existiera, no paga el
  objetivo**. Son dos razones distintas y las dos están en V8.
