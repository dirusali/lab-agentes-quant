# 007 — Volumen anómalo con el precio quieto: el primer disparador que no es el precio

- muestreo: `criba/muestreos/volumen_quieto.py`
- ataca: **3.2** (dirección). De paso pone a prueba la última fuente de signo que se puede
  medir **con los datos que hay** sin usar el desplazamiento del precio propio.
- es la **tercera** de las tres que propuso la crítica 004. La subo por delante de la segunda
  (grupo que se mueve y acción que no) por lo que sale en la autopsia, §A.4; abajo, en §5,
  explico por qué.
- va con una propuesta: `bitacora/propuestas/008_la_vara_no_ve_el_mercado.md`. La autopsia
  dice que una parte del cuello de botella está **fuera** del muestreo.

Implementador: la medida que decide **no** es la puerta 2 de `correr.py`. Es el contraste de
`ret`/(`sig`·√5) frente a las **elegibles sin evento de la misma sesión** (bandera `ok`).
`bitacora/contrastes/007_cortes_de_la_004.py` lo calcula cambiando solo `MUESTREO` (y el
nombre de `TABLA`). El muestreo usa la misma interfaz (`_rasgos`, `_asegurar`, `_rasgos_spy`).
Es la regla que puso la crítica 004 para todas las pruebas que vengan.

---

## Autopsia

### A.1 Qué magnitud física han medido las tres pruebas

| prueba | qué dispara, físicamente | puerta 1 | signo, dentro de la sesión |
|---|---|---|---|
| `cusum_15` (`res_001`) | desplazamiento **acumulado** del precio propio, en su ruido | +9,1%, t 9,6 | +0,0011σ, t 0,10 |
| víspera (`res_002`) | **tamaño** de los huecos de hace un año (desplazamiento puesto en el calendario) | +20,7%, t 21,4 | `ret` −0,008σ, t −0,53 |
| 004 (`res_003`, `contrastes/007`) | **desplazamiento intradía** del precio propio, ordenado entre acciones | +5,8%, t 12,0 | `ret` +0,0028σ, t 0,26, IC95% −0,019 a +0,024 |

Las tres miden lo mismo: **cuánto se ha desplazado el precio de esta acción frente a su
ruido**, en tres ventanas distintas. La diagnosis de la curva entera de la 004 (pendiente
−0,011σ, t −0,91 sobre los veinte veintiles) dice que ese eje, en el corte transversal y a 5
días, **no tiene signo en ningún punto**, no solo en las colas.

Ejes que un muestreo puede usar, y cuáles se han tocado:

| eje | tocado | dónde |
|---|---|---|
| desplazamiento del precio propio (día, acumulado, calendario) | **sí, tres veces** | 001-004, V1, V4, V6 |
| tamaño previsto del movimiento | sí, como subproducto | puerta 1 de las tres: resuelto, no da signo (V5) |
| **volumen sin desplazamiento de precio** | **no** | — |
| relación con otras acciones (grupo, cluster) | no | crítica 004, rumbo 2 |
| estado del **mercado entero** (VIX, vol realizada del índice, calendario de rebalanceos) | **no, y no puede** | la vara lo cancela por construcción: §A.6 |
| hora del día / estructura de liquidez | marginalmente | 001 (V6) |
| parte nocturna frente a diurna como rasgo **persistente** de la acción | no | — |

### A.2 Qué dicen las puertas

Las tres pasan la puerta 1 con `t` de dos cifras y dan cero en la 2, con errores estándar
de ±0,02, ±0,016 y ±0,011σ. No murieron cerca de pasar: los tres puntos centrales están a
menos de un error estándar de cero. **No es un problema de detección**, y por eso no pido
ni modelo ni red. Con el detector de la víspera acertando el tamaño con t 21 y el signo con
t −0,5, más potencia solo sabría con más precisión *cuánto* se mueve.

Y la puerta 2 tiene además una trampa que ya nos cobró una vez: en la 004 el pago de barrera
salió −0,013σ (t −2,01) y el `ret` +0,003σ. Por eso decide el `ret`.

### A.3 ¿Mucha acumulación o poca?

Medido en el registro solo sobre el CUSUM: de 0,3σ a 1,5σ el recorrido extra pasa de +1,7% a
+12,7% y el signo no se mueve (V1). En la 004 no hay umbral sino cupo, y la curva entera es
plana. **Con desplazamiento de precio, ni mucha ni poca acumulación da signo.** La pregunta
del umbral está contestada para este eje; repetirla en otro sería V5.

### A.4 Los movimientos grandes: ¿qué rastro dejaron antes?

Lo he medido yo, fuera de la criba (no es prueba: no hay retorno futuro, solo se mira hacia
atrás desde movimientos ya ocurridos). Script en `bitacora/contrastes/008_rastro_previo_de_los_movimientos_grandes.py`; 298 acciones,
515.812 días de 2016-09 a 2024-05, residuo diario frente a β₆₀·SPY en sigmas propias
(β y sigma hasta D-1), fuera los días con salto de split.

| movimientos de un día con |z| > 4 | 4.307 (0,83% de los días) | resto de días |
|---|---|---|
| parte del movimiento que llega en el **hueco de apertura** (mediana) | 41% | — |
| % en que el hueco es más de la mitad del movimiento | 42,5% | — |
| volumen de D-1 / su mediana de 20 días (mediana) | **1,45** | 0,99 |
| % con volumen de D-1 por encima de 2× | **20,6%** | 6,2% |
| \|z\| medio de D-1 | 1,08 | 0,75 |
| residuo de D-5..D-1 **en el sentido** del movimiento | **+0,06σ** (t 2,96) | — |
| residuo de D-1 en el sentido | +0,09σ | — |
| % en días de mercado con \|z_SPY\| > 2 | **13,4%** | 6,1% |

Lectura:

- **El rastro previo existe, pero es de tamaño, no de signo.** El volumen de la víspera está
  un 45% por encima de lo normal y es tres veces más frecuente que doble; la víspera ya se
  movía un 44% más. El signo previo es +0,06σ frente a un movimiento de más de 4σ: un 1,5%
  del movimiento, y además seleccionado mirando hacia atrás (no se puede operar).
- **Caso seguido en minutos: ULTA, 30-08-2019** (|z| 24, resultados tras el cierre del 29).
  27-ago: 529.000 acciones. 28-ago: 401.000. **29-ago: 1.104.000 (2,5×), precio de 330,38 a
  337,74 (+2,2%) y la última hora plana (+0,19%)**. El 30 abre en 252,81. El rastro de la
  víspera fue **volumen alto y precio en sentido contrario**. Alguien se estaba colocando
  para un acontecimiento con fecha; el precio no lo delató.
- Conclusión de este apartado: **lo único que se mueve antes de los movimientos grandes es el
  volumen.** Es el único eje del cuadro A.1 que tiene rastro previo y que nadie ha probado.
  Si hay signo en algún dato que tengamos, éste es el último candidato barato.
- Y una segunda, que no lleva a muestreo: los movimientos grandes propios se **agolpan en los
  días de mercado agitado** (13,4% frente a 6,1%, ×2,2). El día malo de un libro es a la vez
  un día malo de mercado y un día de colas propias. Va a la propuesta 008.

### A.5 ¿Más potencia de detección resolvería algo?

No. Tres veces la puerta 1 pasa con t ≥ 9,6 y tres veces el signo da cero con error de una
centésima de sigma. La detección no es el cuello de botella ni lo ha sido nunca en la criba.

### A.6 ¿Y si el problema no es el muestreo? Dos cosas, por separado

**(1) La aritmética, que nadie ha resuelto.** La crítica 001 lo escribió: el objetivo pide un
Sharpe anual ≈ 8,5 (diario 0,54). Con 30 posiciones casi independientes a 5 días, cada
apuesta necesitaría ≈ 0,22σ de ventaja; con 100, ≈ 0,12σ. El umbral de cobro de la crítica
004 es +0,02σ; el reversal semanal de los años 90 era ≈ 0,05σ. **Ninguna fuente de signo
de stock picking a 5 días sobre este universo cierra esa distancia**, ni la mejor publicada.
Esta idea tampoco: en su mejor escenario son decenas de euros al día (§4). La hago igual
porque es la última pregunta barata de signo con los datos que hay, y su respuesta decide
adónde va el laboratorio (§5).

**(2) La vara es ciega, por construcción, a todo lo que es común a la sesión.** El control de
la misma sesión, que arregló los aportes falsos de `res_001`, cancela cualquier efecto que
afecte por igual a todas las acciones del día. Y los cauces **mejor documentados** son
justamente de ésos: fondos de volatilidad objetivo y de paridad de riesgo que **tienen que**
vender cuando sube la volatilidad realizada (la regla es exposición = objetivo / vol), y
**tienen que** recomprar cuando el día malo sale de su ventana; planes de pensiones que
rebalancean a fin de mes; vencimientos de opciones. Son obligaciones de verdad, con fecha y
con signo, y **ninguna puede pasar por esta criba**. Además apuntan al sitio donde el
objetivo duele: los días de −1.000 € son días de mercado (A.4, ×2,2), y la 004 ya mostró que
la selección transversal empeora justo ahí (−0,041σ en tramos malos). Eso es la propuesta 008.

### A.7 Por qué esta familia no muere por lo mismo que las otras tres

Las tres murieron porque su disparador era el precio propio y el precio propio, a 5 días,
ya está arbitrado (V6). Ésta dispara con el precio **quieto por construcción** (|residuo| ≤
1σ, y el control también lo tiene quieto). Si da cero, no es por la razón de V6: es que el
volumen tampoco trae signo, y con eso se cierra la última puerta de signo con datos propios.

---

## 1. La idea en una frase

Cuando una acción negocia mucho más volumen del normal **sin que su precio se mueva**, en los
cinco días siguientes sube algo más que las acciones igual de quietas con volumen normal,
porque se ha vuelto visible y la mayoría de quienes la acaban de ver solo pueden comprarla.

## 2. El cauce

- **Quién está obligado:** los gestores con mandato **solo largo** (la inmensa mayoría de los
  fondos de inversión y de pensiones, y casi todo el inversor particular, que no puede o no
  sabe ponerse corto). Su mandato les prohíbe expresar una opinión negativa sobre una acción
  que no tienen. Es una restricción escrita en el folleto, no una preferencia.
- **Por qué deja huella:** el volumen anómalo hace visible la acción (aparece en las pantallas
  de «más negociadas», en los filtros de volumen, en la prensa). Entre los que la acaban de
  ver, los que la valoran bien **pueden comprar**; los que la valoran mal **no pueden
  vender lo que no tienen**. El flujo nuevo es asimétrico: neto comprador. Es la prima de
  volumen alto de Gervais, Kaniel y Mingelgrin (2001), replicada en 41 países por Kaniel,
  Ozoguz y Starks (2012), con el mecanismo de Miller (1977) y la compra por atención de Barber
  y Odean (2008).
- **Por qué el precio quieto:** si el precio se movió, el volumen es la huella de una noticia,
  y la noticia trae su propio signo, que ya está arbitrado (V6). Con el precio quieto, el
  volumen es visibilidad pura (un bloque, un cambio de cartera grande, una presentación). Y
  hay una razón de mercado: el que vende un bloque grande y consigue colocarlo sin mover el
  precio ha encontrado contrapartida **sin descuento**, lo que dice que la demanda estaba ahí.
- **Lo que podría ir mal, dicho antes:** en acciones grandes de EEUU ya todo es visible; la
  prima publicada es sobre todo de acciones pequeñas y a 20 días. Por eso el umbral de cobro
  se pide **en el tercio más líquido**, donde más difícil es que exista.

## 3. Qué momentos marca

Cada sesión, a las 15:50, entre las acciones del universo:

1. **Elegibles:** precio al cierre de ayer ≥ 5 $, sin split en los 60 días anteriores, y cuyo
   residuo frente a β·SPY desde el cierre de ayer hasta las 15:50 está dentro de **±1 sigma**
   propia. Más o menos el 57% del universo (comprobado en AAPL, KO y DXC: 59,5%, 57,3%, 55,2%).
2. **Puntuación:** volumen **en dólares** negociado de 9:30 a 15:50 dividido por su mediana de
   las 20 sesiones anteriores en la misma franja.
3. **Evento:** el **5% de arriba** de las elegibles de esa sesión (unas 11-12 acciones al día,
   unas 22.000 en total). Compra al cierre.

No dispara: en acciones que se han movido (ni hacia arriba ni hacia abajo), en sesiones con
menos de 100 elegibles, ni por cupo fijo de volumen absoluto (siempre es relativo a la acción).

## 4. La predicción falsable, antes de medir

Medida que decide: contraste de `ret`/(`sig`·√5) frente a elegibles sin evento de la misma
sesión, `t` agrupado por sesión. Error estándar esperado ≈ ±0,011σ (como la 004, con un
número de eventos parecido). Listón para la prueba nº 4: **1,67**.

| qué | predicción | la mata |
|---|---|---|
| **contraste de `ret`, todo** | **+0,03σ** (rango +0,015 a +0,05) | **≤ +0,01σ, o `t` < 1,67** |
| tercio más líquido | ≥ +0,02σ (umbral de cobro, crítica 004) | ≤ +0,01σ: sin estrategia aunque el total pase |
| tramos malos | ≥ 0 | < 0 con `t` < −1 |
| parte nocturna frente a diurna | más de la mitad del efecto en la **noche** (la compra por atención entra con órdenes a la apertura) | — no mata; si todo está en el día, el mecanismo que propongo es otro |
| curva por veintiles de volumen (diagnóstico) | creciente de forma monótona en la mitad de arriba | plana: el 5% de arriba fue suerte aunque pase |
| puerta 1 | +3% a +10% (el volumen anuncia movimiento, A.4) | no decide; es V5 |
| pago de barrera de la puerta 2 | da igual el signo: no decide (crítica 004) | — |

Si muere, **no se reintenta**: ni otro cupo, ni otra ventana de volumen (5, 60 días), ni
volumen semanal en vez de diario, ni el horizonte de 20 días de los artículos (eso cambiaría
la vara, no el muestreo), ni su espejo de volumen bajo. La curva por veintiles ya los contesta.

**En euros, para que nadie se ilusione:** a +0,03σ son ≈ 10 pb brutos por apuesta (escala de 5
días ≈ 3,4%); menos 3-5 pb de ida y vuelta, ≈ 6 pb netos. Con 12 apuestas nuevas al día de
unos 2.500 € y 5 días de vida, ≈ 18 €/día. **El 6% del objetivo.** Ningún muestreo de stock
picking llega aquí a +300 €/día, y esta ficha no lo pretende.

## 5. Por qué ahora, y por qué ésta antes que el grupo

- El rumbo 1 de la crítica 004 (calendario real de resultados) depende de un dato que no ha
  llegado. Esa plaza no se gasta.
- Entre el rumbo 2 (el grupo se movió y esta no) y el 3 (volumen con precio quieto), la
  autopsia elige el 3 con un número: **el volumen es el único rastro previo de los
  movimientos grandes** (20,6% frente a 6,2% con volumen doble la víspera; A.4), y es el único
  eje del cuadro A.1 que no deriva del precio de ninguna acción. El rumbo 2 sigue derivando del
  precio (de las otras), y su mecanismo es atención sin obligación; éste tiene una restricción
  escrita (mandato solo largo) detrás.
- **Lo que decide esta prueba, pase o no:** la crítica 004 escribió que si las dos siguientes
  con signo de fuera del precio salen cero con ±0,011σ, «lo que toca es el lado del riesgo».
  Ésta es la primera de esas dos. Si muere, propongo **no gastar la segunda** en el grupo y
  pasar directamente a la propuesta 008, porque la aritmética de A.6 hace que incluso un acierto
  del rumbo 2 no acerque al objetivo. Si pasa, entonces sí: el rumbo 2 con este mismo armazón, y
  la interacción de V5 (¿crece el efecto con el tamaño previsto?) queda reabierta.

## 6. Notas para el implementador

- Correr con `correr.py` sobre `criba/muestreos/volumen_quieto.py`, universo y fechas por
  defecto. La primera pasada construye la caché de minutos en `/tmp/lab_cache_007_v1`; tarda
  lo que tardó la 004 sin caché.
- Después, `contrastes/007_cortes_de_la_004.py` con `MUESTREO` apuntando a este fichero y
  `TABLA` a `/tmp/cortes_007.parquet`. Las tablas que dan la medida que decide, el reparto por
  tramos, noche/día, tercios de liquidez, año a año y la curva por veintiles salen de ahí tal
  cual.
- He comprobado que `_rasgos` corre y da elegibles razonables en tres acciones. No he mirado
  ningún retorno futuro.
