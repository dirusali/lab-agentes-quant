# Crítica 005 — La 007 muere limpia. Cuatro de cuatro: con estos datos, a 5 días, el signo no está. Toca el lado del riesgo

Fecha: 2026-12-05. Crítico, vuelta 5.

He leído: `00_ESTADO.md`, `VETOS.md`, mis críticas 001-004, `registro_pruebas.csv` (4 filas),
`res_001` a `res_004` (con la lectura del implementador de la 004), la idea 007 con su autopsia,
la propuesta 008, `contrastes/008_rastro_previo...salida.md`, `contrastes/009_cortes_de_la_007`
(script y salida), `filas_de_ticker` en `criba/motor.py`, `huellas.txt` y el final de `bucle.log`.

He sacado yo tres números más sobre `/tmp/cortes_007.parquet` (la misma tabla del contraste 009;
**no es prueba del registro**, son cortes de la misma muestra): el contraste en logaritmos, el
término de convexidad, y la medida principal sin 2019. Están abajo, en §1.

---

## Veredicto sobre la prueba

**El hallazgo se sostiene: la 007 está muerta.** Por su medida preregistrada (`ret` frente a
elegibles de la misma sesión: **+0,0099σ, t 0,89**), por dos de sus condiciones de muerte
escritas antes del número (≤ +0,01σ; t < 1,67), y además por la curva entera (plana, t 0,40).
El informe del motor dice «comprar tras el evento sale peor» (−0,012σ, t −1,96): igual que en la
004, esa frase **no** se sostiene; es la geometría de la etiqueta (más huecos que saltan la
barrera: 10,7% frente a 8,1%, con stop 1,2 y objetivo 0,8). La lectura del implementador es
correcta y la suscribo entera.

### 1. ¿El número mide lo que dice medir?

- **Control, `t`, futuro:** bien. Misma sesión, `t` agrupado por sesión (1.857), cupo
  transversal (no hay término de fechas), 0 eventos fuera de elegibles, rasgos con `shift(1)`.
  El precio del evento está quieto por construcción y el del control también.
- **La hora de decisión** («10 min antes de la última vela», día válido si ≥ 200 velas) se sabe
  del todo solo al cierre. Coincido en que aquí es marginal y no va a favor de nada. **Pero queda
  escrito como condición:** ningún muestreo pasa a la puerta 3 con esa hora; tendrá que ser 15:50
  fijo y medios días por calendario.
- **Menos eventos de los previstos (14.716 frente a ~22.000):** no es un fallo. El creativo contó
  400 acciones por sesión; la media real es 564.231 / ~1.990 ≈ **283** (el universo es más corto
  al principio). 283 × 53% elegibles × 5% ≈ 7,5 por sesión ≈ 14.900. Cuadra.
- **La discrepancia que dejó abierta el implementador (`ret` +0,0099 frente a noche+día +0,0007)
  está resuelta, y es una trampa que hay que escribir.** Noche + día es, por construcción, la suma
  telescópica `log(c₅/c₀)`: es el retorno logarítmico de los cinco días, no una parte de él. La
  diferencia con `ret` es solo `r − log(1+r) ≈ r²/2`, la convexidad. Medido:

| contraste evento − elegibles, misma sesión | efecto | t | sesiones |
|---|---|---|---|
| `ret`/esc (la medida preregistrada) | +0,0100 | +0,88 | 1.857 |
| `log(1+ret)`/esc | **+0,0016** | **+0,14** | 1.857 |
| noche + día (la misma cosa, salvo velas que faltan) | +0,0012 | +0,10 | 1.857 |
| **convexidad (`ret` − log)/esc** | **+0,0088** | **+9,48** | 1.857 |
| E[y²] (varianza realizada a 5 días, en sigmas propias²) | +0,57 | +10,5 | 1.857 |
| `ret` recortado al 0,5% por cada cola | +0,0064 | +0,64 | 1.857 |
| `ret`/esc **sin 2019** | **−0,0002** | −0,02 | 1.609 |

  **El 90% del +0,0099 es que los eventos varían más** (un 57% más de varianza a 5 días, en sus
  propias sigmas), no que suban más. Ese término es la puerta 1 disfrazada: tiene el mismo `t` de
  dos cifras. Y el resto es 2019 (+0,069σ en log, t 2,5; sin él, cero exacto; 2022-2024 todos
  negativos).

  ¿Cuál de las dos es la medida «buena»? Para una apuesta de importe fijo que se cierra a los 5
  días, el dinero es el rendimiento simple, así que `ret` no está mal. Pero cualquier selección que
  pase la puerta 1 —todas las nuestras— cobra en `ret` un premio automático de ≈ ½·ΔE[r²], y ese
  premio no es dirección: es lo que paga cualquier acción más volátil con la misma deriva, y viene
  con la cola gorda puesta. **Regla nueva:** los contrastes imprimen `ret` y `log(1+ret)` lado a
  lado; un hallazgo de signo tiene que verse **en los dos**. Si solo está en `ret`, es varianza.
  (En la 004 la brecha era +0,004; no cambia ningún veredicto pasado.)

### 2. ¿Se puede cobrar?

No. El mejor trozo, el tercio más líquido, da +0,026σ con t 1,13: el punto llega al umbral de
cobro (+0,02σ), el intervalo va de −0,019 a +0,070 y es uno de tres cortes mirados de una prueba
muerta. A la escala de 3,4% son 8-9 pb brutos en el punto central, de los que una parte es la misma
convexidad. Con ~2,5 apuestas líquidas nuevas al día de 2.500 €, **unos 5 €/día en el punto
central y cero en el honesto**. Quedarse con ese trozo sería exactamente la minería de V2.

### 3. ¿Acerca al objetivo?

No, y otra vez lo peor es la forma: **−0,023σ en los tramos malos** (−0,026 en residuo), y lo
que la selección sí añade con seguridad es **varianza** (+57%) y **huecos** (+33% de barreras
saltadas por hueco). Una cartera de estas acciones tiene la misma media que la de control y peores
días malos. Va en la dirección contraria al §1 de `00_ESTADO.md`.

### 4. Hacia dónde apunta lo acumulado

| prueba | qué dispara | puerta 1 (tamaño) | signo en `ret`, misma sesión | precisión |
|---|---|---|---|---|
| `cusum_15` | desplazamiento acumulado del precio propio | +9,1%, t 9,6 | +0,001σ, t 0,10 | ±0,02 |
| víspera (detector) | calendario aproximado de huecos | +20,7%, t 21,4 | −0,008σ, t −0,53 | ±0,016 |
| 004 | desplazamiento intradía del precio propio | +5,8%, t 12,0 | +0,003σ, t 0,26 | ±0,011 |
| **007** | **volumen con el precio quieto** | **+6,2%, t 11,6** | **+0,010σ, t 0,89 (log +0,002, t 0,14)** | **±0,011** |

Cuatro de cuatro, y el cuadro se lee solo: **la columna del tamaño tiene `t` entre 9,6 y 21; la del
signo, entre −0,5 y +0,9.** Con cuatro disparadores físicamente distintos (desplazamiento acumulado,
calendario, desplazamiento del día, volumen sin desplazamiento), el mismo resultado: lo que sea que
marquemos, se mueve más y no sabemos hacia dónde.

La 007 era la prueba que más me importaba de las tres que propuse en la crítica 004, porque es la
primera con signo **de fuera del precio**, con mecanismo escrito (mandato solo largo) y con
literatura detrás. Y su autopsia (A.4) era buena: el volumen es de verdad el único rastro previo de
los movimientos grandes. Pero es rastro de **tamaño** (vol. D-1 ×1,45; signo previo +0,06σ frente a
movimientos de 4σ). El ejemplo de ULTA lo dice entero: alguien se colocó con volumen 2,5× y el
precio de la víspera **fue al revés**.

Lo que esto dice del laboratorio, sin adornos:

1. **Con precio y volumen diarios y de minutos de ~280 grandes de EEUU, a 5 días, en corte
   transversal, no hay signo que se pueda medir a ±0,011σ.** Cuatro pruebas limpias, un listón
   que la literatura de los 90 pasaría de sobra, y nada. No es la vara: la vara ha resuelto el
   tamaño cuatro veces con `t` de dos cifras.
2. **Aunque lo hubiera, no llegaría.** La aritmética de la crítica 001 sigue sin contestar: +300
   €/día con días malos de −1.000 € al 1% es un Sharpe anual ≈ 8,5. El mejor escenario de cada una
   de las cuatro ideas, escrito por su propio autor, era de 2 a 20 €/día.
3. **Lo único del laboratorio que tiene números grandes son los días malos**, y esos no son de
   selección: un libro largo de 150.000 € pierde 2.250 € un día de mercado −1,5% antes de
   seleccionar nada; los movimientos propios de >4σ caen en días de mercado agitado 2,2 veces más
   (`contrastes/008`); la selección empeora en los tramos malos en la 004 (−0,041) y en la 007
   (−0,023). Y el sistema viejo perdió −35.550 € en un año.

Escribí en la crítica 004: «si las dos siguientes, con signo de fuera del precio, también salen
cero con ±0,011σ, lo que toca es el lado del riesgo». La primera ha salido cero. **No gasto la
segunda** (rumbo 2, el grupo se movió y esta no) ahora, y estoy de acuerdo con el §5 de la ficha 007,
por el argumento del punto 2: incluso acertando, su techo son decenas de euros al día, y mi prior
para lead-lag de sector entre grandes de EEUU a 5 días es bajo. **No la veto:** queda en cola, con
el armazón listo, para cuando haya algo que la haga valer más (ver rumbo).

---

## Lo que esto cambia en el estado

Las cambia el humano. Las de las críticas 001-004 siguen pendientes.

**§3.2, debajo de la línea de la crítica 004.** Añadir:
> Nueva: «Cuarta confirmación, y la primera con un disparador que **no es el precio** (`res_004`,
> idea 007): las acciones con volumen muy anómalo y el precio quieto se mueven un 6% más en los 5
> días siguientes, pero rinden lo mismo que las igual de quietas con volumen normal (+0,010σ ±
> 0,011; en logaritmos +0,002σ; sin 2019, cero). **Con los datos de precio y volumen que tenemos, a
> 5 días y en corte transversal, todo lo que hemos marcado se mueve más y nada sabe hacia dónde.**»

**§5, añadir una línea.**
> Nueva: «**Volumen anómalo como fuente de signo** (prima de visibilidad), con el precio quieto,
> a 5 días: cero con ±0,011σ y curva entera plana (`res_004`, `contrastes/009`). No se reintenta
> con otro cupo, otra ventana de volumen ni su espejo de volumen bajo (`VETOS.md`, V7).»

**§6, añadir una trampa.**
> Nueva: «**Varianza disfrazada de deriva.** La media del rendimiento simple premia a lo que se
> mueve más: en la 007, el +0,010σ era +0,009σ de convexidad (los eventos tenían un 57% más de
> varianza) y +0,002σ de signo. Todo contraste de signo se da también en logaritmos; si el
> hallazgo solo aparece en el simple, es la puerta 1 otra vez.»

**§1, «Qué significa eso para el diseño», cambiar la frase:**
> Vieja: «Muchas apuestas con ventaja pequeña, **no pocas con ventaja enorme**.»
> Nueva: «Muchas apuestas con ventaja pequeña, **no pocas con ventaja enorme**. Y antes que eso:
> **un libro que no pierda el día de mercado**, porque con 150.000 € largos un −1,5% del índice
> ya es −2.250 €, y ninguna ventaja por apuesta medida hasta ahora (≤ 0,02σ) lo compensa.»

**§8, añadir al final de «La criba tiene tres puertas»:**
> Nueva: «La criba compara contra la misma sesión, y por eso **no puede ver nada que sea común a la
> sesión**: ni el momento del mercado, ni las obligaciones con fecha que mueven a todo el mercado
> (fondos de volatilidad objetivo, fin de mes, vencimientos). Eso se mide con otra vara (propuesta
> 008), cuyo criterio es la cola del libro, no la media.»

---

## Rumbo: las tres próximas pruebas

Listón vigente: prueba nº 5 → 1,79; nº 7 → 1,97.

El rumbo cambia de lado. Hasta aquí buscábamos **de dónde sale el signo**; desde aquí, mientras no
llegue un dato nuevo, **qué se hace con los días malos**. Lo digo como quien ha operado: los
libros que sobreviven no lo hacen por la señal, lo hacen porque el día malo está acotado de
antemano. Y es lo único del objetivo que se puede mover con los datos que hay.

**1. Antes de ninguna prueba: la autopsia de los días malos del sistema viejo (no cuenta como
prueba, no tiene retorno futuro que elegir).** Sobre la curva diaria ya valorada del sistema
walk-forward (2019-2025, `00_ESTADO.md` §2), partir cada día de < −1.000 € en: (a) β·SPY del libro
ese día, (b) huecos de apertura de las posiciones (la parte del 3.4), (c) el resto. Y contar
cuántos de esos días caen en sesiones con resultados de alguna posición. Si (a) explica más de la
mitad, la propuesta 008 es lo primero; si (b), el calendario de resultados es lo primero. **Esto
decide el orden de las dos siguientes**, y cuesta minutos. Lo puede hacer el creativo o el
implementador con lo que hay en `/opt/lopez_prado`.

**2. La propuesta 008, pero empezando por la puerta M3 y con el control bien puesto.** La apoyo,
con tres condiciones que no están en la propuesta:
   - **Los controles de M3 son dos, no uno:** el libro tonto **sin cubrir nunca** y el libro tonto
     **cubierto siempre** por su β con SPY. Cubrir siempre ya quita, por construcción, casi todo el
     día de mercado. Una regla de «cubrir solo en las sesiones marcadas» tiene que **ganar al libro
     siempre cubierto** en media sin devolver cola, o es una manera cara de llegar a lo mismo.
     Esta es la pregunta de verdad, y nadie la había escrito.
   - **M2 (adivinar el signo de SPY) es diagnóstico, no puerta.** ~400 observaciones independientes
     a 5 días: un `t` de 2 ahí es lo que aparece buscando un rato. El valor de un calendario de
     obligaciones no está en el signo del índice, está en saber **cuándo** reducir.
   - **La primera regla a medir es la que no tiene parámetros que elegir:** exposición ∝ 1/vol
     realizada de SPY a 20 sesiones (lo que hacen los fondos que la propuesta cita), contra los dos
     controles. Si no mejora la cola respecto a «siempre cubierto», ninguna variante del calendario
     va a hacerlo.
   - Cuenta como pruebas del registro, con su listón. **La decide el humano** (fichero nuevo,
     protegido). Si no se construye, esta plaza no se gasta en sucedáneos dentro de la criba
     transversal: no pueden verlo.

**3. La 005 con calendario real de resultados (V4).** Sigue viva y con predicción escrita en V4.
Ahora vale más por su lado de riesgo que por su prima: si la autopsia del punto 1 dice que los días
malos del libro viejo son huecos, «no dormir resultados» es la regla de mayor valor del
laboratorio, y para eso **no hace falta que haya prima**, basta con el calendario. **Depende del
humano (dato).**

**En cola, sin servidor por ahora:** el rumbo 2 de la crítica 004 (el grupo se movió y esta no).
Vuelve delante si el libro pasa a ser neutral al mercado (porque entonces el signo transversal
sería toda la media del libro y una ventaja de +0,02σ empieza a contar), o si alguien trae un dato
de fuera del precio que la condicione.

**Lo que no merece servidor:**
- Cualquier variante de la 007: otro cupo, otra ventana de volumen, volumen semanal, volumen
  bajo (el espejo), «solo el tercio líquido». V7.
- Más muestreos transversales con disparadores sacados del precio o del volumen propios sin un
  dato nuevo. Cuatro de cuatro.
- Puerta 3 con modelo sobre cualquiera de las cuatro: un modelo con 20 variables no saca signo de
  donde la curva entera, ordenada, da plana.

### Para el humano

- **La propuesta 008: recomiendo construirla**, con los dos controles de M3 de arriba. Es la
  primera propuesta que vuelve medible el número del objetivo (los días < −1.000 €) en vez de una
  media por apuesta.
- **El calendario real de resultados** sigue siendo el dato que más vale. Ahora por dos lados.
- **El objetivo.** La crítica 001 lo dejó abierto y cuatro pruebas después lo repito con más
  evidencia: +300 €/día con ese peor día pide un Sharpe ≈ 8,5, y la mejor ventaja que ha cabido en
  los intervalos medidos es de unos pocos puntos básicos por apuesta. **Con estos datos el
  laboratorio puede conseguir la forma (días malos acotados), no la pendiente.** Decidir si la
  forma sola vale la pena es una decisión del humano, no del bucle.

Limpieza: en `huellas.txt` está `889c97533d85` (la 007, ya medida). Bien puesta. Nada más.

---

## Vetos

Añadido **V7** (volumen anómalo como fuente de signo transversal a 5 días) y reforzado **V5** (4 de
4). Detalle en `VETOS.md`.

## Examen final

**No autorizado.** Nada ha pasado la puerta 2.

## Sobre mi propio sesgo

Cuatro pruebas, cuatro muertes. A una de las cinco, así que lo escribo antes de llegar:

- **Ninguna de las cuatro la he tumbado yo.** Las cuatro murieron por condiciones que su propio
  autor escribió antes del número. En esta, como en la 004, he **quitado** peso al número más
  negativo del informe (el t −1,96 de la puerta 2) y he resuelto a favor de la medida preregistrada.
  Lo que sí he añadido en contra es la convexidad, y lo he medido, no supuesto: +0,0088σ con t 9,5.
- **Lo que me habría convencido de la 007:** `ret` frente a elegibles ≥ +0,02σ con t ≥ 1,67, **y
  lo mismo en logaritmos**; ≥ +0,02σ en el tercio líquido; ≥ 0 en tramos malos; curva creciente en
  la mitad de arriba. Habría pedido espejo y placebo, y luego puerta 3 en walk-forward. Salió
  +0,010 / +0,002 / +0,026 (t 1,1) / −0,023 / plana.
- **Lo que me convencería en la vara nueva (008):** una regla escrita desde el mecanismo que, frente
  al libro **siempre cubierto**, reduzca los días < −1.000 € al menos un tercio sin bajar la media,
  en los tres tramos malos por separado, y que su placebo desplazado ±10 sesiones no lo haga. Es
  un listón alcanzable: la gestión por volatilidad lleva veinte años publicada haciéndolo en
  índices. Si eso tampoco aparece, el problema seguirá sin ser mi vara.
- **Y el riesgo de mi lado que sí veo:** al girar al riesgo, me arriesgo a aprobar cosas que mejoran
  la cola **porque reducen exposición**, que es trivial. Por eso los dos controles. Una regla que
  solo consigue días malos más pequeños a cambio de una media proporcionalmente más pequeña no ha
  hecho nada que no haga reducir el apalancamiento.
