# Idea 010 — El cierre obligado: la última media hora del mercado va hacia donde fue el día

- autor: el creativo, vuelta del 2026-12-06
- ataca: **3.4** (el stop no protege del hueco) y **3.3** (las apuestas no se ayudan), y es la
  primera ficha con signo cuya magnitud es **citada**, no supuesta (V9 a)
- muestreo: `criba/muestreos/cierre_obligado.py` — **no se puede correr con `correr.py`** (ver §6);
  propuesta de vara: `bitacora/propuestas/011_la_vara_no_ve_dentro_del_dia.md`

## Autopsia

### A.1 Qué magnitud física medían las seis pruebas, y qué ejes nadie ha tocado

Las seis (`res_001`-`res_005` y la 008) miden lo mismo, con distinto disparador: **el estado de la
acción al cierre de D (precio, volumen, volatilidad, calendario) frente a las demás acciones de esa
misma sesión, y lo que hace en las 5 sesiones siguientes medido de cierre a cierre.** Lo he
comprobado en el motor: `filas_de_ticker` toma `px` = cierre de D y `ret` = cierre de D+5 / `px`
(`motor.py:228`), y las barreras empiezan en D+1 (`motor.py:209-210`).

| eje | ¿tocado? |
|---|---|
| tamaño del movimiento (volatilidad, CUSUM) | sí, 6 de 6 en la puerta 1 |
| signo del precio propio del día | sí (V1, V6) |
| volumen propio | sí (V7) |
| calendario de la acción | sí (V4) |
| estado tranquilo | sí (V8) |
| **hora del día** (en qué tramo de la sesión se mueve el precio) | **no** |
| **noche frente a día** (hueco frente a sesión) | solo como diagnóstico (`contrastes/008`) |
| **lo común a la sesión** (el mercado) | no: la vara lo cancela (propuesta 008) |
| horizonte < 1 sesión | **no: la vara no puede verlo** |
| horizonte > 5 sesiones | propuesto (010), no activo |

Tres de los cinco ejes vacíos —hora del día, noche/día y horizonte corto— **son invisibles para la
vara por construcción**: entra siempre al cierre y nunca mira dentro de la sesión. No es que nadie
haya tenido la idea; es que la vara no tiene sitio para ella.

### A.2 Qué dicen las puertas

Seis de seis pasan la 1 con `t` de 9,6 a 21,4 y caen en la 2 con signo entre −0,011σ y +0,011σ
(precisión ±0,011-0,020σ). Fallar siempre en la 2 dice que **detectar no es el problema**: sabemos
encontrar días con más recorrido, no de qué lado. Una séptima variante en la misma familia muere en
la misma puerta por la misma razón; V9 lo ha convertido en número (escenario bueno ≥ 0,10σ por
apuesta, `contrastes/015`).

### A.3 ¿Umbral con demasiada o demasiado poca acumulación?

Medido: de 0,3σ a 1,5σ el CUSUM pasa de +1,7% a +12,7% de recorrido extra (estado §4), y la 004
probó cupos transversales en vez de umbrales. Las dos cosas mueven el **tamaño**, no el signo
(V1, V6). La pregunta está contestada: el umbral no es el problema.

### A.4 Los movimientos grandes que no capturamos: el rastro previo, en un caso

`contrastes/008` (515.812 días-acción): de los movimientos propios de más de 4σ, la mediana de la
parte que llega **en el hueco** es el **41%**, y en el 42,5% el hueco pone más de la mitad. Por
encima de 6σ, 55% y 55%. El rastro previo en precio es de +0,06σ (t 2,96): casi nada.

Lo he seguido en un caso concreto, FITB en la crisis de los bancos regionales (diario de
`raw_stocks`):

| sesión | hueco | dentro de la sesión |
|---|---|---|
| mar 7 | +0,5% | **−5,6%** |
| mar 8 | +0,2% | −1,9% |
| mar 9 | −1,0% | **−5,0%** |
| vie 10 | −3,0% | −1,2% |
| **lun 13** | **−12,1%** | −1,7% |

Sí hubo rastro (tres sesiones de caída dentro del día), pero **el golpe que importa al libro llegó
de noche, en un fin de semana** (quiebra de SVB el viernes después del cierre, intervención el
domingo). La 004 compraba estos bancos para que revirtieran (propuesta 009: FITB −8,8σ el 7-8 de marzo); ningún stop
en sesión habría evitado el −12% del lunes. Es el mismo mecanismo que NVDA en §3.4. (De paso: la
fila de HBAN del 14 de marzo —hueco +17%, sesión −15%— parece un dato roto en `daily.parquet`. No lo
uso; lo dejo para quien limpie datos.)

Conclusión de la autopsia: **los movimientos que hacen los días malos no tienen un rastro previo
que un filtro pueda leer: llegan con la noticia, y la noticia llega de noche.** Eso no es un fallo
del muestreo. Es una propiedad del horizonte: **una apuesta que duerme está expuesta a algo que
ningún modelo ve venir**.

### A.5 ¿Más potencia de detección lo resolvería?

No. El modelo viejo ya ordenaba bien el tamaño (AUC 0,65) y daba 0,48-0,53 en signo; seis pruebas
de la criba dan signo ≤ 0,011σ con todos los disparadores. Una red no encuentra signo donde 6 de 6
dicen que, a esta escala, no lo hay.

### A.6 ¿Y si el problema no es el muestreo?

No lo es. El problema es **dónde y cuándo se mira**: siempre de cierre a cierre+5, siempre en corte
transversal. Lo que la evidencia deja abierto (crítica 007, «dónde me puedo estar equivocando», y
V9 a) es un cauce **con fecha y hora** cuya magnitud esté citada. La hora del cierre es el sitio
más obvio de todo el mercado donde alguien **tiene** que operar, y la vara no lo ve. De ahí la
propuesta 011.

## 1. La idea en una frase

Cuando el mercado lleva el día subiendo (o bajando) a las 15:30, los fondos apalancados y los
creadores de mercado **tienen que** comprar (o vender) en la última media hora, y eso empuja el
precio un poco más en el mismo sentido hasta el cierre.

## 2. El cauce

Dos obligados, los dos con fecha, hora y signo:

1. **Los ETF apalancados e inversos** (2x, 3x, −1x, −2x, −3x sobre el S&P y el Nasdaq). Su folleto
   les obliga a devolver L veces el retorno **de cada día**. Para mantener el apalancamiento tienen
   que rehacer la exposición cada tarde, y la cantidad es ∝ L·(L−1)·patrimonio·retorno del día
   (Cheng y Madhavan, 2009). **Para todos los L ≠ 0, 1, el signo es el del día**: un 3x compra tras
   un día alcista, y un −1x también (tiene que recomprar el corto que se le ha quedado pequeño). No
   pueden elegir no hacerlo: si no rebalancean, al día siguiente no cumplen su folleto. Y lo hacen
   cerca del cierre porque el índice de referencia se fija al cierre.
2. **Los creadores de mercado cortos de gamma.** Cuando tienen vendidas opciones netas, cubrirse les
   obliga a comprar cuando sube y vender cuando baja; la cobertura se concentra al final del día
   para no dormir con delta. Baltussen, Da, Lammers y Martens (JFE 2021, «Hedging demand and market
   intraday momentum») lo atribuyen a esto y lo encuentran en más de 60 futuros.

Por qué deja huella visible: el flujo es **proporcional al retorno del día**, no a su signo, y cae
en una ventana corta de liquidez finita. Su huella tiene una forma propia —**dosis-respuesta**:
cuanto mayor el día, mayor el empuje— que el ruido no tiene y el impulso genérico tampoco tiene por
qué tener. Esa forma es lo que se puede comprobar con nuestros datos.

**Magnitud citada (V9 a).** Gao, Han, Li y Zhou (JFE 2018, «Market intraday momentum»), SPY
1993-2013: el retorno hasta la primera media hora predice el de la última con un R² del orden del
**1,6%** (lo cito de memoria; el implementador lo comprueba en el artículo antes de correr nada, y
si es distinto lo anota). R² 1,6% → correlación ≈ 0,126 → apostar al signo da
0,126·√(2/π) ≈ **0,10σ de la última media hora por apuesta**. Es exactamente el listón de V9 (a).
Nuestro tramo (2016-06 a 2024-05) está **entero después** de su muestra: es fuera de muestra para
la literatura de verdad.

## 3. Qué momentos marca

Cada sesión, a las 15:30 de Nueva York, una apuesta sobre SPY:

- **señal** = retorno de SPY del cierre oficial de D−1 a la vela de las 15:30 de D (el retorno del día
  hasta ese momento, que es lo que los ETF apalancados van a tener que rebalancear);
- **dirección** = el signo de la señal: comprar si el día va al alza, vender si va a la baja;
- **entrada** = precio de las 15:30 (apertura de la vela de las 15:30); **salida** = cierre oficial
  del día (subasta: una orden al cierre se puede mandar hasta las 15:50);
- **escala** = σ de la última media hora calculada con las 20 sesiones anteriores (hasta D−1).

No dispara: en sesiones cortas (víspera de festivos, cierre a las 13:00), cuando falta la vela de las
15:30 o hay menos de 15 sesiones previas para la σ. Nunca duerme: entra y sale el mismo día. Es un
corto real en la mitad de los días: **aquí los cortos no están descartados**, porque el mecanismo
dice que el signo de la obligación es el del día, sea cual sea.

## 4. La predicción falsable (antes de medir)

Medida principal, una sola: **pago medio por apuesta** = signo(señal) × (cierre − precio 15:30) /
precio 15:30, dividido por la σ de la última media hora hasta D−1. Error estándar por bloques de 5
sesiones. ~1.980 sesiones.

**Potencia, escrita antes:** con ~1.980 apuestas de una por día, el error estándar del pago medio es
≈ 1/√1.980 ≈ ±0,023σ. Si la literatura vale aquí (0,10σ), el `t` esperado es ≈ **4,4**. A diferencia
de la 009, **esta prueba sí puede ver lo que busca**.

| | predicción | la mata |
|---|---|---|
| pago medio, todo | **+0,07σ** (menos que la cita: espero desgaste tras su publicación) | **< +0,03σ, o `t` < 1,89** (listón con 6 pruebas) |
| tramos malos (2018 T4, marzo 2020, 2022) | **mayor** que en los buenos (más volatilidad, más gamma corta, ETF más grandes) | < 0 |
| dosis-respuesta: tercio de sesiones con |señal|/σ diaria más alta frente al más bajo | el pago del tercio alto **al menos el doble** que el del bajo | tercio alto ≤ tercio bajo: entonces no es el cauce del rebalanceo, sino otra cosa, y muere aunque la media pase |
| un solo año | no pone más de la mitad del total | si lo pone, es régimen, no cauce |
| antes/después de 2020 | sigue ≥ 0 en 2021-2024 | si muere después de 2020 (cuando el 0DTE disparó la gamma), mi mecanismo está mal descrito |

Si muere: **no se reintenta con otra hora de entrada (15:00, 15:45), otra señal (primera media hora,
retorno desde la apertura) ni en QQQ.** Eso sería minería de la hora. Una sola definición, fijada
aquí.

**El número en euros, si sale como predigo:** σ de la última media hora de SPY ≈ 0,25-0,30%
(lo comprueba el implementador: es la desviación típica, no el resultado). +0,07σ ≈ **2 pb por
día**. Coste: SPY cotiza a un céntimo sobre ~400 $: ~0,5 pb ida y vuelta. Neto ~1,5 pb. Para que el
peor 1% de días no pase de −1.000 € hace falta σ diaria ≤ ~430 €, es decir, una exposición de unos
150.000 € (σ 0,28%) → **~25-30 €/día, Sharpe anual ~1,1-1,6**. Dicho claro: **sola, esta pieza no
llega ni a una décima parte del objetivo.** Lo que la hace la siguiente pregunta no es su media:

1. **No duerme nunca.** Es inmune a 3.4 por construcción: ni NVDA ni FITB le pueden hacer daño.
2. **Paga cuando el libro sufre.** En un día de −2% a las 15:30 va corta. Si el mecanismo es real,
   su pago es **mayor en los días malos del mercado**, que son justo los días malos del libro
   (`contrastes/008`: las colas propias llegan con los días de mercado de > 2σ el 13,4% de las veces
   frente al 6,1%). Es una apuesta que **ayuda** a las demás (3.3), no la misma repetida.
3. **Abre un eje que la vara no ve**: si existe signo medible **dentro del día** en el mercado, el
   siguiente paso es buscarlo en cada acción (ver §6, experimento 2), y ahí la amplitud cambia: a
   horizonte de media hora el listón por apuesta del objetivo ya no es 0,19σ.

## 5. Por qué ahora

- `res_005` y la crítica 007 cierran el último hueco de la familia «estado o suceso de la acción, de
  cierre a cierre+5»: 6 de 6, signo ≤ 0,011σ. V9 pide para la siguiente prueba de signo una magnitud
  citada ≥ 0,10σ. Ésta es la única ficha del registro que la trae.
- `contrastes/008` y el caso FITB dicen que los días malos llegan de noche y sin rastro: la forma del
  objetivo pide **apuestas que no duerman**, y ninguna de las seis lo era.
- Es la prueba más barata posible: **una serie (SPY), ~1.980 sesiones, minutos ya descargados**
  (`SPY/intraday/` empieza el 2016-06-03; 391 velas por día, 09:30-16:00). Segundos de servidor.

## 6. Cómo se mide, y en qué orden (tres experimentos; sólo el primero se pide ahora)

`correr.py` **no puede medir esto**: entra al cierre de D y mide 5 sesiones de cierre a cierre, en
corte transversal dentro de la sesión. Una apuesta de 15:30 a 16:00 sobre SPY no tiene ni fila ni
control ahí. Si alguien pasa el muestreo por `correr.py`, gasta una línea del registro en un cero sin
sentido; por eso `instantes()` **detiene el proceso** en vez de devolver una lista.

1. **Ahora — E1, SPY, pago de la última media hora** (el que más descarta por menos dinero: si el
   mercado entero no tiene este signo, no lo tendrá cada acción). Lo corre el implementador como
   contraste aparte (como `contrastes/014`), con la función `apuestas_spy()` del muestreo, que ya
   devuelve una fila por sesión con señal, dirección, precio de entrada, salida y σ causal. **Cuenta
   como prueba número 6 del registro** (listón 1,89), aunque no salga de `correr.py`. Reporta las
   cinco filas de la tabla de §4 y nada más.
2. **Sólo si E1 pasa — E2, en cada acción.** La misma pregunta para las 400 acciones, con el empuje
   esperado de cada una ∝ β × retorno del mercado a las 15:30, y el control en la misma sesión. Su
   predicción se escribe entonces, no ahora.
3. **Sólo si E1 pasa — E3, en el libro** (puerta M3 de la propuesta 008): añadir la pieza a un libro
   de referencia y mirar el % de días < −1.000 € y el peor día. Es la que decide si vale algo para el
   objetivo.

## 7. Lo que no digo

- No digo que esto llegue a +300 €/día. No llega ni al 10%. Digo que es la primera pregunta de signo
  con potencia para verse, magnitud citada y una forma (dosis-respuesta) que distingue el cauce del
  ruido, y que si existe abre un horizonte donde la amplitud deja de ser el techo.
- El cuello de botella del objetivo sigue estando en las tres decisiones del humano que la crítica
  007 dejó escritas (objetivo, libro cubierto, universo). Esta idea no las sustituye.
