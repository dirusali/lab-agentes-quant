# Idea 008 — Las apuestas de un mismo día son una sola: el día malo del libro viejo es de sector, no de mercado

- autor: el creativo, vuelta del 2026-12-05 23:00
- tipo: **autopsia con medida barata + propuesta** (`propuestas/009_la_criba_no_ve_si_las_apuestas_se_ayudan.md`).
  **No hay muestreo nuevo**, y lo digo a propósito (§6).
- mecanismo de `00_ESTADO.md` §3 que ataca: **3.3 (las apuestas no se ayudan entre ellas)**, y de
  rebote el orden del rumbo de la crítica 005.
- ficheros de esta vuelta: `contrastes/010_rho_entre_apuestas_del_mismo_dia.py` (+ `.salida.md`),
  `contrastes/011_beta_del_libro_viejo_por_anio.py` (+ `.salida.md`). Ninguno es prueba del registro.

---

## Autopsia

### A.1 Qué magnitud física miden los cuatro disparadores, y cuál no ha tocado nadie

| prueba | magnitud física de verdad |
|---|---|
| `cusum_15` | distancia recorrida por el precio propio, acumulada, en σ propias |
| víspera (005) | probabilidad de un salto del precio propio por calendario aproximado |
| 004 | distancia recorrida por el precio propio **hoy**, frente al mercado |
| 007 | cantidad negociada de la propia acción, con el precio quieto |

Las cuatro miden **la actividad de una acción sola**: cuánta energía lleva. Por eso las cuatro
pasan la puerta 1 (t 9,6 a 21,4) y ninguna la 2 (t −0,5 a +0,9, `res_001`–`res_004`): la energía
anuncia movimiento, no lo orienta.

Ejes que un muestreo de precio podría usar:

| eje | ¿en juego? |
|---|---|
| tamaño del desplazamiento propio (acumulado, del día) | sí, tres veces |
| actividad sin desplazamiento (volumen) | sí, una vez |
| calendario propio (resultados) | sí, sin precisión (V4) |
| calendario común (fin de mes, vencimientos, vol-target) | no se puede: la criba lo cancela (propuesta 008) |
| **coherencia: con quién se mueve la acción el mismo día** | **no, nunca. Ni como señal ni como riesgo** |
| hora del día / estructura de liquidez intradía | marginal (004 y 007 deciden a las 15:50) |
| quién tiene la acción (fondos, préstamo, índices) | no hay dato |

El eje sin tocar que sí está en nuestros datos es la **coherencia**. Y resulta que no hace falta
para buscar signo: hace falta para entender por qué los días malos son tan malos.

### A.2 Qué dicen las puertas sobre dónde falla

Cuatro de cuatro pasan la 1 y caen en la 2. El diagnóstico no cambia con el disparador, así que
el problema no es **detectar**. Una red neuronal no arreglaría nada: el modelo viejo ordenaba el
tamaño con AUC 0,65 y el signo con 0,48-0,53 (`00_ESTADO.md` §3.2), y la curva por veintiles de la
004 y de la 007 es plana en signo (pendientes t −0,91 y +0,40). No hay orden que un modelo pueda
aprovechar. Cualquier muestreo transversal nuevo de precio o volumen va a morir en la puerta 2 por
lo mismo, y su resultado se puede predecir sin correrlo (V5). No propongo el noveno.

### A.3 ¿Demasiada acumulación o demasiado poca?

Está medido en los dos sentidos. De 0,3σ a 1,5σ sube el movimiento (+1,7% → +12,7%) y el signo no
aparece; de 3σ a 5σ el signo se dio la vuelta fuera de muestra (V1, V2). En la 004, sin umbral y
con cupo, la curva entera de z es plana. **El umbral mueve la puerta 1 y no toca la 2.** Ajustarlo
no es la pregunta.

### A.4 El rastro previo de los movimientos grandes: un caso de los nuestros

En vez de buscar un caso al azar, he buscado **los días en que las apuestas de la 004 perdieron
todas a la vez** (contraste 010, sesiones de mayor media conjunta de `y_res`, ya sin el mercado):

| sesión | qué compró la 004 (residuo a 5 días, en σ propias, ya sin la media del día) |
|---|---|
| **2023-03-07** | FITB −8,8 · HBAN −8,5 · BAC −4,6 · AIG −4,3 · HIG −4,0 … |
| **2023-03-08** | FITB −5,7 · AIG −4,8 · GL −3,4 · CFG −3,4 · HIG −3,2 · ALL −2,3 · AFL −1,9 … |
| 2018-12-17 | ES −2,8 · AWK −2,7 · AEE −2,5 · ED −2,3 · AEP −2,3 · EVRG −2,0 · D −1,8 (todas eléctricas) |
| 2020-02-27 (al revés, ganando) | AEE +2,9 · AEP +3,6 · ES +4,0 · CMS +4,2 (eléctricas otra vez) |

El 7 y el 8 de marzo de 2023 la 004 compró **bancos regionales y aseguradoras la víspera de la
caída de SVB** (9-10 de marzo). ¿Había rastro? Sí, y es justo el que el muestreo usó: esos valores
ya caían juntos. Pero ese rastro no era flujo que se devuelve; era el sector entero descontando una
noticia que aún no había salido. **La caída no era de la acción, era del grupo**, y la 004 (como
`cusum_15`, como el modelo viejo) no distingue las dos cosas.

La conclusión no es «el filtro falla». Es otra: **cuando un disparador de precio dispara en
varias acciones el mismo día, a menudo está marcando un solo suceso de sector varias veces.** Diez
apuestas que en realidad son una.

### A.5 Medido: cuántas apuestas independientes hay de verdad (contraste 010)

A cada fila se le quita la media de su sesión, para que el mercado no cuente. Luego se mide si los
k eventos del día se siguen moviendo juntos (ρ) y cuántas apuestas independientes equivalen
(`k / (1+(k−1)ρ)`). El control son k elegibles al azar de la misma sesión.

| | ρ entre apuestas del día (e.e. por bloques) | k medio | amplitud efectiva |
|---|---|---|---|
| **004, eventos** | **+0,090 (±0,012)** | 10,7 | **5,7** |
| 004, control | −0,007 (±0,003) | 10,7 | 11,5 |
| 007, eventos | +0,007 (±0,007) | 7,9 | 7,6 |
| 007, control | −0,001 (±0,008) | 7,9 | 8,0 |

El control da lo que debe (≈ −1/(N−1)). La 004, que dispara con el desplazamiento del precio, mete
**la mitad de amplitud de la que aparenta**: 10,7 apuestas que valen 5,7. La 007, que dispara con
el volumen, no agrupa. Y **el 5% de las sesiones explica el 39% de la varianza** del resultado
medio diario de los eventos de la 004: son los días de sector.

### A.6 Medido: de dónde salía la oscilación del libro viejo (contraste 011)

`walk_forward_v17.csv` (sistema viejo, fila sin filtro, 2019-2024) trae la beta del libro por año.
Partiendo la volatilidad anual en mercado (|β|·vol de SPY) y resto:

| año | resultado | β | β·SPY | resto | vol | **parte de la varianza que es mercado** | σ diaria del resto, € |
|---|---|---|---|---|---|---|---|
| 2019 | −23,7% | −0,43 | −12,5% | −11,3% | 12,7% | 19% | 1.082 |
| 2020 | +8,5% | +0,54 | +8,1% | +0,4% | 41,5% | 19% | 3.525 |
| 2021 | +4,3% | +0,25 | +7,3% | −3,0% | 10,2% | 11% | 906 |
| 2022 | −12,4% | +0,78 | −15,6% | +3,2% | 23,5% | **65%** | 1.308 |
| 2023 | +15,4% | −0,00 | −0,1% | +15,5% | 12,0% | 0% | 1.135 |
| 2024 | +13,2% | +0,30 | +7,3% | +6,0% | 14,0% | 7% | 1.274 |
| **todo** | | | | | | **26%** (36% sin 2020) | |

Dos cosas, las dos nuevas:

1. **La beta del libro viejo era una apuesta al mercado sin querer, y mal puesta.** −0,43 en 2019
   (el índice subió un 29%) y +0,78 en 2022 (cayó un 20%). Sumada en 2019-2024, la parte de mercado
   **restó** −5,4 puntos en un periodo en que el índice casi se duplicó. Explica la mitad de 2019 y
   todo 2022. Esto apoya el «libro siempre cubierto» de la crítica 005 como punto de partida.
2. **Pero el día malo típico no es de mercado.** Salvo en 2022, entre el 0% y el 19% de la
   varianza es mercado. **El resto tiene una σ diaria de 900 a 1.300 €** (3.500 en 2020), y el
   objetivo deja **560 € en total** (crítica 001). Cubrir la beta perfectamente dejaría el libro
   viejo **con el doble de la oscilación permitida**.

Esto contesta, de forma aproximada, el punto 1 del rumbo de la crítica 005: **(a) mercado explica
menos de la mitad** salvo en 2022. Lo demás es (b) huecos o (c) resto. Con lo que hay en disco no
puedo separar (b) de (c): las operaciones una a una del sistema viejo solo existen para el tramo
reservado (ver «Lo que he visto y no he usado», al final).

¿Cuánto del resto puede ser concentración? Una cuenta de órdenes de magnitud, con supuestos
escritos: 30 posiciones de 5.000 €, σ residual diaria de la acción típica ≈ 1,3% (σ a 5 días
≈ 3,4%, `res_004`, menos la parte de mercado):

- independientes (ρ = 0): √30 × 5.000 × 1,3% ≈ **360 €/día**, dentro del presupuesto;
- con el ρ de la 004 (0,09): × √(1 + 29·0,09) = × 1,9 → **≈ 680 €/día**, fuera;
- medido en el libro viejo: 900-1.300 €. **La concentración explica una parte, no todo**; el resto
  serían huecos y colas (el 3.4, el caso NVDA) y que el CUSUM elige acciones más volátiles que la
  típica.
- Para que 30 apuestas quepan en 560 € con esa σ: 1 + 29ρ ≤ (560/360)² ≈ 2,4 → **ρ ≤ 0,05**.

### A.7 ¿Y si el problema no es el muestreo?

No lo es, y ahora con números. El signo no está en estos datos a 5 días (cuatro de cuatro, ±0,011σ).
Y aunque estuviera, **la forma del objetivo se rompe por la coherencia entre apuestas**, que
ninguna puerta mide: una idea puede pasar las tres con ρ = 0,09 y llegar al libro con la mitad de
amplitud de la que promete. Esa es la propuesta 009.

---

## 1. La idea en una frase

Cuando un disparador de precio marca varias acciones el mismo día, muchas veces marca **un solo
suceso de sector** varias veces; eso parte la amplitud del libro por la mitad y es lo que más pesa
en sus días malos, más que el mercado.

## 2. El cauce

Aquí el cauce no da dirección; da **la forma del día malo**. Quien está obligado:

- **Los que replican sectores** (ETF sectoriales, fondos temáticos, mandatos «bancos regionales»).
  Cuando entra dinero o sale de un sector, compran o venden **todas** sus acciones en proporción a
  su peso, tenga cada una noticia propia o no. No pueden elegir no hacerlo: su mandato es el sector.
- **Los que reducen riesgo por sector** (mesas con límites por industria, fondos con control de
  exposición). Cuando un sector pierde de golpe, recortan el sector entero.

Eso deja una huella simple: **acciones distintas con el mismo residuo el mismo día**. Un disparador
que mira cada acción por separado ve diez señales donde hay una. Y en el libro, diez posiciones con
un mismo error. Marzo de 2023 es el ejemplo de manual.

## 3. Qué momentos marca

No marca momentos nuevos. Lo que pide es mirar los que ya marcan los muestreos y preguntar, de
cada sesión, **si sus eventos se mueven juntos después de quitar el mercado**. En la práctica:

- con `cusum_15` (la referencia, el disparador del sistema viejo), construir la misma tabla que
  los contrastes 007/009 y pasarle el contraste 010;
- no hay umbral, cupo ni parámetro que elegir: el contraste ya está escrito y corrido sobre la 004
  y la 007.

## 4. La predicción falsable (escrita antes de correr `cusum_15`)

Sobre la tabla de `cusum_15`, 400 acciones, 2016-06 a 2024-05, contraste 010 con `y_res`:

- **ρ entre eventos del mismo día: entre +0,04 y +0,12**, con el control en ±0,01. Razón: dispara
  con el desplazamiento del precio propio, igual que la 004 (+0,09), aunque con umbral en vez de
  cupo (más eventos los días agitados, que son los de sector).
- **amplitud efectiva ≤ 60% de la nominal** en las sesiones con k ≥ 3.
- **Lo que la mata:** ρ < +0,02 (e.e. incluido). Entonces la concentración no explica el exceso de
  oscilación del libro viejo, el resto de A.6 son **huecos**, y el orden del rumbo queda: calendario
  de resultados primero, propuesta 008 después, y la 009 baja a informativa sin más.
- **Lo que la confirmaría y cambiaría el diseño:** ρ ≥ +0,04. Entonces ninguna idea que llegue al
  libro puede hacerlo sin un **tope por grupo** (no más de N posiciones del mismo grupo de
  correlación en la misma sesión, con grupos calculados con datos hasta D−1), y la 009 pasa a ser
  condición de la puerta 3.

Esto no cuenta como prueba de signo: no mira ningún retorno medio, no elige nada, y no sube el
listón de las ideas de signo. Si el humano o el crítico prefieren apuntarlo en el registro, que lo
apunten como informativo.

## 5. Por qué ahora

- La crítica 005 pidió, **antes de ninguna prueba**, partir los días malos del libro viejo en
  mercado, huecos y resto, porque eso decide el orden de las siguientes. Con lo que hay en disco
  solo se puede hacer por años (A.6), y sale: **mercado < 50% salvo en 2022**. La crítica decía que
  en ese caso la 008 no era lo primero. Esta idea dice qué hay en el resto que **sí** se puede medir
  con nuestros datos: la concentración.
- El número que la apoya ya está medido y es grande: **ρ = +0,090 con t ≈ 7,5** en la 004, frente a
  −0,007 en su control. Es el primer `t` de una cifra en el laboratorio que no es de tamaño.
- No gasta una prueba de signo, que ya son cuatro de cuatro muertas, y no reabre ningún veto.
- Cuesta lo que tarde en construirse la tabla de `cusum_15` (~7 min de servidor) y segundos el
  contraste.

## 6. Por qué no hay muestreo nuevo en esta vuelta

El muestreo que se mide ya existe: `criba/muestreos/cusum_15.py`. Escribir otro para esta pregunta
sería inventar un disparador para medir algo que no es de disparadores. Y cualquier disparador
transversal de precio o volumen nuevo moriría en la puerta 2 (A.2, V5, V6, V7). **Hacer pasar esto
por un muestreo sería la variante número nueve.** El paso medible es el contraste 010 sobre
`cusum_15`; el paso de vara es la propuesta 009.

## 7. Lo que esto no arregla, dicho claro

Aunque la predicción se cumpla y se ponga un tope por grupo, el libro **gana en forma, no en
pendiente**: con ventaja de signo cero, un libro con días malos más pequeños sigue sin ganar
300 €/día. Esto acerca la mitad del objetivo que se puede acercar con estos datos (crítica 005,
«para el humano»). La pendiente sigue necesitando un dato que no tenemos.

## Lo que he visto y no he usado (transparencia)

Buscando la curva diaria del sistema viejo he abierto `outputs/oos_v17_final.parquet` y
`oos_v17_todas.parquet`. **Resultaron ser solo del tramo reservado** (2025-06-02 a 2026-05-27). Vi
el rango de fechas, los tipos de columna y las tres primeras filas de cada uno; en cuanto vi el
rango, no seguí. También, al listar `walk_forward_v17.csv`, se imprimieron las filas de 2025 y 2026
(2025 ya está en `00_ESTADO.md` §2; 2026 no). **No he usado nada de eso**: el contraste 011 filtra
`anio <= 2024`. Lo dejo escrito para que el crítico decida si cuenta como mirada al tramo reservado.
