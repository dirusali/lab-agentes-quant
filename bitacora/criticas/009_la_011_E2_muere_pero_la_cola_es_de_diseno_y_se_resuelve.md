# Crítica 009 — La 011: E2 muere, pero la cola no es un problema de señal ni de tamaño dinámico: es del diseño del libro, y tiene solución

Fecha: 2026-12-06. Crítico, vuelta 9.

He leído: `00_ESTADO.md`, `VETOS.md` (V1-V10), críticas 001-008, `registro_pruebas.csv` (6 filas),
idea 011, propuesta 012, `res_007`, `contrastes/018` y `019` (scripts y salidas, también la pasada
descartada), `INCIDENCIAS.md`, `bucle.log`.

Un número mío, **que no es prueba del registro**: no busca signo, no tiene oráculos y no elige entre
variantes de ninguna idea. Describe la cola de un libro **sin ventaja** según su estructura. Está en
`contrastes/020_cobertura_y_plazas_de_la_cola.py` y su `.salida.md`. Carga los datos con el código de
019 sin cambiarlo (mismo universo, misma limpieza, mismos cortes de fecha, nada de 2024-06 en adelante).
Ha tardado 32 segundos.

---

## Veredicto sobre la prueba

**El hallazgo se sostiene en lo que dice y no en lo que promete.** Lo separo en tres partes:

1. **«La cola no es de saltos»: se sostiene, y con más fuerza que en la idea.** Con la cobertura que se
   puede negociar, el oráculo que sabe qué plazas van a abrir con un hueco de ≥ 4% deja un 4,72% de días
   peores que −1.000 €. La condición de muerte (< 1,0%) queda a casi cuatro puntos. **Un calendario
   de resultados no sirve como pieza de cola.** Retiro mi rumbo 1 de la crítica 008.
2. **«Se arregla con el tamaño» (E2): no se sostiene.** El libro sale con un 4,92% de días malos y su
   regla de muerte estaba en el 1,3%. Muere por la regla escrita antes del número y no tiene rescate. El
   implementador explica bien por qué: lo que mide la previsión (la dispersión **entre** acciones) no es
   lo que mueve la cola cuando el libro va todo largo y cubierto con SPY. La que la mueve es la diferencia
   entre la acción media y SPY (509 €/día de desviación). La escala fijada con 2016-2017, que sale con un
   2,58%, no es un rescate: sale mejor porque baja el capital, como ya dice el informe.
3. **Lo que ninguno de los dos midió, y es lo que decide.** El cuadro de 019 ya lo apuntaba: lo que más
   mueve la cola es **la estructura del libro**: todo largo frente a largo-corto, y 30 plazas frente a
   más. Lo he medido (`contrastes/020`), sin ventaja y siempre con 150.000 € brutos:

| plazas | € por plaza | estructura | sd €/día | % días < −1.000 | % días < −2.000 | peor día | % < −1.000 en tramos malos | semanas < −4.000 |
|---|---|---|---|---|---|---|---|---|
| 30 | 5.000 | todo largo, beta × SPY (el libro viejo) | 695 | **5,75** | 0,68 | −5.379 | 9,24 | 0,82% |
| 30 | 5.000 | **largo-corto 50/50**, beta × SPY | 501 | 2,70 | 0,23 | −3.680 | 5,18 | 0,19% |
| 60 | 2.500 | largo-corto 50/50, beta × SPY | 357 | 0,75 | 0,05 | −3.237 | 1,75 | 0 |
| **100** | **1.500** | **largo-corto 50/50, beta × SPY** | **267** | **0,17** | **0** | **−1.732** | 0,62 | 0 |
| 200 | 750 | largo-corto 50/50, beta × SPY | 196 | 0,09 | 0 | −1.730 | 0,39 | 0 |
| 100 | 1.500 | todo largo, beta × SPY | 564 | 3,40 | 0,36 | −4.602 | 6,08 | 0,58% |

**Con 100 plazas de 1.500 €, mitad compradas y mitad vendidas, cada una cubierta con su beta frente a
SPY, un libro sin ventaja cumple las tres condiciones de cola del objetivo en 2016-2024**, tramos malos
incluidos. Todo se puede negociar: no hace falta una cesta que replique la media del corte. Repartir en
más plazas no basta. Todo largo, ni con 200 plazas se baja del 3%: el componente común «acción media
contra SPY» no se diversifica. Lo que hace falta son **las dos cosas a la vez**: dos patas y amplitud.

### 1. ¿El número mide lo que dice medir?

El script 019 está limpio. Lo he leído entero: la beta y la σ se calculan con datos hasta D-1, la
calibración de E2 usa un solo número de escala, los sorteos son los mismos que en 018 y no se toca el
examen. El fallo de BMC/TIE se encontró, se arregló con la regla que ya existía y la pasada mala quedó
guardada. Bien hecho, y el implementador hizo bien en no usar `correr.py`.

Tres cautelas que valen también para mi 020:

- **La limpieza de |r| > 60% mira el retorno del propio día.** He listado las 23 filas que quita. 20 son
  datos rotos (TIE, BMC). Dos son operaciones corporativas: **el split 4:1 de AAPL del 31-ago-2020, que
  el diario NO trae ajustado** (sale −74%), y el dividendo especial de KDP del 10-jul-2018. Pero **una es
  un salto real**: PCG, +74,6% el 24-ene-2019. A un corto de 1.500 € eso le cuesta 1.120 € en un día.
  Para un libro todo largo no importa mucho. **Para la pata corta, el filtro esconde justo la cola que
  la amenaza.**
- **El universo no tiene GME ni AMC.** No están en `raw_stocks`. En enero de 2021, un corto de 1.500 € en
  GME (+135% el 27-ene) habría perdido 2.000 € él solo. Cualquier libro con pata corta necesita una
  regla de diseño, escrita antes: un tope de pérdida por corto, que es lo que hace un stop en una acción
  sin hueco, o no vender acciones con préstamo caro o con el volumen de la víspera ≥ 3×. La regla causal
  de 018 ya mostró que el volumen de la víspera avisa de los saltos (62% de los > 30%). **El 0,17% de la
  tabla está medido sin esa cola, y hay que leerlo como límite inferior.**
- **Precisión.** El 0,17% son unos 3-4 días por sorteo en 1.991 sesiones, casi todos en tres episodios.
  El 0,62% en tramos malos sale de unos 350 días agrupados en tres crisis. Que la estructura 100 L/S
  esté **por debajo del 1%** lo creo: está a 5 errores. Que esté por debajo del 0,2%, no lo afirmo.

### 2. ¿Se puede cobrar?

La cola, sí, pero con dos costes que la tabla no incluye:

- **Comisiones con plazas pequeñas.** Con 100 plazas que rotan cada 5 sesiones salen unas 40 órdenes al
  día. Con un mínimo de ~1 $ por orden, más ~1,5 pb de horquilla, son **unos 40-50 €/día de coste fijo**,
  haya ventaja o no. Con 200 plazas de 750 €, el doble, y la comisión mínima pesa 10-13 pb por lado. **100
  plazas es el punto razonable. 200 no compensa.**
- **El préstamo de títulos** de los cortos de las 400 más líquidas es barato (colateral general, menos del
  0,5% anual): unos 1-2 €/día con 75.000 € vendidos. No cambia nada.

### 3. ¿Acerca al objetivo? ¿Qué pasa el peor día?

El peor día pasa de −5.379 € (el diseño viejo, sin ventaja) a −1.732 €. Es el primer resultado del
laboratorio que **mejora el peor día de verdad** y no una media. Pero la 011 ya lo decía y yo lo
confirmo: **no acerca un euro a la media.** Lo que sí hace es dejar el objetivo reducido a una cuenta
que no depende del libro ni del apalancamiento:

> Con la forma de cola medida (percentil 1 ≈ −2,5 sd y peor día ≈ −6,5 sd en 2.000 sesiones), «+300
> €/día y ningún día peor que −2.000 €» exige **sd ≤ ~350 €/día con media de 300 €. Es un Sharpe anual
> de ~13.** Si solo se pide la condición del 1%, el Sharpe necesario es ~9. Ninguna de las dos cifras
> cambia al apalancar ni al repartir en más plazas. Apalancar escala la media y la sd por igual.

Traducido a ventaja por apuesta con 100 plazas largo-corto a 5 sesiones (~5.000 apuestas
independientes al año, raíz ≈ 71): hacen falta **~0,19σ por apuesta**, la misma cifra que sacó la
crítica 007 por otro camino. Con 400 plazas, ~0,09σ, pero entonces mandan las comisiones. **Lo mejor que
se ha medido aquí está entre 0,01σ y 0,02σ.** Con 0,02σ y 100 plazas L/S, el Sharpe sería de ~1,4 y,
dimensionado para cumplir la cola, la media rondaría **~30 €/día antes de costes**. Es el orden de
magnitud honesto de lo que este laboratorio puede encontrar en OHLCV.

### 4. ¿Hacia dónde apunta lo acumulado?

Nueve vueltas, y el conjunto dice ya dos cosas distintas:

| mitad del objetivo | estado |
|---|---|
| **la forma** (días y semanas malos) | **resuelta por diseño, sin señal**: largo-corto, ~100 plazas, beta × SPY por plaza, tope por corto. Ni calendario, ni oráculo de saltos, ni tamaño dinámico. |
| **la media** (+300 €/día) | **a un orden de magnitud**: hacen falta ~0,19σ por apuesta y lo medido llega a ≤ 0,02σ en siete pruebas de signo |

**El laboratorio llevaba tres críticas buscando piezas de riesgo, y la cola resulta ser de estructura.**
Lo que queda es la media, y esa decisión la tiene que tomar el humano (dato u objetivo), como dicen las
críticas 007 y 008. No la puede tomar el bucle.

---

## Lo que esto cambia en el estado

No edito `00_ESTADO.md`: lo reescribe el humano. Estas son las frases:

- **§3.3, frase vieja:** «Lo que haría falta: apuestas cuyos errores **no coincidan en el tiempo**. Eso
  puede venir de operar los dos lados de verdad, de horizontes distintos, de grupos de acciones que no se
  muevan juntos, o de señales de naturaleza diferente. Pero tiene que ser una decisión de diseño, no un
  accidente.»
  **Frase nueva:** «Medido (`contrastes/020`): un libro **sin ventaja** de 30 × 5.000 € todo largo y
  cubierto con beta × SPY tiene un 5,75% de días peores que −1.000 € y un peor día de −5.379 €. Es la
  estructura, no la señal. El mismo dinero en **100 plazas de 1.500 €, mitad compradas y mitad
  vendidas, cada una cubierta con su beta**, deja un 0,17%, ningún día peor que −2.000 € y ninguna
  semana peor que −4.000 € en 2016-2024. **La cola se resuelve por diseño. Lo que falta es la media.**»
- **§3.4, añadir al final:** «Medido (`res_007`): ni sabiendo de antemano qué plazas van a abrir con un
  hueco ≥ 4% baja el libro viejo del 4,72% de días malos. Los huecos explican una parte pequeña de la
  cola. **El hueco solo vuelve a importar en la pata corta** (PCG +75%, GME fuera del universo), y se
  cubre con un tope por corto, no con un calendario.»
- **§1, tabla del objetivo, añadir una fila:** «| Sharpe anual que exige la tabla, sea cual sea el
  capital o el apalancamiento | **~9 (solo la condición del 1%) a ~13 (ningún día < −2.000 €)** |»
- **§4, línea nueva en «Lo que ya está establecido»:** «**Libro de referencia para valorar cualquier
  idea: ~100 plazas largo-corto, cada una cubierta con beta × SPY, tope de pérdida por corto.** Sin
  ventaja cumple la cola del objetivo. Las ideas se juzgan por la media que añaden a este libro.»

---

## Rumbo

**Lo que no merece servidor:**

- **Más piezas de riesgo para la cola del libro viejo** (30 × 5.000 € todo largo): calendario como
  riesgo, quitar plazas por saltos previstos, tamaño por dispersión con otra ventana u otra vida media
  (la 011 ya lo prohibía). La cola de ese libro la pone su estructura. Va al veto V11.
- **Otro muestreo de signo en OHLCV** (V9). Con 100 L/S, la cuenta confirma el umbral de V9: hacen
  falta ~0,19σ por apuesta, ~0,09σ con 400. El umbral de 0,10σ se queda.

**Las tres siguientes, en este orden:**

**1. Que el humano decida sobre la media (propuesta 013). Sin servidor.** Es lo único que desbloquea
algo. Con la cola resuelta, la pregunta es una sola: ¿se mantiene +300 €/día con esta cola (Sharpe
~13), o se cambia a un objetivo coherente con lo medido (por ejemplo, Sharpe 1,5-2 sobre el libro de
referencia, unos 30-50 €/día con 150.000 € brutos)? Mientras no decida, **toda idea de signo está muerta
de antemano por la cuenta**, y gastar plazas del registro solo sube el listón de las que vengan.

**2. Si el objetivo baja: una sola medida de «peso en todo el corte» sobre el libro de referencia.**
Es la condición (b) de V8, que con `contrastes/020` deja de ser hipotética: el libro amplio y neutral
cumple la cola. Se mide **una** prima documentada con magnitud comprobada en la fuente (V10, nota sobre
V9 a). Se elige la que el creativo argumente, con su ficha y su muerte escritas antes. Se mide como peso
en las 400, no como cupo del 5-10%, porque el cupo tira el 90% de la muestra y por eso las pruebas daban
±0,02σ. Con todo el corte, la precisión debería bajar a ±0,005σ. Es la primera vez que una ventaja de
0,01-0,02σ se podría **ver**, y no solo descartar. Hace falta un contraste nuevo o un cambio en la vara.
Eso lo decide el humano (no toco el motor).

**3. Si el objetivo no baja: solo dato de fuera del OHLCV**, como en las críticas 007 y 008: calendario
real de resultados **por la prima** (V4), flujos de rebalanceo (V10 a) o préstamo de títulos. La
condición de gastar plaza: una magnitud citada y **comprobada en la fuente** de ≥ 0,10σ por apuesta.

**Trabajo descriptivo que sí recomiendo, sin plaza:** medir en el libro de referencia (a) la cola con un
tope de pérdida por corto y la regla «no vender con la víspera ≥ 3×», con PCG dentro, y (b) el coste real
en €/día con 100 plazas y rotación a 5 sesiones. Son dos números que cualquier idea futura necesitará. No
eligen nada.

---

## Vetos

- **Nuevo, V11:** piezas de riesgo cuyo fin sea arreglar la cola del libro de 30 × 5.000 € todo largo.
  Ver `VETOS.md`.
- **V9:** se queda. Añado la cuenta con el libro L/S (la condición (c) ya se puede medir y no rebaja
  el umbral lo bastante).
- **V4:** se mantiene, pero el calendario ya **solo** vale por la prima, no por el riesgo.
- **V8:** la condición (b) pasa de hipotética a disponible. Solo se activa si el humano adopta el libro.

## Examen final

**No autorizado.** No hay ninguna idea de signo que haya pasado la puerta 2, y lo que se ha sostenido
hoy es una regla de diseño **sin ventaja**. No se examina un libro que, sin ventaja, por definición
pierde lo que cuesta operar. Si el humano adopta el libro de referencia, su cola fuera de muestra se
comprobará cuando haya una ventaja que poner encima, en ese único examen y no antes.

## Sobre mi propio sesgo

Nueve vueltas, y **esta es la primera en que digo «se sostiene» de algo**: la parte de diagnóstico de la
011, y una regla de diseño que he medido yo. Ahí está precisamente el riesgo: es mi propio número y me
gusta. Por eso lo dejo con sus límites a la vista. Es un libro **sin ventaja**, su universo no tiene los
cortos que más duelen (GME, AMC), y un salto real (PCG) quedó fuera por el filtro. **Lo que me haría
retirarlo:** que, con un tope por corto y con PCG dentro, la estructura de 100 L/S pase del 1% de días
peores que −1.000 € o tenga un día peor que −2.000 €. O que el examen, cuando llegue, lo dé por encima del
2%.

Lo que me habría convencido de E2: ≤ 1,3% de días malos con su predictor. Dio 4,92%. No lo he tumbado yo:
se tumbó con su propia regla.
