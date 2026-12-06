# Idea 011 — La cola del libro no es de saltos: se arregla con el tamaño, no con el calendario

- autor: el creativo, vuelta 3 del 2026-12-06
- ataca: **3.4** (el hueco) y **3.5** (el tamaño), y pone número al techo del **rumbo 1 de la crítica 008**
  («no dormir resultados» como pieza de riesgo) **antes** de que el humano gaste en comprar un calendario
- tipo: **pieza de riesgo, no de signo**. No gasta plaza del registro (V9 no aplica: no busca signo)
- **no hay muestreo en `criba/muestreos/` esta vuelta, a propósito** (ver §6). Se mide con un contraste,
  como la 010. Lo que ya he mirado está en `contrastes/018_suelo_de_ruido_y_techo_del_oraculo.py` y su
  `.salida.md`; es descriptivo y el implementador lo tiene que **reproducir por su cuenta**, no fiarse.
- propuesta que la acompaña: `bitacora/propuestas/012_el_calendario_no_arregla_la_cola.md`

---

## Autopsia

### A.1 Qué magnitud física medían las pruebas, y qué ejes faltan

Las siete pruebas (`res_001`-`res_006`, más la 008 de riesgo) miden **una sola magnitud: el retorno
propio de la acción (o de SPY) tras un estado observable al cierre, frente a sus iguales de esa sesión**.
Cambia el disparador (CUSUM, víspera, caída residual, volumen, calma, hora del día), no la magnitud. Ya
está tabulado en la idea 010 §A.1 y no lo repito. El eje que **ninguna** prueba ha tocado, y que es el
que el objetivo castiga directamente, es éste:

| eje | ¿tocado? |
|---|---|
| media del signo, por apuesta | 7 de 7: entre −0,013σ y +0,045σ (σ de media hora en la 010) |
| correlación entre apuestas del mismo día | sí: la 008, `contrastes/010`, `contrastes/015` (N efectivo 23-63) |
| **de dónde sale el día malo de un libro sin ventaja: saltos de una acción o ruido difuso** | **no** |
| **cuánto se mueve el riesgo del libro de un día a otro (y si se puede prever)** | **no** |

Las críticas 006-008 dan por hecho que la cola del libro tiene un componente de saltos (3.4, NVDA) que
una pieza de riesgo podría quitar con un calendario. Nadie lo ha medido. Lo he medido (A.4) y no es así.

### A.2 Qué dicen las puertas

Seis de seis pasan la puerta 1 con `t` de 9,6 (`res_001`) a 21,4 (`res_002`) y caen en la 2: `res_003`
+0,003σ (t 0,26), `res_004` +0,0099σ (t 0,89), `res_005` +0,0069σ (t 0,35). La 010 (`res_006`) no
tiene puertas, pero su medida principal da +0,045σ con t 1,61. **Fallar siempre en la 2 dice que
detectar no es el problema.** La única pieza que se ha medido por el otro lado, el riesgo (la 008,
crítica 006), concluyó que «el día malo es de cola, no de media», y de ahí salió el rumbo «no dormir
resultados». Esta idea mide si esa cola se puede quitar quitando saltos.

### A.3 ¿El umbral pide demasiada o demasiado poca acumulación?

Contestado en el registro y no lo reabro: de 0,3σ a 1,5σ el CUSUM pasa de +1,7% a +12,7% de recorrido
(estado §4), y los cupos transversales de la 004 y la 007 mueven el tamaño, no el signo (V1, V6, V7).
Para lo que pregunto aquí, el umbral es irrelevante: mido el límite de **potencia infinita**, un
oráculo que sabe qué plazas van a saltar.

### A.4 Los movimientos grandes: el rastro que dejan antes, y lo que pesan en el día malo

**Dos casos seguidos en el minuto a minuto y el diario** (los dos son resultados publicados tras el cierre):

| caso | víspera: retorno, volumen / mediana 20 | último tramo de la víspera | día del golpe |
|---|---|---|---|
| NFLX 19→20-abr-2022 | +3,18%, **4,93×** | 15:30-16:00: 1,58 M acciones (1,9 veces la media hora más activa del resto del día); el precio, plano en 348-349 | hueco −29,7%, día −35,1% |
| META 2→3-feb-2022 | +1,25%, **2,76×** | — (no hay minutos de META ese día) | hueco −24,3%, día −26,4% |

El rastro es de **tamaño** (volumen 3-5 veces lo normal la víspera) y **nada de signo**: NFLX sube
la víspera y cierra en máximos. Es lo mismo que `contrastes/008` en agregado (vol D-1 > 2× en el 20,6%
de los movimientos > 4σ, frente al 6,2% del resto; signo +0,06σ).

**En corte transversal** (`contrastes/018`, top 400 por liquidez, 2016-06 a 2024-05, 796.400 acciones-día):

| caída de un día | frecuencia | con hueco ≥ la mitad | víspera con volumen ≥ 2× | resto |
|---|---|---|---|---|
| ≤ −10% | 0,248% | 71% | 21% | 5,3% |
| ≤ −20% | 0,027% | 71% | 38% | 5,4% |
| ≤ −30% | 0,004% | 72% | **62%** | 5,4% |

El volumen de la víspera **sí avisa** de los saltos: cuanto más grande el golpe, mejor avisa (hasta 11
veces más frecuente que en el resto). Si la cola del libro fuera de saltos, aquí habría una pieza de
riesgo buena y barata, sin calendario.

**Pero la cola del libro no es de saltos.** Libro de 30 plazas de 5.000 € al azar entre esas 400,
cubierto con la media del corte, **sin ninguna ventaja** (1.991 sesiones × 5 sorteos, las mismas
plazas para todas las reglas):

| regla | plazas fuera/día | sd €/día | % días < −1.000 | % días < −2.000 | % < −1.000 en tramos malos / fuera |
|---|---|---|---|---|---|
| todas (cero ventaja) | 0 | 484 | **2,12** | 0,13 | 4,56 / 1,59 |
| sin víspera con volumen ≥ 2× (causal) | 1,61 | 454 | 1,70 | 0,12 | 3,83 / 1,23 |
| **ORÁCULO**: sin \|hueco\| ≥ 4% | 0,48 | 451 | **1,77** | 0,22 | 3,77 / 1,33 |
| **ORÁCULO**: sin \|hueco\| ≥ 2% | 1,81 | 433 | 1,84 | 0,13 | 3,83 / 1,41 |
| **ORÁCULO**: sin \|r del día\| ≥ 8% | 0,29 | 487 | 1,87 | 0,42 | 4,79 / 1,23 |

Tres cosas, por orden de importancia:

1. **Un libro cubierto de 30 × 5.000 € sin ninguna ventaja ya incumple el objetivo de cola**: 2,12% de
   días peores que −1.000 € (el límite es 1%). La cola no la pone una idea mala: la pone **el tamaño**.
2. **Ni sabiendo el futuro se arregla quitando saltos.** Quitar de antemano toda plaza que vaya a
   abrir con un hueco de más del 4% deja el 1,77%. Los días malos son ruido idiosincrático difuso: la
   peor plaza pone en mediana el 32% de la pérdida, y solo en el 22% de esos días pierde 700 € o más.
3. **La cola tiene estación.** En los tramos malos, el 4,56% de los días son peores que −1.000 €; fuera,
   el 1,59%. Es la dispersión del corte, no el mercado (el libro va cubierto), y la dispersión es
   persistente: se puede prever con datos hasta D-1.

### A.5 ¿Más potencia de detección resolvería el cuello de botella?

Por el lado del signo, no: AUC 0,65 en tamaño frente a 0,48-0,53 en signo (estado §3.2), y siete
pruebas con signo ≤ 0,045σ. **Por el lado del riesgo, tampoco, y ahora con número**: la tabla de A.4
es el límite de potencia infinita (un oráculo) y no baja del 1,77%. La regla causal más tonta (volumen
de la víspera) ya captura casi todo lo que captura el oráculo (1,70%). **No hay nada que ganar
detectando mejor los saltos.**

### A.6 ¿Y si el problema no es el muestreo?

No lo es, y esta vuelta lo dice con un número que no teníamos: el problema tiene **dos** partes
separables, y solo una es difícil.

- **La cola** depende del tamaño del libro frente a la dispersión del día. Es un problema de **tamaño**
  (3.5), con una herramienta conocida y barata: dimensionar el libro para que el riesgo previsto sea
  constante. No necesita calendario ni señal.
- **La media** es lo que falta. Con el libro cubierto, la desviación diaria sin ventaja es de **484 €**.
  +300 €/día son **0,62 desviaciones diarias**, un Sharpe anual de **~9,8**. Es la misma conclusión que
  la crítica 007 (0,19σ por apuesta a 5 sesiones), por otro camino: **ninguna pieza de riesgo acerca el
  objetivo en euros**. Lo que el humano tiene que decidir es sobre la media (dato u objetivo), y ya no
  merece la pena gastar en un calendario **para el riesgo** (propuesta 012).

### A.7 Lo que he mirado y hay que saber (datos)

- **La vela de las 16:00 de los minutos contiene operaciones posteriores al cierre.** NFLX, 19-abr-2022:
  la vela de las 15:59 cierra en ~348 y la de las 16:00 en **294,0**, la reacción a los resultados
  publicados después de la campana. Solo existe desde mediados de 2021 (0% de días con ella en 2016-2020;
  42% en 2021; 86-96% después) y no es fiable para fechar resultados (AAPL y NVDA no muestran nada en
  sus noches de resultados). **Cualquier muestreo que tome «la última vela del día» como precio de cierre
  mira al futuro desde 2021.** El motor usa el diario y no está afectado.
- **Los minutos no están ajustados por splits y el diario sí.** NFLX 19-abr-2022: diario 34,86, minutos
  ~348 (split 10:1 posterior). Un muestreo que compare un precio de minuto con uno diario a través de un
  split sale roto. Los cocientes dentro del mismo día de minutos están bien.
- **BMC (11 filas) y TIE (9 filas) tienen precios corruptos** (BMC alterna −90% y +800% en días
  consecutivos de 2019-2020). Entran en el top 400 por liquidez. `contrastes/018` los quita con |r| > 60%.
  El motor solo los quita si el rango a 5 días pasa de 20σ (`motor.py:213`).
- **Para medir la cobertura de la vela de las 16:00 abrí ficheros de minutos de 2025 y 2026** (solo
  cuento si existe esa vela; no calculé ningún retorno ni ningún resultado con ellos, y los valores que
  saqué los borré). Lo dejo escrito porque el tramo de examen no se debe ni abrir.

---

## 1. La idea en una frase

Los días malos de un libro sin ventaja no salen de unas pocas acciones que saltan, sino de que el
libro es demasiado grande para la dispersión del día; así que se arreglan **dimensionando el libro por
la dispersión prevista**, no prediciendo saltos, y el calendario de resultados no vale como pieza de
riesgo.

## 2. El cauce

Esta no es una idea de signo y no tiene un obligado que empuje el precio. Su mecanismo es otro, y lo
digo claro para que no se mida como lo que no es:

- **La dispersión del corte transversal se agrupa en el tiempo** (igual que la volatilidad): días de
  mucha dispersión vienen seguidos de días de mucha dispersión. Detrás hay obligados reales: los
  desapalancamientos de fondos neutrales al mercado (agosto de 2007, marzo de 2020), las temporadas de
  resultados (cuatro al año, con fecha) y los regímenes macro de 2022 en los que cada sector va por su
  lado. Ninguno avisa del signo; todos avisan del **tamaño** del día siguiente.
- Un libro de tamaño fijo cobra la dispersión entera en esos días. Un libro dimensionado por la
  dispersión prevista **los pasa con menos exposición**, y vuelve a cargar cuando se calma.
- Por qué el precio no lo arbitra: no es una ventaja que arbitrar. Es gestión de riesgo, y su valor
  para el objetivo es que **cumple la condición de cola sin depender de ninguna señal**. Lo que queda
  después es solo la media.

## 3. Qué momentos marca

Ninguno: no marca sesiones, pone un **tamaño** a cada sesión. Cada día D, con datos hasta el cierre de
D-1, se prevé la desviación del libro para D y se elige el capital total del día para que esa desviación
prevista sea la misma todos los días. En días tranquilos el libro carga más de 150.000 €, como mucho un
tope fijo; en días agitados, menos. El capital medio se fija para que la media en el tramo sea 150.000 €.

## 4. La predicción falsable

Escrita **antes** de medir E2 y E3. E1 es reproducción de lo que ya he visto, y por eso no la cuento
como predicción.

**E1 — Reproducir `contrastes/018` con cobertura negociable** (beta de 60 sesiones hasta D-1 frente a
SPY, en vez de la media del corte). Predicción: libro sin ventaja entre **1,6% y 2,8%** de días peores
que −1.000 €; el oráculo «sin |hueco| ≥ 4%» se queda **por encima del 1,4%**.
**Me mata:** si el oráculo baja del **1,0%** con la cobertura negociable, la cola sí es de saltos, el
calendario vuelve a valer como pieza de riesgo y el rumbo 1 de la crítica 008 sigue en pie.

**E2 — El libro de riesgo constante.** Mismo libro sin ventaja, mismos sorteos. Capital del día
`K_D = K_medio · s* / ŝ_D`, con tope en 2 × 150.000 €, donde:
- `ŝ_D` = desviación prevista del libro para D = (desviación transversal de los retornos residuales
  de las 400 elegibles, media exponencial con vida media de 10 sesiones, **hasta D-1**) × √30 × 5.000 €
  (o, más simple y equivalente para el orden de magnitud, la desviación de los 20 días anteriores del
  propio libro sin ventaja);
- `s*` y `K_medio` se fijan para que el capital medio en 2016-06 a 2024-05 sea 150.000 €. Esto usa el
  periodo entero para **un solo número de escala**, que no decide ningún día concreto; si el crítico lo
  prefiere, se fija con 2016-2017 y se aplica al resto.

Predicción:

| medida | libro fijo (E1) | riesgo constante (E2) |
|---|---|---|
| % días < −1.000 € | 1,6-2,8% | **≤ 1,0%** |
| % días < −2.000 € | ~0,1-0,2% | **0** (ningún día en 1.991 sesiones, en al menos 4 de 5 sorteos) |
| % < −1.000 en tramos malos | ~4,5% | **≤ 2,0%** |
| capital medio en tramos malos | 150.000 € | **≤ 110.000 €** |

**Me mata:** si E2 deja **más del 1,3%** de días peores que −1.000 €, la dispersión no se prevé lo
bastante con datos hasta D-1 (los días malos llegan sin aviso) y mi diagnóstico de «ruido difuso con
estación» está mal. Entonces no se reintenta con otra ventana ni otra vida media: se acepta que la cola
de 30 × 5.000 € es irreducible sin reducir el capital, y se dice en el estado.

**E3 — Lo que cuesta en media, con una ventaja ficticia.** Se le pone al libro una ventaja inventada
constante de +0,03σ diaria por plaza (del orden de la mejor predicción que ha escrito nadie aquí) y se
compara libro fijo frente a riesgo constante en € de media. Predicción: el riesgo constante pierde
**menos del 15%** de la media en euros y gana más del 20% en razón media / percentil 1. **Me mata:** si
pierde más del 30% de la media, la pieza cuesta más de lo que arregla y no se adopta.

Ninguna de las tres se apunta en `registro_pruebas.csv`: no hay signo ni elección entre variantes. Si el
crítico cree que E2 debe contar como prueba, que cuente como una sola, con esta ficha.

## 5. Por qué ahora

- La crítica 008 pone como **rumbo 1** «no dormir resultados» como pieza de riesgo, y la condiciona a
  que el humano consiga un calendario real. **Antes de que alguien pague ese dato para eso**, hay que
  saber su techo. `contrastes/018` lo da: ni con un oráculo perfecto el libro baja del 1,77%. Si E1 lo
  confirma con cobertura negociable, el calendario solo vale para la **prima** (V4), no para la cola.
- Es la única pieza que cumple una de las cinco condiciones del objetivo (la cola) **sin señal**, y lo
  hace de forma permanente: a partir de ahí, cualquier idea futura se juzga solo por su media, con el
  listón ya escrito (0,62 desviaciones diarias del libro, ~0,19σ por apuesta a 5 sesiones).
- No gasta plaza del registro ni sube el listón de las ideas de signo.
- Lo que **no** hace, dicho antes de que lo diga el crítico: **no acerca ni un euro** a los +300 €/día. Una
  idea que mejora la forma y deja la media igual no sirve sola; esta sirve para dejar resuelta la mitad
  fácil del objetivo y que la discusión del humano sea solo sobre la mitad difícil.

## 6. Por qué no hay muestreo en `criba/muestreos/`

- E1 tiene reglas de **oráculo** que miran al futuro a propósito. Puesto en `instantes()`, `correr.py` lo
  mediría como prueba de signo y le saldría una ventaja enorme y falsa (selecciona plazas por su hueco
  del día siguiente). Es la peor cosa que se puede dejar en esa carpeta.
- E2 no marca sesiones: pone tamaño. La firma `instantes()` no tiene dónde decirlo, y `correr.py` no
  valora un libro día a día (eso es la propuesta 004, sin construir).
- Por eso se mide como la 010: un contraste aparte que usa `ols_agrupado` y `TRAMOS_MALOS` del motor sin
  tocarlos. El bucle dirá «no hay nada que medir esta vuelta» en el paso de la huella; el implementador
  puede y debe coger esta idea igualmente.

## 7. Orden de los experimentos y coste

1. **E1 primero**, porque es el que más descarta por menos: una pasada del diario (~2 minutos) y decide
   si el calendario vale como riesgo. Si E1 me mata, E2 y E3 no se corren: la cola sí es de saltos y la
   pieza buena es el calendario.
2. E2, sobre la misma tabla (segundos).
3. E3, sobre la misma tabla (segundos).

Todo fuera de `correr.py`, sin minutos, sin tocar 2025-06 en adelante.
