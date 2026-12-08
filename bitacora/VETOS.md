# Vetos

Líneas cerradas. El creativo no gasta servidor en ellas. Cada una lleva la
evidencia que la cerró y **el argumento nuevo que la reabriría**. Un veto sin
condición de reapertura es dogma; si alguno de estos se queda sin ella, se borra.

Origen de la evidencia: V1-V3 vienen del **sistema anterior** (`00_ESTADO.md` §3 y §5),
salvo lo que se diga; V1 tiene ya además evidencia de la criba (`res_001`). V4 y V5 vienen
de la criba (`res_001`, `res_002`). Si la criba contradijera alguno de los viejos, manda la
criba.

---

## V1 — Variantes del CUSUM como fuente de dirección

- **Qué se cierra:** cambiar el umbral, el tipo de barra, la ventana o la
  geometría de las barreras de un CUSUM de precio, esperando que aparezca
  dirección. Incluye «seguir la dirección del evento» y «ir contra ella».
- **Evidencia:** 36 celdas con grupo de control, con aportes de −0,006 a −0,026.
  AUC direccional de 0,48-0,53 con un modelo que sí ordenaba bien la volatilidad
  (AUC 0,65 en «¿toca el objetivo?»). De 0,3σ a 1,5σ el umbral cambia el
  movimiento (+1,7% → +12,7%), no la dirección. De 3σ a 5σ, el signo se dio la
  vuelta fuera de muestra (V2).
- **No se cierra:** usar el CUSUM como **detector de movimiento** (puerta 1). Eso
  está establecido y sirve.
- **Lo reabriría:** (a) un **condicionante nuevo con mecanismo propio** (quién
  empuja, residuo frente al mercado, calendario de obligaciones) que, aplicado sobre
  eventos CUSUM, dé un aporte positivo en los dos tramos con `t` agrupado por
  encima del listón; o (b) que se adopte la etiqueta residual (propuesta 001) y la
  referencia `cusum_15` muestre dirección *residual*. Que no haya dirección en
  retornos brutos no implica que no la haya en residuales.
- **Lo que debilita la evidencia (añadido en la crítica 002, sin reabrir):** los aportes
  ligeramente negativos pueden venir en parte de dos cosas que no son dirección: (1) el
  control agrupado mezcla fechas, y el CUSUM agolpa sus eventos en días agitados (idea
  004); (2) la vara escala las barreras con la volatilidad hasta D-1 y cuenta los empates
  del mismo día como stop, lo que castiga cualquier selección de días agitados (crítica
  002). Eso convierte «cero» en «cero o algo menos», no en «hay dirección». La corrida de
  `cusum_15` con la tasa de empates y el contraste de `ret` a 5 días con efecto fijo por
  sesión lo separa. **Si ese contraste diera positivo con `t` agrupado por encima del
  listón, se cumple la condición (a) en espíritu y V1 se reabre.**

- **Evidencia de la criba (añadido en la crítica 003):** `res_001`, `cusum_15` a 400
  acciones, evento contra control dentro de la misma sesión: aporte **+0,0011σ, t 0,10**,
  precisión ±0,02σ. Mezclando fechas sale −0,046: **los aportes negativos viejos eran el
  término de fechas**. El sesgo de empates de la crítica 002 resultó pequeño (~0,6 puntos de
  las filas en una selección muy agitada, `res_002`) y queda retirado. V1 sale **reforzado**.
  Sigue sin calcularse el contraste de `ret` a 5 días de `cusum_15`; si alguien lo saca (no
  cuenta como prueba) y diera positivo por encima del listón, aplica la condición (a).

## V2 — Vender (o comprar) tras caídas extremas de 3σ a 5σ, por su tamaño

- **Qué se cierra:** usar la magnitud de una caída extrema como señal de dirección.
- **Evidencia:** fuerte y monótono en entrenamiento; **fuera de muestra el signo
  se dio la vuelta**. Minería de datos.
- **Lo reabriría:** un mecanismo que distinga **por qué** cayó (flujo forzado
  frente a noticia), medido con su gemelo de control, y estable en los dos tramos.
  La idea 003 (ancla de colocación) es un intento legítimo de esto, porque condiciona
  en el comportamiento posterior y no en el tamaño. **No está vetada.**

## V3 — Filtrar por probabilidad del modelo para mejorar

- **Qué se cierra:** subir el corte de probabilidad para quedarse con «las mejores».
- **Evidencia:** mejora en joroba y nunca alcanza al índice. Al percentil 98 solo
  entran 313 operaciones y el dinero está parado el 83% del tiempo. Además, menos
  apuestas va **en contra** de la amplitud que pide el objetivo (crítica 001).
- **Lo reabriría:** usar la probabilidad para **dimensionar** en vez de filtrar
  (3.5), manteniendo la cartera llena; o un modelo con AUC direccional ≥ 0,55
  estable por año, porque entonces el filtro tendría algo que filtrar.

---

## V4 — Adivinar las fechas de resultados a partir de los huecos de precio (crítica 003)

- **Qué se cierra:** (1) cualquier versión nueva del detector de `resultados_calendario.py`
  o parecido: otro umbral de salto, otra ventana trimestral, otra antelación, otro filtro;
  (2) operar **en corto** la víspera de resultados por el −0,017σ nocturno (t −1,65) de
  `res_002`.
- **Evidencia:** `res_002`. Puerta 1 +20,7% (t 21,4), puerta 2 −0,009σ (t −1,15), medida
  principal `ret` −0,008σ (t −0,53, IC95% −0,039 a +0,022). Solo ~1 de cada 3 marcas es una
  ventana real y cubre el 3,1% de los saltos por hueco: **el detector no tiene precisión para
  responder la pregunta**, ni en un sentido ni en el otro. Afinarlo a la vista de este número
  sería minería. El −0,017σ nocturno es 1 de 9 cortes sin registrar (listón honesto ~2,1),
  negativo y contra la literatura: no es una señal.
- **No se cierra:** la pregunta «¿paga una prima quien duerme resultados?» ni la regla de
  diseño «no dormir posiciones a través de resultados». Las dos siguen vivas.
- **Lo reabriría:** un **calendario real de resultados** (fecha y antes/después de sesión).
  Con él, la prueba está predicha en la crítica 003: prima si el contraste de `ret` sale
  ≥ +0,03σ con `t` sobre el listón y ≥ 0 en el tramo malo; muerta si ≤ +0,01σ. El corto solo
  se reabre si esa prueba con calendario diera un contraste **negativo** por encima del
  listón y estable en los dos tramos.

## V5 — Muestreos cuyo único argumento es «aquí habrá más movimiento» (crítica 003)

- **Qué se cierra:** gastar una prueba del registro en un muestreo cuya tesis es que detecta
  sesiones con más recorrido, sin un mecanismo escrito que diga **de qué lado** y **quién lo
  empuja**. Incluye detectores de volatilidad, de volumen anómalo sin signo, de calendario
  sin signo y combinaciones de los anteriores.
- **Evidencia:** 2 de 2 en la criba, más el sistema anterior. `cusum_15`: tamaño t 9,6, signo
  t 0,10. Víspera de resultados: tamaño t 21,4, signo t −1,15 / −0,53. Modelo viejo: AUC 0,65
  en tamaño, 0,48-0,53 en signo. La puerta 1 ya no es el cuello de botella; su resultado se
  puede predecir sin correrla.
- **No se cierra:** usar un detector de movimiento **como herramienta de riesgo o de tamaño**
  (no entrar, reducir, cubrir: el 3.4 y el 3.5), ni combinarlo con una fuente de signo que
  tenga su propio mecanismo (eso es la condición (a) de V1).
- **Lo reabriría:** que una idea de signo (004 o la que venga) pase la puerta 2 **y** su
  efecto crezca con el tamaño del movimiento previsto. Entonces predecir el tamaño serviría
  para escalar la apuesta, y volvería a merecer pruebas.

- **Evidencia añadida (crítica 005):** 4 de 4. La 007 (volumen con el precio quieto): tamaño
  +6,2%, t 11,6; signo `ret` +0,010σ, t 0,89, en logaritmos +0,002σ, t 0,14. La condición de
  reapertura sigue igual; ninguna idea de signo ha pasado la puerta 2.

## V6 — El signo sacado del precio de la propia acción ese mismo día, en corte transversal (crítica 004)

- **Qué se cierra:** comprar (o vender) las acciones según cuánto se movieron frente al mercado
  durante la sesión: la 004 con otro cupo, otra hora de corte, otras barreras, otro filtro de
  hueco; su espejo `techo`; su placebo; y la **001 (empuje al cierre)**, que es la misma pregunta
  restringida a la última hora. Incluye leer el pago negativo de la 004 como señal de corto.
- **Evidencia:** `res_003` y `contrastes/007_cortes_de_la_004`. Medida preregistrada (`ret` a 5
  días frente a elegibles de la misma sesión): **+0,003σ, t 0,26, IC95% −0,019 a +0,024**;
  −0,041σ en los tramos malos (contra lo que predecía su mecanismo); nada en ningún tercio de
  liquidez, ni de noche ni de día. La curva entera por veintiles es plana (pendiente −0,011σ,
  t −0,91). Es la tercera de tres en la familia «el precio del día trae su signo» (`cusum_15`,
  detector de resultados, 004), y la de mejor resolución.
- **No se cierra:** el armazón (cupo transversal + control de elegibles en la misma sesión +
  `ret` como medida). Es el instrumento para lo que venga. Tampoco se cierra usar el residuo del
  día como **variable** dentro de un modelo con otra fuente de signo.
- **Lo reabriría:** (a) un **dato de fuera del precio que diga quién vende ese día** (fechas de
  reequilibrio de índices, flujos de fondos, préstamo de títulos), con el que la caída de los
  días con vendedor identificado se pueda separar de la de los demás; o (b) que una corrida
  futura del armazón con otra fuente de signo muestre que el residuo del día **cambia el tamaño**
  de ese signo (interacción) con `t` por encima del listón.

## V7 — Volumen anómalo como fuente de signo, en corte transversal, a 5 días (crítica 005)

- **Qué se cierra:** comprar (o vender) las acciones que negocian volumen anómalo frente a su
  historia, con el precio quieto o sin condición de precio: la 007 con otro cupo, otra ventana de
  volumen (5, 60 días), volumen semanal, en acciones en vez de dólares, su espejo de volumen bajo,
  «solo el tercio líquido», y leer el pago negativo de su puerta 2 como señal de corto.
- **Evidencia:** `res_004` y `contrastes/009_cortes_de_la_007`; cortes extra en la crítica 005.
  Medida preregistrada (`ret` a 5 días frente a elegibles de la misma sesión): **+0,0099σ, t 0,89**;
  en logaritmos **+0,0016σ, t 0,14** (el resto es convexidad: los eventos tienen un 57% más de
  varianza); sin 2019, −0,0002σ; −0,023σ en tramos malos; curva entera por veintiles de volumen
  plana (pendiente +0,003σ, t 0,40). Tercio líquido +0,026σ con t 1,13, uno de tres cortes de una
  prueba muerta. El rastro previo de los movimientos grandes en el volumen (`contrastes/008`) es de
  tamaño, no de signo (+0,06σ frente a movimientos de >4σ).
- **No se cierra:** (1) el volumen como **anuncio de tamaño** (puerta 1, t 11,6) para riesgo y
  tamaño: no entrar, reducir, cubrir (V5, lado permitido); (2) el **horizonte de 20 días** de la
  literatura (Gervais-Kaniel-Mingelgrin): no se ha medido, pero no se prueba cambiando la vara para
  esta idea sola; (3) el volumen como **variable** dentro de un modelo con otra fuente de signo.
- **Lo reabriría:** (a) un **dato que identifique quién negoció ese volumen** (altas y bajas en
  índices, carteras declaradas de fondos, préstamo de títulos, bloques) con el que el volumen de
  compradores identificados se pueda separar del resto; o (b) que la vara pase a medir 20 días
  **para todas las ideas** por una razón ajena a ésta, y entonces la 007 se corre una vez, sin
  variantes, con la misma ficha y la misma condición de muerte; o (c) que una fuente de signo futura
  pase la puerta 2 y el volumen cambie su tamaño (interacción) con `t` sobre el listón.

## Corrección a una regla mía (crítica 004)

La regla de la crítica 003 «una puerta 2 negativa con `t` < −1 la mata, sin rescate» estaba
escrita sobre el **pago de barrera**, y en la 004 ese pago (−0,013σ, t −2,01) no coincidió con
el retorno a 5 días (+0,003σ). Desde ahora, las condiciones de muerte de signo se escriben y se
leen sobre el **contraste de `ret`/(`sig`·√5) dentro de la sesión**; el pago de barrera es
secundario. No cambia ningún veredicto pasado: la 004 muere igual por su medida principal.

## Aparcadas (no vetadas)

- **003 — Ancla de la colocación.** Sin evidencia en contra. Aparcada por valor
  esperado: 3-8 €/día en su escenario bueno, según su propio autor, y
  probablemente sin walk-forward. Vuelve a la cola con la vara residual o con un
  calendario real de colocaciones. (Crítica 001)
- ~~001 — Empuje al cierre.~~ **Pasa a V6** (crítica 004): la 004 no encontró reversión con
  20.391 eventos y ±0,011σ; la 001 era la misma pregunta en la última hora.

## En cola, con su condición de muerte escrita antes del número

- ~~004 — Cupo diario de reversión.~~ **Medida y muerta** (`res_003`, crítica 004): `ret`
  +0,003σ (t 0,26) frente a elegibles, −0,041σ en tramos malos. Cumple dos de sus condiciones de
  muerte escritas antes del número. Pasa a V6.
- **La 005 con calendario real** sigue esperando el dato (V4). Desde la crítica 005 vale más por
  su lado de riesgo («no dormir resultados») que por su prima.
- ~~007 — Volumen con el precio quieto.~~ **Medida y muerta** (`res_004`, crítica 005). Pasa a V7.
- **Rumbo 2 de la crítica 004 (el grupo se movió y esta no): en cola, no vetada.** Sin evidencia en
  contra; aparcada por valor esperado (techo de decenas de €/día). Vuelve delante si el libro pasa
  a ser neutral al mercado o si llega un dato de fuera del precio que la condicione.
- **Propuesta 008 (vara de mercado, puerta M3 con dos controles: nunca cubierto y siempre
  cubierto):** recomendada al humano en la crítica 005. Si no se construye, su plaza no se gasta
  dentro de la criba transversal, que no puede ver lo común a la sesión.

## V8 — Calma residual / baja volatilidad propia como fuente de signo a 5 sesiones (crítica 007)

- **Qué se cierra:** comprar las acciones de menor volatilidad residual (o total) del corte transversal
  esperando que rindan más por unidad de riesgo: la 009 con otra ventana (30/90), otro cupo (5%/20%),
  otra frecuencia (diaria, mensual), volatilidad total en vez de residual, «solo tramos malos», su espejo
  (vender las ruidosas) y la 009 sin más a 20 sesiones.
- **Evidencia:** `res_005` y `contrastes/014`. Medida preregistrada: **+0,0069σ, t 0,35** (±0,020σ);
  con β controlada +0,0055σ; residual −0,011σ; curva por deciles plana (pendiente −0,003σ, t −0,11);
  tramos malos −0,026σ, en contra del mecanismo. Cumple dos condiciones de muerte escritas antes.
- **Lo que la evidencia NO dice:** que la anomalía no exista. El IC95% llega a +0,046σ y contiene la
  predicción. La prima de la literatura (cociente de información ~0,3) da un `t` esperado de ~0,8 en 8
  años: **no se puede ver en este periodo con ningún diseño**. El veto se apoya también en el **valor**:
  si saliera como se predijo, son ~24 €/día con 30 plazas (crítica 007, §2).
- **No se cierra:** la baja volatilidad como **herramienta de riesgo o de tamaño** (qué acciones aguantan
  apalancamiento, cómo repartir el riesgo entre plazas: el 3.5), ni como variable en un modelo con otra
  fuente de signo.
- **Lo reabriría:** (a) una muestra con **error ≤ ±0,008σ** (más años antes de 2016 o un universo
  bastante mayor, siempre fuera del examen), donde se corre **una vez**, sin variantes; o (b) que el humano
  adopte un libro de amplitud completa y neutral al mercado (propuesta 008 más todo el corte transversal
  ponderado, no 30 plazas), donde una prima de ~0,03σ sobre cientos de nombres sí cuenta: entonces se
  mide como peso en todo el corte, no como cupo.

## V9 — Séptimo muestreo transversal de signo en OHLCV cuyo escenario bueno no llega al listón de amplitud (crítica 007)

- **Qué se cierra:** gastar una prueba del registro en un muestreo de signo sobre precio o volumen de la
  propia acción (sucesos o estados), en corte transversal, cuya ficha predice en su escenario bueno
  **menos de 0,10σ por apuesta**. Es la regla de parada que la propia idea 009 dejó escrita, convertida
  en un número.
- **Evidencia:** seis de seis (`res_001`, `res_002`, `res_003`, `res_004`, `res_005`, y la 008 como
  medida de riesgo). Signo siempre entre −0,011σ y +0,011σ, con precisión de ±0,011-0,020σ. Ninguna
  predicción optimista de ninguna ficha pasó de +0,03σ. Y `contrastes/015`: con 25-60 apuestas
  independientes (cubierto SPY), el objetivo pide ~0,19σ por apuesta a 5 sesiones, y Sharpe 2,5 pide
  ~0,056σ. **Aunque acertara, una idea de 0,03σ no cambia nada.**
- **No se cierra:** (1) ideas con **dato de fuera del OHLCV** (calendario real, índices, flujos, préstamo
  de títulos); (2) piezas de **riesgo** (tope por grupo, cobertura, no dormir resultados, tamaño);
  (3) la 007 a 20 sesiones una vez, si el humano activa la 010 (V7 b); (4) el armazón de la criba.
- **Lo reabriría:** (a) una ficha con mecanismo cuya magnitud, **citada y no supuesta**, sea ≥ 0,10σ
  por apuesta en su escenario bueno; (b) que el humano rebaje el objetivo: con Sharpe 2,5 el umbral de la
  puerta 0 pasa a 0,03σ, y la familia vuelve a la cola con el listón vigente; (c) que se mida una
  amplitud efectiva ≥ 150 (neutral por sector, causal, o con universo ampliado). El listón por apuesta
  baja entonces a ~0,10σ para el objetivo, y este veto se reescribe con el número nuevo.

## V10 — La apuesta al sentido del día en la última media hora de SPY, y sus variantes (crítica 008)

- **Qué se cierra:** la idea 010 y todo lo que se le parezca con **retorno intradía del propio precio
  como señal**: otra hora de entrada (15:00, 15:45), otra señal (retorno de la primera media hora,
  retorno desde la apertura), otro instrumento (QQQ, futuros), las acciones sueltas (E2), el libro (E3) y
  la versión «solo en tramos malos» o «solo cuando |señal|/σ es alta».
- **Evidencia:** `res_006` / `contrastes/016`. Pago +0,0454σ, `t` 1,61 < listón 1,89 (prueba n.º 6).
  Dosis-respuesta plana (alto − bajo +0,037σ, `t` 0,51). 2021-2024: +0,034σ, `t` 0,88; 2024: −0,24σ,
  `t` −2,56. **Sin 2020 y 2022: +0,43 pb por sesión, `t` ≈ 0,77, menos que el coste.** Con 150.000 €:
  +17 €/día neto, Sharpe neto 0,54, **1,4% de días peores que −1.000 €, 8 días peores que −2.000 €, peor
  día −5.286 € (18-mar-2020)**. Sola, la pieza viola el límite de días malos en los mismos días en que el
  libro viejo los tiene.
- **Lo que la evidencia NO dice:** que la anomalía no exista. ±0,028σ no descarta 0,10σ. El veto se
  apoya en el **valor** (no se acerca al objetivo; su cola empeora el libro), no en la potencia.
- **No se cierra:** (1) usar la última media hora como **ventana de ejecución** (entrar o salir ahí con
  otra intención, no como señal); (2) el reparto noche/día del riesgo como medida descriptiva;
  (3) cualquier ficha con **flujo observado**, no proxy (véase abajo).
- **Lo reabriría:** (a) un **dato directo del flujo de rebalanceo** (ETF apalancados e inversos, o
  posicionamiento de gamma de los creadores de mercado) que sustituya al retorno del día como señal y
  dé, en un tramo sin 2020 y 2022 y con `t` agrupado por mes sobre el listón vigente, un pago neto de
  costes ≥ +1,5 pb por sesión; o (b) que el humano adopte un objetivo en el que una pieza de unos
  20 €/día con colas de gamma corta sea admisible dentro de una cartera (en el objetivo actual no lo es).
- **Nota sobre V9 (a):** la 010 entró por la puerta de «magnitud citada ≥ 0,10σ». La cita no estaba
  comprobada, y la medida (R² 0,5%, correlación +0,07) está lejos de la que el creativo recordaba. **V9
  (a) se refuerza con una condición: la magnitud citada debe verificarse contra la fuente antes de
  gastar plaza**, no después.

## V11 — Piezas de riesgo para arreglar la cola del libro de 30 × 5.000 € todo largo (crítica 009)

- **Qué se cierra:** gastar vueltas en bajar los días malos del libro **todo largo, 30 plazas, cubierto con
  SPY** con piezas añadidas: (1) un **calendario de resultados como pieza de riesgo** («no dormir
  resultados» para la cola; retira el rumbo 1 de la crítica 008); (2) quitar plazas por un salto previsto
  (volumen de la víspera, hueco, tamaño del movimiento); (3) **dimensionar por la dispersión prevista**
  (la E2 de la 011) con otra ventana, otra vida media, otra escala u otro predictor de dispersión.
- **Evidencia:** `res_007` / `contrastes/019`: con cobertura negociable, el libro sin ventaja da un 5,75% de
  días < −1.000 €. El **oráculo** (fuera toda plaza con |hueco| ≥ 4%) da un 4,72%, y E2 un 4,92% (muere por
  su regla: > 1,3%). `contrastes/020`: la cola la pone la **estructura**. Con el mismo capital en 100 plazas
  largo-corto, cada una cubierta con beta × SPY, un libro sin ventaja da un 0,17%, ningún día < −2.000 € y
  un peor día de −1.732 €. Todo largo con 200 plazas sigue en el 2,99% (el componente «acción media contra
  SPY», 509 €/día, no se diversifica).
- **No se cierra:** (1) el calendario **por la prima** (V4); (2) un **tope de pérdida por corto** y la
  regla «no vender con la víspera ≥ 3×» dentro del libro largo-corto: son parte del diseño y hay que medirlos
  (crítica 009, trabajo descriptivo); (3) dimensionar por volatilidad **dentro** del libro de referencia,
  como refinamiento de segundo orden y no como arreglo de la cola.
- **Lo reabriría:** (a) que el humano **decida mantener** el libro todo largo de 30 plazas por una razón
  operativa (por ejemplo, que no se pueda vender en corto). Entonces la cola vuelve a ser el problema y se
  aceptan piezas de riesgo con una predicción escrita, siempre que el oráculo de la pieza baje del 1,5% antes
  de gastar plaza; o (b) que el libro de referencia largo-corto, **con tope por corto y con los saltos
  reales dentro** (PCG +75% el 24-ene-2019, que el filtro de |r| > 60% quita), pase del 1% de días
  < −1.000 € o tenga un día < −2.000 €. Entonces la cola no es solo de estructura y hay que volver a buscar
  piezas.

## Anotaciones de la crítica 009 en vetos anteriores (sin reabrir ninguno)

- **V4:** el calendario real ya **solo** vale por la prima. Como pieza de riesgo para la cola queda cerrado por
  V11 (su techo con oráculo es del 4,72% en el libro viejo, y en el libro L/S la cola ya cumple sin él).
- **V8, condición (b):** deja de ser hipotética. `contrastes/020` muestra que un libro amplio largo-corto
  cumple la cola sin ventaja. Se activa **solo si el humano adopta ese libro y rebaja el objetivo de media**
  (propuesta 013). Entonces se mide **una** prima como peso en todo el corte, no como cupo, y sin variantes.
- **V9, condición (c):** con 100 plazas largo-corto la amplitud efectiva se acerca a las plazas (sd 267
  €/día frente a ~266 si fueran independientes), pero **el umbral no baja lo bastante**. El objetivo exige un
  Sharpe de ~13 (ningún día < −2.000 €) sea cual sea el capital, es decir, ~0,19σ por apuesta con 100 plazas a
  5 sesiones y ~0,09σ con 400 (y con 400 mandan las comisiones). **El umbral de 0,10σ se queda.** Lo único
  que lo cambia es la condición (b): un objetivo más bajo.
- **Aparcadas:** el «rumbo 2 de la crítica 004 (el grupo se movió y esta no)» pedía un libro neutral al
  mercado para volver delante. Ese libro ya está medido como viable (`contrastes/020`). Vuelve a la cola
  **si y solo si** el humano adopta el libro de referencia.

## V12 — El salto de la subasta de cierre (y la devolución de los últimos minutos) como señal con OHLCV (crítica 010)

- **Qué se cierra:** la idea 012 y sus variantes con OHLCV: otra ventana de referencia (15:45, 15:50), otro
  décimo, solo días de calendario (vencimientos, Russell, fin de mes), solo saltos al alza, el placebo continuo
  como señal propia, y cualquier versión «ejecutable» que entre en la apertura de D+1.
- **Evidencia:** `res_008` (prueba n.º 7): +0,036σ_n, t 4,12, muere por su umbral (+0,08). Techo: decide con el
  cierre oficial. Desde la apertura de D+1: **+0,0006σ, t 0,12**. Cubierto y neto: +22 €/noche a 0,35 $, −20 € a
  1 $. `contrastes/022`: **2016-2021 +0,054σ_n (t 4,93); 2022-2024 −0,002 (t −0,11)**, y en 2022-2024 muere
  **en las dos fuentes de minutos** (AV −0,024, Polygon +0,006). La fracción devuelta propia de la subasta cae del
  25% al 8%; la del placebo continuo se queda en 11-12% (+0,026σ_n, t 1,83: ~1 pb, no cobrable).
- **Lo que la evidencia NO dice:** que nunca existiera (existió hasta 2021, bien medido), ni que no quede nada
  para quien decide **antes** del cruce. La comparación de fuentes en 2022-2024 aún no excluye +0,03σ_n en AV.
- **Lo reabriría:** (a) el **feed de desequilibrios de la subasta** (NOII de Nasdaq / imbalance de NYSE), con
  una regla que decida con información anterior a las 15:55-15:58 y una predicción escrita que, en 2022-2024 y
  con `t` agrupado sobre el listón vigente, pague ≥ 3 pb netos de impacto MOC por apuesta; o (b) que el humano
  adopte un objetivo en el que una pieza nocturna de ~20 €/noche, operada con MOC, sea admisible.

## V11 — reapertura parcial por su condición (b) (crítica 011)

- **Se dispara (b)**: `contrastes/023` y `023b`. El libro de referencia (100 × 1.500 € L/S, β × SPY, mantenido
  5 sesiones, saltos reales dentro) cumple el 1% (0,22% de media, 0 de 45 sorteos por encima), pero **8 de 45
  sorteos tienen algún día < −2.000 €** (peor −3.398 €), todos en marzo de 2020 o el 9-nov-2020.
- **Qué se reabre, y solo eso**: piezas de **factor y dispersión dentro del libro largo-corto** (neutralizar a
  componentes principales de los residuos; tamaño por dispersión transversal retardada). Descriptivas, sin
  plaza, con la regla del estado §7.
- **Qué sigue cerrado**: todo lo del libro de 30 × 5.000 € todo largo, salvo por la condición (a).

## V13 — Topes por corto y filtros de salto de un nombre como arreglo de la cola del libro largo-corto (crítica 011)

- **Qué se cierra:** gastar vueltas en bajar los días malos del libro de referencia con piezas de **nombre
  suelto**: topes de pérdida por corto (cualquier nivel), «no vender con víspera ≥ 3×», quitar plazas por
  hueco o por volumen previo, oráculos de salto.
- **Evidencia:** `contrastes/023`: topes del 10, 15 y 25% dejan igual el % de días < −1.000 € (0,10-0,45% en
  todos) y el peor día (−3.200 a −3.398 € en el sorteo 0). Los días < −2.000 € son de **factor** (diez nombres
  a la vez; el tope salta en la apertura), no de nombre. PCG +74,6% en corto, en el peor caso, cuesta −1.118 €
  y cabe. La variante «víspera ≥ 3×» (0 de 5 sorteos) no se distingue de la suerte del sorteo (p ≈ 0,37 con la
  tasa del 18%).
- **No se cierra:** el tope **como regla operativa** contra lo que los datos no tienen (GME, AMC, valores con
  préstamo caro). Se pone, pero no se mide como pieza de la cola.
- **Lo reabriría:** (a) un universo que incluya los valores de los apretones de cortos (GME/AMC u otros con
  interés en corto alto), donde el salto de un nombre sí pueda superar 1.500 € por sí solo; (b) un libro con
  **menos de ~50 plazas** o plazas mayores de 3.000 €, donde un solo nombre pesa el doble; (c) un dato de
  interés en corto o de coste de préstamo que permita una regla anterior al salto.

## V11 — reapertura parcial: cerrada por cumplida (crítica 012)

- Lo que se reabrió en la crítica 011 (factor y dispersión dentro del libro largo-corto) **ya está medido**
  (`res_009`, `contrastes/024`, `024b`). Vuelve a estar cerrado; el resultado útil queda como referencia de
  forma (tamaño por dispersión retardada, (b)), no como línea de trabajo.

## V14 — Neutralizar factores ajustando solo las plazas que entran (crítica 012)

- **Qué se cierra:** anular la exposición del libro entero a k componentes cambiando solo la cohorte nueva
  (norma mínima o similar), a cualquier horizonte.
- **Evidencia:** `contrastes/024`: a 5 sesiones, 31 de 40 sorteos con día < −2.000 € (referencia: 7), una plaza
  llega a 77.000 €, alguna pasa de 3.000 € el 87% de los días; a 20 sesiones (5 plazas para 5 componentes) el
  libro crece sin límite. Es un defecto de construcción, visible sin correr nada: la cohorte nueva no tiene
  grados de libertad para absorber la exposición de las 80 viejas sin concentrarse.
- **Lo reabriría:** (a) cubrir la exposición con **instrumentos de cobertura** (ETF sectoriales o de factores)
  en vez de con las plazas, si entran en los datos; (b) un diseño donde las plazas nuevas sean muchas más que
  los componentes (≥ ~10×) **y** con tope de plaza escrito antes.

## V15 — Más variantes de forma de la cola sobre el libro al azar (crítica 012)

- **Qué se cierra:** probar otra vida media, otro número de componentes, otro tope de `k`, otra medida de
  dispersión o combinaciones, para bajar más la cola del libro **sin ventaja**.
- **Evidencia:** (b) ya da 0 de 40 sorteos con día < −2.000 € a 5 sesiones sin órdenes extra (127.700 € de
  capital; la referencia encogida al mismo capital da 4), y (a\*)+(b) 0 de 40 a 5 y 20 sesiones. Casi toda la
  cola de la referencia es **un episodio** (marzo-abril de 2020) más un día (9-nov-2020): seguir afinando es
  ajustar la vara de riesgo a una sola crisis, y no se puede distinguir de sobreajuste con 2016-2024.
- **Lo reabriría:** (a) un **libro con señal real**, que se inclinará a factores más que uno al azar (entonces
  se repite la medida de 024 sobre ese libro, no una variante nueva); (b) **datos con otra crisis de
  dispersión** (2008, 2011, 2015) para ver si (b) avisa también allí; (c) la **comisión real del bróker**, si
  obliga a rediseñar a 20 sesiones (encargo único, descrito en el rumbo de la crítica 012).

## V16 — Repetir pruebas de signo cerradas sobre la otra mitad del universo (crítica 013)

- **Qué se cierra:** volver a correr las pruebas 1-5 (o variantes de V1, V5-V9) sobre las acciones de la L a
  la Z que `correr.py` nunca vio, presentándolo como «muestra nueva».
- **Evidencia:** el universo de `correr.py` era alfabético (A … KDP, ~320 con datos; `propuestas/016`). El
  corte alfabético no está ligado al rendimiento futuro, así que la otra mitad es la misma pregunta sobre el
  mismo mercado y las mismas fechas. Los cinco signos están entre −0,008σ y +0,010σ con `t` < 1; hace falta
  ~0,19σ. Doblar la muestra divide el error por √2: el resultado es anticipable.
- **Lo reabriría:** (a) que la **calibración** de la referencia sobre el universo corregido (sin subir el
  listón; predicción en la crítica 013) dé signo > +0,02σ con `t` sobre el listón; (b) una razón física
  escrita por la que las acciones L-Z se comporten distinto de las A-K (no la hay que yo vea).

## V17 — Reversión o continuación intradía por acción con una o dos variables de OHLCV de minutos (crítica 014)

- **Qué se cierra:** la idea 014 y sus variantes de un solo cauce: otros umbrales de |z| o de volumen relativo,
  otras horas de decisión (o «solo las 12:30-14:30», que salió mejor y se elegiría con el resultado delante),
  otra ventana (15, 30, 120 minutos), otra salida, solo al alza o solo a la baja, la aceleración, la distancia al
  VWAP o la posición en el rango del día **como señal suelta**, y la «continuación» con las mismas variables.
- **Evidencia:** `res_010` / `contrastes/025` (prueba n.º 8). +0,021σ de la ventana (t 3,14) en 2016-2024, ≈ 0,8
  pb por apuesta. **2016-2021 +0,026σ (t 3,50); 2022-2024 −0,003σ (t −0,20)**, años en escalera (2022 +0,005,
  2023 −0,007, 2024 −0,027). Dosis al revés (tercil alto − bajo −0,019σ). Un tercio del pago está en el minuto de
  margen. Es la **tercera vez** que una reversión de corto plazo con OHLCV de minutos vive hasta 2021 y muere en
  2022 (010, 012, 014; V10, V12). Aunque viviera, con rotación horaria el objetivo pide ~4 pb (0,10σ) por apuesta,
  y en su mejor época dio 1 pb.
- **Lo que la evidencia NO dice:** (1) que no haya dirección intradía con **muchas variables a la vez**, que es la
  prueba n.º 9-10 del rumbo de la crítica 014 y **no** está cerrada; (2) que la muerte sea del mercado y no del
  cambio de fuente AV → Polygon. Con la 014 eso no se ha comprobado; con la 012 sí (murió en las dos).
- **No se cierra:** un modelo walk-forward con todas las variables de la tabla y las de semejantes (rumbo 1 de la
  crítica 014); usar la tabla como descriptivo; ideas intradía con **dato de fuera del OHLCV**.
- **Lo reabriría:** (a) que la tabla rehecha (beta diaria, columna de fuente) dé para la 014 en 2022-2024 un pago
  ≥ +0,015σ con `t` ≥ 2 **en las dos fuentes**; (b) datos de **cotizaciones (NBBO)** o del libro, que separen
  inventario de rebote y permitan decidir con el desequilibrio de órdenes y no con la vela; (c) que el modelo de
  la prueba n.º 9-10 pase y señale una de estas variables como la que manda. Entonces se mide esa variable
  **dentro del modelo**, no suelta.

## Anotación de la crítica 014 en V10 y V12 (sin reabrir ninguno)

- La segunda pared («lo que se ve en OHLCV de minutos tiene dueño desde 2022») se confirma a un tercer reloj: la
  hora por acción (V17). Las condiciones de reapertura de V10 y V12 siguen igual. **Toda idea intradía nueva con
  OHLCV se lee primero en 2022-2024 y partida por fuente de minutos.**

## Anotación de la crítica 015 en V17 (sin reabrir)

- La idea 015 (la ventana **que se cobra**, en días anteriores: `mv_*`, y desequilibrio firmado BVC: `bvc_*`)
  **no es V17**. V17 cierra cauces sueltos de la **ventana previa** a H. La 015 entra como 8 columnas del modelo de
  las pruebas n.º 9-10, no como prueba suelta. Su corte descriptivo (corte B) tiene regla de muerte propia,
  escrita antes del número (idea 015, §4.B). Si muere, no se reintenta con otros lags, medias horas ni pesos.
