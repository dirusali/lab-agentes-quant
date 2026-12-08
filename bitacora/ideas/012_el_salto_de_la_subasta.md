# 012 — El salto de la subasta de cierre, y si se devuelve por la noche

- autor: el creativo, vuelta 4 del 2026-12-06
- **no hay muestreo en `criba/muestreos/`, a propósito** (§7, mismo motivo que la 011 §6). Se mide con un
  contraste aparte que usa `ols_agrupado` y `TRAMOS_MALOS` del motor sin tocarlos.
- propuesta asociada: `bitacora/propuestas/014_la_amplitud_esta_en_la_noche_corta.md`
- ataca: **la media** (lo único que queda abierto según la crítica 009) y el **3.3**, porque las apuestas
  van de los dos lados cada noche y cada una depende del desequilibrio de su propia acción.

---

## Autopsia

### ¿Qué propiedad física miden las siete pruebas, y cuáles no?

Las siete miden **cuánto se desplazó el precio (o el volumen) de la propia acción durante una sesión
de mercado continuo**, y luego preguntan por el signo de cierre a cierre a 5 sesiones. Ninguna sabe
**quién** hizo ese desplazamiento.

| eje que un muestreo de precio podría usar | ¿probado? | con qué resultado de signo |
|---|---|---|
| tamaño del desplazamiento (CUSUM 1,5σ) | sí, `res_001` | +0,0011σ, t 0,10 |
| signo del residuo del día (004) | sí, `res_003` | +0,003σ, t 0,26 |
| volumen anómalo con el precio quieto (007) | sí, `res_004` | +0,0099σ, t 0,89 (log +0,0016σ) |
| calma propia (009) | sí, `res_005` | +0,0069σ, t 0,35 |
| calendario adivinado (víspera de resultados) | sí, `res_002` | −0,008σ, t −0,53 |
| hora dentro del día (010, solo SPY) | sí, `res_006` | +0,045σ, t 1,61 < 1,89 |
| noche frente a día **como corte del resultado** | sí, cortes de la 007 (`contrastes/009`) | noche +0,0047σ (t 0,70), día −0,0040σ (t −0,45) |
| **cómo se formó el precio: subasta frente a mercado continuo** | **no** | — |
| **la contrapartida obligada vista directamente en el precio** | **no** | — |
| **la noche como horizonte de la apuesta**, no como corte | **no** | — |
| amplitud: cuántas apuestas independientes caben al año | solo en la cuenta de la crítica 009 | — |

Las tres filas sin tocar son en realidad la misma: el único precio del OHLCV que fija **un mecanismo
donde la contrapartida es conocida** es el cierre oficial, que sale de la subasta, y la subasta es justo
donde operan los que no pueden elegir la hora (§2).

### ¿Qué dicen las puertas?

Siete de siete pasan la puerta 1 (t de 9,6 a 21,4) y mueren en la 2 o en su medida principal. Además
mueren todas en la misma banda: signo entre −0,011σ y +0,011σ, con una precisión de ±0,011 a 0,020σ
(V9). **Detectar no es el problema.** Fallar en la 2 con la 1 holgada significa que lo que se detecta
es agua: sabemos que algo se mueve, pero no quién empuja. Cualquier detector nuevo sobre el
desplazamiento del precio o del volumen va a hacer lo mismo, y su puerta 1 se puede predecir sin
correrla (V5). Por eso aquí no propongo ningún detector de movimiento.

### ¿El umbral pide demasiada acumulación o demasiado poca?

Ya está medido, y la respuesta es que eso no toca el signo. Con el CUSUM, pasar de 0,3σ a 1,5σ lleva
el recorrido extra de +1,7% a +12,7% (00_ESTADO §4) con signo cero en los dos casos. Entre 3σ y 5σ el
signo **se dio la vuelta** fuera de muestra (V2). Acumular más compra tamaño, no dirección. La idea de
abajo se va al otro extremo: el salto que mide dura **un instante**, el cruce de la subasta.

### Los movimientos grandes que no capturamos: ¿qué rastro dejaron antes?

`contrastes/008`: en mediana, el 41% de un movimiento de más de 4σ llega **en el hueco de la noche**, y
el 55% por encima de 6σ. El rastro previo en el volumen es de tamaño y no de signo (+0,06σ). El caso
NVDA del 20 al 23 de noviembre (00_ESTADO §3.4) es el modelo: noticia a las 08:55 del lunes con el
mercado cerrado. **No había rastro, y no es un fallo del filtro.** Es información que llega cuando no se
puede negociar. Esos movimientos no se predicen con precio. Lo que sí deja rastro es lo contrario: un
precio que se mueve **sin información**, porque alguien estaba obligado a moverlo.

Un caso que he seguido en los minutos: **UBER el 15-dic-2023**, día efectivo de su entrada en el S&P
500, cuando los fondos indexados tienen que comprarla al cierre.

| | precio | volumen |
|---|---|---|
| vela 15:58 (cierre) | 61,72 | 2,0 M |
| vela 15:59 (cierre) | 61,99 | 3,6 M |
| vela 16:00 (la subasta y lo de después) | 61,83 | **17,8 M** |
| **cierre oficial** (diario) | **61,86** | |
| **apertura oficial del lunes 18** | **62,01** (+24 pb sobre el cierre) | |

La subasta movió el precio **−21 puntos básicos** frente a la última vela (de 61,99 a 61,86), con casi
cinco veces el volumen de esa vela. La noche lo devolvió entero y algo más. Es un caso, no un número,
y además el signo va **al revés** de lo que diría el flujo obligado ingenuo (comprar UBER). La
explicación probable es que los gestores activos se habían adelantado y vendieron a los indexados en la
subasta. **Por eso la idea no apuesta por el signo del flujo obligado, que no podemos ver sin datos de
desequilibrio. Apuesta por el salto del precio, que sí vemos, y por su devolución.** El día anterior
(14-dic), sin cambio de índice, la subasta casi no se movió: la vela de las 15:59 y el cierre oficial
coinciden en 62,50.

### ¿Más potencia de detección lo arreglaría?

No. Modelo viejo: AUC 0,65 en tamaño y 0,48-0,53 en signo. En las siete pruebas, el signo cabe en
±0,011σ. Una red neuronal amplifica lo que haya, y en el desplazamiento del precio no hay nada que
amplificar.

### ¿Y si el problema no es el muestreo?

En gran parte no lo es, y la crítica 009 lo ha dejado en una cuenta: el objetivo exige un **Sharpe
anual de ~9 a ~13**, sea cual sea el capital, y con el libro de referencia (100 plazas largo-corto a 5
sesiones, ~5.000 apuestas al año) eso son **~0,13-0,19σ por apuesta**. Pero esa cuenta tiene **una
palanca que nadie ha movido: la amplitud por horizonte.** Lo que hace falta por apuesta baja con
1/√(apuestas al año), y el horizonte de 5 sesiones es **el peor posible** para la amplitud. Las siete
pruebas se midieron todas ahí porque la vara mide ahí (propuestas 010 y 011). Lo detallo en la
propuesta 014. En corto: una apuesta de una noche, de subasta de cierre a subasta de apertura, sobre el
décimo de acciones con más salto, son ~10.000 apuestas al año en vez de ~5.000. Y como **las dos
puntas se ejecutan en subasta, no pagan horquilla**, solo comisión. Es el primer sitio del laboratorio
donde la cuenta del objetivo **no** sale imposible antes de medir (§4, tabla).

---

## 1. La idea en una frase

Cuando el precio oficial de cierre se separa del precio al que se negociaba un minuto antes, esa
diferencia la ha puesto alguien que tenía que operar al cierre sí o sí, y **la noche la devuelve**.

## 2. El cauce

- **Quién está obligado.** Los fondos indexados y los ETF (su referencia es el **cierre oficial**: si
  operan a otra hora, se desvían del índice), los fondos de inversión que calculan su valor liquidativo
  al cierre, los ETF apalancados e inversos, que rebalancean cada día al cierre, y cualquier cambio de
  índice, que es efectivo al cierre de un día concreto. Todos mandan órdenes «al cierre», que solo se
  ejecutan en la subasta.
- **Por qué no pueden elegir.** Su error de seguimiento se mide contra ese precio. Operar a las 15:30 o
  al día siguiente les crea un riesgo que su mandato no les deja tomar. La hora es fija y el volumen viene
  dado por el flujo de entradas y salidas y por la composición del índice, no por el precio.
- **Quién pone la otra mitad, y por qué cobra.** Los que dan liquidez a la subasta (creadores de mercado,
  órdenes de compensación del desequilibrio). Se quedan una posición que **no eligieron** a un precio que
  incluye una concesión, y la deshacen en la apertura o durante el día siguiente. Esa concesión es la
  prima.
- **Por qué deja huella visible.** El cierre oficial es un número del diario y el precio justo antes del
  cruce está en los minutos. La diferencia entre los dos, en la parte que no explica el mercado, es la
  huella del desequilibrio de esa acción. **Es el único sitio del OHLCV donde el precio se mueve en un
  instante por un mecanismo conocido y no por información.** Si se mueve por información (un rumor a las
  15:59), no se devuelve, y el control de §4 (M1) lo separa.

## 3. Qué momentos marca

Cada sesión, en las ~400 acciones más líquidas (liquidez desplazada un día, como en `contrastes/018-020`):

- **salto** = log(cierre oficial de D / VWAP de las velas de 15:54 a 15:58 de D), escalado por la σ de
  la noche de esa acción (60 sesiones hasta la noche que acaba en D).
- **Dispara** en el décimo de la sesión con mayor |salto| (unas 40 acciones por noche). Apuesta **contra**
  el salto: si la subasta cerró por encima, vende; si cerró por debajo, compra. Sale en la **apertura
  oficial de D+1**.
- **No dispara** con saltos pequeños, ni en acciones sin las velas necesarias, ni cuando el diario y los
  minutos no casan (§7, datos).

Las dos direcciones se dan cada noche en proporción parecida, así que el libro sale casi neutral al
mercado sin forzarlo. Aun así, la medida es sobre el residuo frente a SPY.

## 4. La predicción falsable (escrita antes de ningún número)

Unidades: **σ de la noche** de cada acción (σ_n), no la σ diaria. Mi estimación es σ_n ≈ 0,8%, pero el
contraste la mide.

**Medida principal** (preregistrada): pago medio de la apuesta del décimo superior,
P = −signo(salto) × (retorno residual de la noche, de cierre oficial D a apertura oficial D+1) / σ_n,
dentro de la sesión, con `t` agrupado por sesión. 2016-06 a 2024-05.

| medida | mi predicción | qué la mata |
|---|---|---|
| P en el décimo superior | **+0,12σ_n** (creíble entre +0,06 y +0,20) | **< +0,08σ_n** |
| fracción del salto que se devuelve (pendiente de la noche sobre el salto) | ~35% | < 15% |
| **M1 — control del mecanismo:** la misma pendiente para un movimiento **continuo** del mismo tamaño (VWAP 15:49-15:53 → VWAP 15:54-15:58) | ≤ 10% | si la subasta no devuelve **al menos 1,5 veces** lo que devuelve el placebo continuo, no es la subasta: es rebote o es la familia V6, y muere |
| M2 — dosis: P por quintiles de \|salto\| | sube de forma monótona | plana o al revés |
| M3 — calendario de obligaciones (causal): terceros viernes de mar/jun/sep/dic, reconstitución Russell (último viernes de junio) y último día de mes | \|salto\| medio ≥ 1,5× el resto de días y P no menor | si en esos días el salto no es mayor, el «obligado» del §2 no se sostiene (lo anoto como mecanismo débil, aunque P pase) |
| M4 — simetría: P de los saltos al alza y P de los saltos a la baja | los dos > 0 | si uno es ≤ 0, es otra cosa (deriva de la noche) |
| tramos malos y al alza | los dos ≥ 0 | uno < 0 con `t` < −1 |
| E — parte ejecutable con OHLCV solo: lo que queda de devolución de la apertura al cierre de D+1 (entrar en la apertura conociendo el salto) | ≈ 0 (\|·\| < 0,02σ diaria) | — (solo describe; si saliera ≥ +0,05σ diaria con `t` sobre el listón, sería una idea ejecutable **sin** comprar datos) |

**Qué decide cada resultado:**

1. **P < +0,08σ_n, o M1 falla: la familia muere entera.** No se pide ningún dato de desequilibrio de
   subasta, y no se reintenta con otra ventana de referencia (15:50-15:58, 15:57…), otro décimo, la
   subasta de apertura ni «solo días de índice».
2. **+0,08 ≤ P < +0,20σ_n con M1: cauce real, techo por debajo del objetivo.** Se anota su €/día y vale
   solo si el humano elige el objetivo B de la propuesta 013.
3. **P ≥ +0,20σ_n, con M1, M2 y los dos tramos ≥ 0: se propone comprar el histórico de desequilibrios de
   subasta** (los avisos que la bolsa publica desde las 15:50 con el precio indicativo). Con eso se mide la
   versión ejecutable una vez, con su propia ficha.

**Por qué esto es un techo y no una estrategia** (léase como el oráculo E1 de la 011): la medida usa el
cierre oficial para decidir y para entrar, y eso **no se conoce hasta después del cruce**. En la
práctica, el precio indicativo de los avisos de desequilibrio y las órdenes limitadas al cierre se
acercan a eso, pero no lo igualan. La versión real cobrará **menos** que P. Por eso el umbral para
pedir datos es +0,20σ_n y no el +0,09-0,13σ_n que pide la cuenta.

**Cuenta en euros del escenario central** (para que nadie se alegre de un Sharpe que no mueve el
objetivo): 40 apuestas por noche × 3.750 € (los 150.000 € repartidos, todos los días, porque se sale en
la apertura) × 0,12σ_n × 0,8% ≈ **144 €/noche brutos**. Comisiones: 80 órdenes de 0,35-1 $ ≈ **25-75
€/noche**. Quedan **~70-120 €/día**. La σ de la noche del libro, con apuestas independientes, sale
≈ 3.750 × 0,8% × √40 ≈ 190 €. Sharpe anual neto ≈ 6-10. **Esto no llega a +300 €/día sin apalancar unas
2,5-4 veces, pero es la primera ficha del laboratorio cuyo escenario bueno cae dentro del rango de
Sharpe que exige el objetivo (~9) y no un orden de magnitud por debajo.** Si P sale de +0,06σ_n, ni se
acerca, y lo dirá el resultado 1.

**Cola, a describir en el mismo contraste:** la distribución diaria en € del libro techo (40 × 3.750 €,
sin apalancar): % de días < −1.000 €, peor día, asimetría. Dar liquidez suele tener cola izquierda (se
gana poco a menudo y se pierde mucho de golpe). Las noches de resultados están dentro y no las quito:
son el riesgo real de dormir una posición. Si el % de días < −1.000 € pasa del 1% **sin apalancar**, el
apalancamiento que pediría el objetivo es imposible, y eso se anota como muerte del resultado 2 y 3,
aunque P pase.

## 5. Por qué ahora

- La crítica 009 deja una sola pregunta abierta: **la media**. Y una regla: no gastar plazas en signo
  sobre OHLCV con un escenario bueno < 0,10σ por apuesta (V9). Ésta lo cumple solo si se lee en la
  unidad de su horizonte. Lo digo claro: **en σ diaria serían ~0,07σ, y no lo cumpliría.** En σ de la
  noche son 0,12σ_n, y lo que importa para la cuenta del objetivo es el pago por apuesta en la unidad de
  su propio horizonte, multiplicado por la raíz de las apuestas al año. La propuesta 014 lo pone en una
  tabla para que el crítico juzgue si la lectura es legítima.
- **La magnitud no está verificada en la fuente** (V10, nota sobre V9 a). En esta vuelta no he tenido
  acceso a la red. Conozco la literatura sobre presión de precio en la subasta de cierre y su devolución
  (Bogousslavsky y Muravyev, «Who trades at the close?»), pero **no cito ningún número suyo** porque
  no lo he podido comprobar. Lo que propongo es justo la comprobación, en nuestros datos: un techo, una
  pasada, y un resultado que decide de antemano si merece la pena comprar un dato (como el E1 de la 011
  decidió que el calendario no merecía la pena).
- **No es V6, y M1 está para demostrarlo o para matarla.** V6 cierra «el signo del desplazamiento de la
  sesión». Aquí no se usa la sesión, solo el instante del cruce, que es el único momento en que se sabe
  quién opera. Si la subasta no se devuelve más que un movimiento continuo del mismo tamaño, tiene razón
  V6 y la idea muere por M1. **No es V10**: la 010 usaba el retorno del día de SPY para apostar en la
  última media hora. Aquí la señal es el cruce, en cada acción, y la apuesta es la noche. **No es la 001**
  (empuje de la última hora, V6): la 001 medía la última hora de mercado continuo, que aquí es el placebo.
- **Coste:** una pasada que lee solo las últimas ~10 velas de cada fichero de minutos. Para 400
  acciones son ~800.000 ficheros. Si tarda demasiado, que la corra con las **200** más líquidas: el
  décimo superior da ~20 apuestas por noche, ~40.000 en total, con un error de ~±0,008σ_n, suficiente
  para separar 0,08 de 0,20. **El número de acciones se fija antes de correr y no se cambia a la vista del
  resultado.**
- **Registro:** busca signo, así que cuenta como **una** prueba (la n.º 7), con el listón que toque
  (~1,95). No hay variantes: una referencia (15:54-15:58), un décimo, una salida (la apertura oficial).

## 6. Cómo se construye (para el implementador)

Datos de `raw_stocks`, cortando cada serie en **2024-05-31** nada más leerla. Que nadie abra un minuto de
2024-06 en adelante.

1. **Universo:** las 400 más líquidas por volumen en dólares hasta D−1, con el código de `contrastes/019`.
   Mismas exclusiones (|r| > 60%).
2. **Minutos de D:** velas de 09:30 a 15:58 hora de Nueva York. **No usar la vela de las 15:59 ni la de
   las 16:00.** Lo he comprobado en los datos:
   - En el tramo de Alpha Vantage (2016-2021), el cierre de la vela de las **15:59 ya incluye la
     subasta** en acciones de NYSE y Nasdaq (AAPL 15-jun-2018: vela de las 15:59 = 188,92 = cierre oficial;
     AAPL 28-ago-2020: 498,90 = 498,90). Su volumen está contaminado con el del cruce.
   - Desde mediados de 2021, la subasta cae en la vela de las 16:00, junto con operaciones posteriores al
     cierre (A.7 de la idea 011: NFLX).
   - La ventana de **15:54 a 15:58** es limpia en las dos fuentes.
3. **Escala entre diario y minutos.** Los minutos no van ajustados por splits y el diario a veces sí y a
   veces no (AAPL 2020: diario sin ajustar; NFLX 2022: ajustado). Para cada acción y día,
   k = apertura oficial (diario) / apertura de la vela de las 09:30. **Si |k − 1| > 2%, el día se quita**
   (y se cuenta cuántos). No se intenta reajustar. Dentro de ±2% se toma k = 1. JNJ 20-dic-2019 da
   k = 0,9992: es la diferencia entre la apertura oficial y la primera operación, no un ajuste.
4. **salto_D** = log(Cierre_oficial_D / VWAP(15:54-15:58)_D). **placebo_D** = log(VWAP(15:54-15:58) /
   VWAP(15:49-15:53)).
5. **noche_D** = log(Apertura_oficial_{D+1} / Cierre_oficial_D), del diario. Residual: noche − β·noche_SPY,
   con β de 60 noches hasta D. **σ_n**: desviación de ese residual en 60 noches hasta la que acaba en D
   (mínimo 20). Todo desplazado: nada que dependa de la noche D → D+1.
6. **Medida principal:** en cada sesión, décimo superior de |salto/σ_n| entre las elegibles.
   P = −signo(salto)·residual/σ_n, menos la media de P de todas las elegibles de esa sesión con el mismo
   signo asignado (efecto fijo por sesión). `ols_agrupado` del motor, agrupado por sesión. Partido por
   `TRAMOS_MALOS` y año a año.
7. **Pendientes:** regresión dentro de la sesión del residual de la noche sobre salto, y sobre placebo, con
   las dos variables juntas. «Fracción devuelta» = −coeficiente.
8. **M2, M3, M4, E y cola**, como en la tabla del §4. M3 con un calendario construido a mano a partir de
   reglas que se conocen de antemano (tercer viernes, último viernes de junio, último día hábil del mes),
   nunca a partir de los datos.
9. **Euros:** libro techo de 40 × 3.750 € cada noche (o 20 × 7.500 € si se corre con 200), con la
   comisión explícita de 0,35 $ y de 1 $ por orden, las dos.

## 7. Por qué no hay muestreo en `criba/muestreos/`

- La apuesta va del cierre de D a la **apertura** de D+1. `correr.py` mide de cierre a cierre a 5
  sesiones, y ahí la devolución de la noche se diluye en cinco días de ruido. Saldría cero y gastaría una
  línea del registro en una pregunta que no es la de esta idea.
- La puerta 2 de `correr.py` no sabe que la apuesta tiene signo distinto en cada evento.
- El salto usa el cierre oficial de D para decidir **y** para entrar. Eso es un techo, a propósito, y en
  `instantes()` parecería una estrategia.

Igual que con la 011: el bucle dirá «no hay nada que medir» en el paso de la huella, pero el
implementador puede y debe coger esta idea igualmente.

## 8. Lo que mataría también la propuesta 014

Si P sale < +0,08σ_n, la propuesta 014 pierde su ejemplo, aunque no su cuenta. La amplitud por horizonte
sigue siendo cierta, pero sin un cauce que pague en la noche corta solo queda la decisión de la
propuesta 013 sobre el objetivo.
