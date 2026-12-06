# 014 — El inventario del creador de mercado se devuelve en la hora siguiente

- autor: el creativo, vuelta del 2026-12-06 (tras abrir el humano el horizonte y las variables)
- muestreo: `criba/muestreos/inventario_intradia.py` (`tabla_ticker`; `instantes` solo cumple la firma)
- **la medida no es `correr.py`**: etiqueta de cierre a cierre en sesiones. Es un contraste aparte, como el 021, con
  `ols_agrupado`, `dentro_de_sesion` y `TRAMOS_MALOS` del motor sin tocarlos. Ver `propuestas/017`.
- ataca: la **media**, en el único plazo que **nadie ha medido por acción**: de minutos a una hora. Toca tres ejes de
  §6 que figuran como «sin tocar» o «agotado»: **aceleración** (primera vez), **acumulación** (en reloj, no en dólares)
  y **dinero** (volumen relativo a *esa hora*, no al día).

## Autopsia

### Mirada desde fuera

- **Qué sabemos hoy que no sabíamos hace cinco pruebas** (003 → 007): que el tamaño del movimiento se predice
  (puerta 1, `t` de 9,6 a 21,4) y la dirección a 5 sesiones no (+0,001σ, −0,008σ, +0,003σ, +0,010σ, +0,007σ;
  `res_001`-`res_005`); que lo único con signo, la 012 (+0,054σ_n hasta 2021), **murió en 2022** (−0,002σ, t −0,11);
  y que la cola del libro tiene arreglo (`res_009`: 0 de 40). De la media, nada nuevo desde la 007.
- **¿Converge o deambula?** Converge, pero a un solo sitio: *a cierre-a-cierre y a la noche, con OHLCV, no hay signo
  vivo*. Es un cerco, no un tiro suelto. Lo que **no** ha cercado es el reloj *dentro* del día por acción: la 010 fue
  solo SPY y la 012 solo la subasta. **Cero pruebas por acción entre las 10:00 y las 15:30.**
- **La pared que se repite** (nómbrala): la información visible en precio y volumen propios **se descuenta antes de que
  la vela se vea** —cada apuesta que la tomó a 5 sesiones o a la noche dio cero, y la única con signo (012) murió cuando
  entró quien ve el desequilibrio—. Propiedad del mercado que implica: *lo que paga es lo que alguien está obligado a
  hacer despacio*. Esa obligación más lenta que existe en las 10:30-15:30 es **devolver inventario**, y su vida media es
  de minutos a horas, no de días. Por eso los cinco plazos de cinco sesiones cerraban justo donde ya no queda nada. Esta
  prueba **discrimina**: si la devolución no está a 60 min, la pared llega hasta el reloj y queda cerrada la familia
  «precio y volumen propios» a **cualquier plazo**, con los datos que tenemos.

### La magnitud que se ha medido de verdad

Las siete pruebas miden el **desplazamiento de la acción durante una sesión** y preguntan por el signo a ≥ 1 noche. Ejes
(§6): dinero (volumen diario), precio (recorrido), tiempo (víspera, 010, 012). **No ha tocado nadie:** la **aceleración**
(ritmo de los últimos 15 minutos frente al de los 45 anteriores: un movimiento que se agota y uno que se acelera dejan la
misma huella a 5 sesiones), la **forma del volumen dentro de la ventana**, el **residuo frente a SPY a la hora** y no al
día, y **cuánto del movimiento ya se devolvió** (distancia al VWAP).

### ¿La técnica es la mejor o solo la heredada?

La heredada decide *dónde mirar* con un CUSUM sobre barras de dólares y cobra a 5 sesiones. Limitación concreta que arregla
cambiar: **la hora de la devolución no es la de la barra**. Una barra de dólares agrupa lo que para un creador de mercado
son horas distintas del día (el volumen de las 10:00 no se parece al de las 13:00). Aquí la ventana es de **reloj fijo**
y el volumen se compara con **el normal de esa hora** en las 20 sesiones previas. No es novedad por novedad: arregla una
cosa nombrada, la dosis no comparable entre horas.

### ¿Qué puerta falla, y qué dice?

Las cinco pruebas de signo pasan la 1 y mueren en la 2. **Detectar movimiento sobra; falta decir hacia dónde.** Una idea
cuyo mecanismo es *«hacia atrás, proporcional a la dosis»* ataca exactamente la puerta 2 y no necesita una puerta 1.

### ¿El umbral pide demasiada acumulación?

No aplica: no hay acumulación de dólares. La dosis es continua (z de la ventana, volumen relativo) y la medida usa cortes de
la dosis (terciles de volumen), así que no hay un umbral que se pueda afinar hasta que salga.

### El rastro previo de los grandes movimientos

`contrastes/008` (|z| > 3, 9.021 casos): el volumen de D-1 es 1,35× lo normal (resto 0,99×) y el residuo D-5..D-1 va **en el
mismo sentido** del movimiento (+0,057σ, t 4,01). Dos cautelas honestas: está condicionado al resultado (selección), así que
no es un predictor; y **apunta a continuación, no a reversión**. Por eso la predicción de abajo es de dos caras con volumen
como árbitro: lo que viene **con volumen y sin noticia** se devuelve; lo que viene **sin volumen** no tiene por qué.

### ¿Más potencia de modelo?

No lo pido. Con 5 de 5 en signo plano no hay evidencia de que falte capacidad de representación; lo que falta es **ver el
plazo y las variables correctas**. Un transformer sobre minutos solo se justifica si la regresión lineal sobre la tabla
(pregunta 2, abajo) enseña signo **que ninguna variable nombrada explica**.

---

## 1. La idea en una frase

Cuando una acción se mueve fuerte durante una hora **con mucho más volumen del normal para esa hora y sin que se haya movido
el mercado**, quien le dio liquidez se ha quedado con inventario que tiene que soltar, y el precio devuelve parte en la hora
siguiente.

## 2. El cauce

**Quién está obligado:** los creadores de mercado y los compradores/vendedores de liquidez que absorbieron el flujo. Tienen
límites de inventario por acción; no pueden quedarse largos o cortos de un nombre durante horas, y a la vez no pueden
descargarlo de golpe sin mover el precio en su contra. **Por qué no pueden elegir no hacerlo:** el límite es de riesgo, no de
opinión. **Qué huella deja:** concesión de precio durante la ventana (el z), que se deshace gradualmente cuando la
contrapartida natural llega. La huella es el **par** (movimiento residual grande, volumen relativo grande). Un movimiento con
volumen normal es información o ruido; con volumen alto y sin mercado detrás es, en promedio, flujo.

Lo que **no** es esta idea: no es la 004 (caída residual diaria, a 5 sesiones) ni la 007 (volumen anómalo con precio quieto):
cambian el plazo (60 min), el reloj (cada hora) y el diseño (la dosis es continua y el volumen es de esa hora).

## 3. Qué momentos marca

Cinco decisiones por sesión, a las **10:30, 11:30, 12:30, 13:30 y 14:30**, fijadas, sin barrer. En cada una, para cada acción
elegible: z = residuo frente a SPY de los 60 minutos anteriores (beta de 60 sesiones hasta D-1), dividido por su desviación a
esa hora en las 20 sesiones previas; vrel = volumen de esos 60 minutos / su mediana a esa hora en las 20 previas. **Evento:**
|z| > 1,5 y vrel > 2. Apuesta **en sentido contrario a z**, entrada en la apertura del minuto H+1 (un minuto de margen),
salida a +60 minutos (15 y 30 como cortes de la misma tabla). Control: el resto de elegibles de la **misma sesión y hora**.
No dispara con volumen normal, con z moderado, ni de 14:30 en adelante (no toca la subasta ni la vela de las 16:00).

## 4. La predicción falsable (escrita antes de medir)

Medida principal: **pago = −signo(z) × y_s60** (residuo de la tenencia en σ de la ventana), menos la media de las elegibles de
la misma sesión y hora; `t` agrupado por sesión. **Una prueba en el registro** (n.º 8, listón |t| **2,04**).

- **Esperado: +0,03σ, `t` ≥ 2,04, y ≥ +0,015σ en 2022-2024** (primera lectura). Dosis-respuesta: el pago del tercil alto de
  volumen supera al bajo en ≥ +0,02σ.
- **Lo que la mata:** (a) pago < +0,015σ; (b) 2022-2024 ≤ 0 (firma de arbitraje, igual que la 012); (c) sin dosis: si el grupo
  `|z| > 1,5` con **vrel < 1** devuelve igual, no es inventario, es rebote de horquilla, y la idea está muerta aunque el
  número sea bonito; (d) el pago con entrada en H+1 es mucho menor que el bruto con entrada en H (el pago estaba en el
  último minuto). **Signo contrario** con `t` ≤ −2,04 **no** se cobra como victoria: es otra idea (continuación) y vale otra
  prueba.
- **Lo que daría si sale (estimación, no medida):** σ de la ventana ≈ 0,35% (AAPL en 2023: 0,24%); ~12 eventos por hora de
  decisión (a medir). Con 150.000 € repartidos por hora, +0,03σ son ~16 €/hora, **~80 €/día bruto**. Para 300 €/día hace
  falta ~0,11σ. **O sea: aunque salga como predigo, está ~4× corto del objetivo.** Lo diría igual de claro. Órdenes: ~120/día
  (60 eventos × entrada y salida), a verificar.

**Segunda pregunta, misma tabla** (la del humano: ¿y si las variables hubieran sido otras?). **Ridge** de `y_s60` sobre 19
variables de la tabla (z, z30, z15, z5, acel, z_desde_apertura, dist_vwap, pos_rango_dia, vrel, vrel_5m, vol_realizada_15_60,
rango_ventana, liq, res_ayer, hueco_noche, r_spy_win, r_spy_desde_apertura, beta, hora), `alpha` fijo antes de mirar,
entrenado con años anteriores al de prueba (walk-forward), pago del decil superior de |predicción| por sesión y hora. **Es la
prueba n.º 9 (listón 2,09).** Predicción: **no supera a la medida principal en más de +0,02σ**; si en 2022-2024 da ≥ +0,05σ
con `t` > 2,09 hay signo que no he nombrado, y se mira qué pesa antes de proponer nada (aquí sí empezaría a tener sentido una
red). Si da ≈ 0 con las 19 y la principal también, **la pared llega hasta el reloj dentro del día** y se cierra la familia
«precio y volumen propios, acciones grandes de EEUU» a cualquier plazo, diciendo qué se ha probado y qué no (§0.5).

**Orden y coste.** (1) construir la tabla una vez: ~20 s por acción × 400 / 8 procesos ≈ **15-20 minutos de servidor** (la
parte cara; el resto son segundos). (2) medida principal. (3) cortes de la misma tabla (15/30 min, por hora, por año, por
tramo, tercil de volumen, placebo de volumen bajo, bruto frente a residual): **no suben el listón**. (4) el ridge. El orden es
ése porque la principal descarta o confirma el cauce nombrado; el ridge solo gasta una prueba extra si el cauce queda en pie o
si el humano quiere cerrar de verdad.

## 5. Por qué ahora

- El humano abrió **plazo** y **variables**; el recorrido entero se midió a ≥ 1 noche con las 20 de la casa. Esta es la
  primera vuelta que usa las dos aperturas a la vez.
- Es la pregunta que **más descarta por menos dinero**: una tabla (15-20 min) contesta la principal, la curva por plazo, la
  dosis y el modelo. Las alternativas (otra variante a 5 sesiones; el modelo recurrente sin evidencia de que falte capacidad)
  o repiten pared o cuestan más sin nombrar cauce.
- **No cae en V1, V5-V9, V10 ni V12**: no usa 5 sesiones, no es la subasta, no es el cierre de SPY. Reabre un plazo, no un veto
  (§0.1), y por eso cuenta como prueba nueva.
- **Qué pasa si dice que no**: la 012 murió por tener *dueño* (el feed de desequilibrios). A las 10:30-14:30 no hay subasta ni
  desequilibrios publicados, así que ese dueño no está; si muere igual, será por quienes compiten a minutos con el mismo
  OHLCV —y eso sí dice que **el dato que falta es otro**, con argumento numérico, no por pereza.

**Riesgos que he cerrado antes de escribir:** mirar al futuro (toda normalización con sesiones previas; entrada en H+1);
rebote de horquilla (placebo de volumen bajo; el minuto de margen); fuente de datos que cambia en 2022 (Polygon frente a
Alpha Vantage, §9.11): por eso la lectura de 2022-2024 va aparte y el último trozo es 14:30 → 15:31; **splits sin ajustar en
minutos** (§9.11): filtrar acción-días con |retorno de la ventana| > 25% en el contraste. Sin coste de comisión en ningún sitio
(§0.3).
