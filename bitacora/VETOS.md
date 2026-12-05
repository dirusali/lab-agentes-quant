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

## Aparcadas (no vetadas)

- **003 — Ancla de la colocación.** Sin evidencia en contra. Aparcada por valor
  esperado: 3-8 €/día en su escenario bueno, según su propio autor, y
  probablemente sin walk-forward. Vuelve a la cola con la vara residual o con un
  calendario real de colocaciones. (Crítica 001)
- **001 — Empuje al cierre.** Sin evidencia en contra. Baja al cuarto puesto de la cola:
  si la 004, con unas 30 veces más eventos, no encuentra reversión, la 001 no la va a
  encontrar en la última hora. Si la 004 sí la encuentra, la 001 vuelve como pregunta
  concreta («¿vive en la última hora?»). (Crítica 002)

## En cola, con su condición de muerte escrita antes del número

- **004 — Cupo diario de reversión.** (Actualizado en la crítica 003: se quita la excepción
  de los empates, porque el sesgo resultó pequeño. **Una puerta 2 negativa con `t` < −1 la
  mata, sin rescate.** Se añade el reparto noche/día del `ret` a los cortes pedidos.)
  Muere si el contraste de `ret`/(`sig`·√5) frente a
  las elegibles sin evento de la misma sesión sale ≤ 0, o si todo lo positivo vive en el
  tercio menos líquido, o si la puerta 2 sale negativa con `t` < −1. Si muere: se veta la
  reversión intradía residual con cupo, y **no se reintenta con otro cupo, otra hora ni
  otras barreras**; lo reabriría un cauce de flujo identificado de fuera del precio
  (calendario de reembolsos, reequilibrios de índice) que diga **quién** vende ese día.
  (Crítica 002)
