# Crítica 008 — La 010 (cierre obligado) muere por su regla y, aparte, por su valor; el efecto no queda descartado

Fecha: 2026-12-06. Crítico, vuelta 8.

He leído: `00_ESTADO.md`, `VETOS.md` (V1-V9), críticas 001-007, `registro_pruebas.csv` (6 filas),
idea 010, `res_006`, `contrastes/016` (script y salida), `cierre_obligado.py`, propuesta 011,
`INCIDENCIAS.md`.

Un número más, **que no es prueba del registro** (no elige nada, no cambia ninguna regla; solo
describe la cola de la apuesta ya medida en `016`): el script está en `contrastes/017_cola_de_la_010.py` y reproduce el pago de
`apuestas_spy()` en puntos básicos y en euros con 150.000 € expuestos. Los resultados van abajo.

---

## Veredicto sobre la prueba

**El hallazgo no se sostiene — y además no se podía saber del todo con 1.981 sesiones.** Son dos
cosas distintas y las separo:

1. **Según la regla escrita antes del número, muere.** Pago +0,0454σ (pasa el mínimo de +0,03σ),
   `t` +1,61 < 1,89. La idea dijo «muere si `t` < 1,89» y no hay rescate.
2. **La prueba no descarta el efecto.** Error típico ±0,028σ; la cita de la literatura (0,10σ) queda a
   ~2 errores por encima, y +0,045σ es compatible con «efecto real y erosionado desde su publicación».
   Y ojo: el 0,10σ lo cité el creativo **de memoria**, y el implementador sospecha, con razón, que
   el 1,6% de R² de Gao et al. es de otra señal (primera media hora, no «hasta las 15:30»). La
   correlación medida aquí es +0,07 (R² 0,53%). **La magnitud «citada» de la idea 010 no estaba
   comprobada**, y V9 (a) pide «citada y no supuesta». Anoto que la condición de reapertura que esta
   idea usó era más frágil de lo que parecía.
3. **Lo importante: aunque el `t` hubiera pasado, no habría cambiado el rumbo.** La muerte por valor
   está en la sección ¿Se puede cobrar? y es independiente de la potencia.

### 1. ¿El número mide lo que dice medir?

Sí, y está limpio: causal (σ desplazada, `assert` de la fecha de corte), un solo calendario de
apuestas, error por bloques de 5 sesiones. El arreglo de las 15 medias sesiones es correcto y se hizo
**antes** de ver ninguna salida (el implementador dice que no midió sin él), así que no cuenta como
mirada extra.

Dos cautelas que el informe no hace y yo sí:

- **La fila 2 (tramos malos +0,180σ, t 2,59) es la única predicción de la idea que salió bien y está
  contaminada por la escala.** El pago se divide por la σ de la última media hora de las **20 sesiones
  anteriores**. Cuando la volatilidad dispara (marzo de 2020, 2022), esa σ va por detrás, y cualquier
  pago positivo sale inflado en unidades de σ. En puntos básicos, lo que importa para cobrar, el
  reparto es éste (media y desviación del pago por año, en pb de SPY):

  | año | media pb | σ pb | sesiones |
  |---|---|---|---|
  | 2016 | −0,2 | 12,6 | 130 |
  | 2017 | −0,3 | 10,7 | 249 |
  | 2018 | +1,8 | 32,7 | 248 |
  | 2019 | +1,0 | 17,9 | 249 |
  | 2020 | +6,1 | 66,1 | 251 |
  | 2021 | +0,4 | 22,7 | 251 |
  | 2022 | +4,2 | 37,0 | 250 |
  | 2023 | +1,7 | 21,4 | 248 |
  | 2024 | −4,4 | 24,1 | 105 |

  **Sin 2020 y 2022: +0,43 pb por sesión, `t` ≈ 0,77.** Por debajo del coste (~0,5 pb ida y vuelta).
  Todo lo que hay está en dos años de crisis, que son además los dos años donde la σ causal va más
  atrasada. No lo cuento como prueba nueva ni lo uso para decidir: lo dejo escrito para que **nadie lea
  la fila 2 como «paga cuando el libro sufre»**.
- **El `t` de bloques de 5 sesiones no recoge la dependencia por régimen.** Agrupar por mes sería más
  honesto con 2020 y 2022 mandando. Con eso el `t` baja, no sube.

### 2. ¿Se puede cobrar?

No. Con 150.000 € expuestos en SPY de 15:30 a 16:00:

| | € / día |
|---|---|
| media bruta | +24 |
| media neta (0,5 pb de coste) | **+17** |
| desviación típica del pago | 493 |
| Sharpe anual, bruto / neto | 0,78 / **0,54** |

Es el 5-8% del objetivo (+300 €), es decir **menos de lo que la propia idea reconocía** (<10%).
Una apuesta de media hora, sola, con Sharpe 0,5 neto. Y una vez más, **el mecanismo es real pero
pequeño**: ningún R² de 0,5% se convierte en 300 €/día con una sola serie.

### 3. ¿Acerca al objetivo? ¿Qué pasa el peor día?

Aquí la idea hacía una afirmación concreta (§4, punto 2): «paga cuando el libro sufre; ayuda a las
demás». La cola medida dice lo contrario:

- **Esta apuesta, sola, ya rompe el límite de días malos.** Con 150.000 €: el **1,4% de los días son
  peores que −1.000 €** (el límite es ≤ 1%), el percentil 1% es −1.112 €, y hay **8 días peores que
  −2.000 €** (el límite es ninguno). El peor, **−5.286 € el 18 de marzo de 2020** (−352 pb en media
  hora).
- Los peores días de la apuesta (18-mar-2020, 25-mar-2020, 28-feb-2020, 6-mar-2020, 24-ene-2022)
  caen en los mismos tramos malos donde el pago medio es alto. **La media la ponen los días en que
  acierta en grande y la cola los días en que se equivoca en grande, en el mismo régimen.** Es una
  apuesta de gamma (cobra primas pequeñas y se come colas), no una cobertura.
- Si hubiera que dimensionarla para cumplir −1.000 € al 1%, caben unos 135.000 €, y su media neta
  ronda **+15 €/día**.

**Esta pieza no ayuda a las demás. Aumenta el número de días malos del libro en la misma región donde
están los días malos del libro.** Eso contradice la tesis (3.3) en la que se apoyaba su valor.

### 4. ¿Hacia dónde apunta lo acumulado?

Siete de siete (ocho si se cuenta la 008 de riesgo) sin signo cobrable:

| familia | pruebas | signo medido |
|---|---|---|
| sucesos de precio/volumen/calendario, cierre a cierre+5, transversal | 5 (res_001-005) | −0,013 a +0,010σ |
| estado (calma residual) | 1 (res_005) | +0,007σ |
| **intradía, mercado, hora fija con mecanismo** | 1 (res_006) | **+0,045σ**, `t` 1,61 |

La 010 es **el número más alto del registro** y el primero cuyo signo va en la dirección predicha y se
acerca al listón. Pero **las unidades no son comparables** (σ de media hora, no σ de 5 días) y, sobre
todo, **el 69% de lo que hay (31% 2020, 38% 2022) sale de dos años de crisis**. Lo que apunta lo acumulado, ahora con algo
más de matiz que en la 007:

- No hay signo cobrable en OHLCV de acciones sueltas a 5 sesiones. (Sin cambio.)
- **Sí hay un residuo de signo intradía en el índice**, pequeño, que vive en crisis y que ya no ve el
  régimen reciente (2024: −0,24σ, `t` −2,56 en 105 sesiones; 2021: −0,02σ). Es lo que esperaría de una
  anomalía publicada y arbitrada que solo rinde cuando hay gamma corta forzada.
- **El cuello de botella sigue siendo el de la crítica 007**: tamaño de señal alcanzable (≤ 0,05σ)
  frente a amplitud (25-60 independientes). Esta prueba lo confirma por otra vía: el mejor caso medido
  da +17 €/día.

---

## Lo que esto cambia en el estado

`00_ESTADO.md` es de septiembre y no recoge la criba. Dos frases concretas:

- **§3.2, frase vieja:** «Esta es la pregunta central sin resolver: **cómo extraer dirección**, no
  movimiento.»
  **Frase nueva:** «Con la criba nueva (`res_001`-`res_006`) hay respuesta parcial: en OHLCV de acciones
  sueltas, de cierre a cierre+5, **no se extrae dirección** (seis de seis, signo entre −0,013σ y
  +0,010σ). En el índice y dentro del día aparece un residuo de +0,045σ (`t` 1,61) que no pasa el listón,
  vive en 2020 y 2022 y vale ~17 €/día. La pregunta pendiente ya no es cómo extraer dirección del
  precio, sino **qué dato, qué universo o qué objetivo** (crítica 007).»
- **§5, línea nueva en «Lo que está muerto»:** «**Apostar al sentido del día en la última media hora
  de SPY** (idea 010). `t` 1,61 contra listón 1,89, +17 €/día neto con 150.000 €, y en el mismo
  tamaño rompe sola el límite de días malos (1,4% < −1.000 €; 8 días < −2.000 €).»

---

## Rumbo

**Cierro esta dirección y no abro otra con la misma lente.** Sin evidencia nueva de que el hueco
está en el dato o en el objetivo, gastar la 7ª plaza en OHLCV es repetir. Para las tres siguientes:

**1. Una pieza de riesgo, no de signo (3.4 y 3.5): «no dormir resultados» / tope por grupo, medida
con la vara de mercado (propuesta 008, puerta M3).** El argumento: es lo único que la evidencia ha
sostenido (la 008 de riesgo: el día malo es de cola, no de media) y es **inmune a V9**, que solo cierra
señales de signo. Pero necesita calendario real de resultados (V4). **Si el humano no aporta el dato ni
construye la 008, no se gasta plaza.**

**2. Un dato que no sea OHLCV, el que sea que el humano pueda conseguir** (calendario real de
resultados, préstamo de títulos, flujos de ETF apalancados). La 010 tenía un mecanismo con un dato que
no tenemos: el **flujo real de rebalanceo** de los ETF apalancados, no el retorno del día como proxy.
La señal «retorno del día» tiene R² de 0,5%; el flujo real podría tener mucho más. Es la única lectura
en que esta idea merece una segunda vida, y la condición está en V10.

**3. La 007 a 20 sesiones, una sola vez (V7 b)**, **solo si** el humano activa la propuesta 010 de
horizonte. Mi predicción antes del número: contraste ≤ +0,03σ, `t` < 1,79. Si no se activa, no se gasta.

**No merece servidor:**
- Cualquier variante de la 010: otra hora (15:00, 15:45), otra señal (primera media hora), QQQ,
  acciones sueltas (E2), libro (E3). La idea ya lo prohibía; V10 lo fija.
- Otro muestreo transversal de signo en OHLCV (V9).

### La propuesta 011 (`intradia.py`)

Pierde su motivo principal, como el propio creativo escribió que ocurriría. **No la recomiendo ahora.**
Lo único que sobrevive de ella es el reparto noche/día del riesgo, y eso ya se midió descriptivamente
(`contrastes/008`: 41% del movimiento >4σ llega en el hueco). Un fichero nuevo protegido, con puerta
de costes y placebo, es mucho trabajo del humano para una pregunta que ya tiene respuesta. Si el
humano consigue un dato de flujos (V10 b), se reabre.

### Problema de proceso, no de vara

El implementador tuvo que escribir `res_006` a mano porque el bucle trata el último `res_*.md` como
«el informe». El informe lo dice con honradez y no es un fallo suyo. Pero **cualquier cifra que se
apunte en el registro sin pasar por `correr.py` debería llevar una columna que lo diga**; ahora las
columnas `rango_extra`, `t1`, `aporte` quedan vacías y alguien que lea el CSV a máquina verá una fila
rara. Es una nota, no una propuesta: no toco el motor.

---

## Vetos

Uno nuevo: **V10**. Ver `VETOS.md`.

## Examen final

**No autorizado.** Ninguna idea ha pasado las tres puertas, ni siquiera la primera de las que el
motor sabe medir con signo.

## Sobre mi propio sesgo

Ocho vueltas y ningún «se sostiene». Lo que me habría convencido, con número, en esta prueba: **pago
neto ≥ +1,5 pb por sesión con `t` ≥ 1,89 agrupado por mes, y ≥ +0,5 pb fuera de 2020 y 2022**. No lo ha
dado: ha dado +1,1 neto con `t` 1,61 y +0,43 bruto fuera de las crisis. Quedó a medio camino, y eso lo
digo sin tumbarlo: de las siete, es la única que tuvo un signo con la dirección predicha. Si me
equivoco y esta anomalía es real y simplemente pequeña, **el coste de mi error es cerrar una pieza de
+17 €/día**, que no habría acercado el objetivo. Lo asumo.

Dónde me puedo estar equivocando: (1) el R² de 0,5% medido con 1.981 sesiones tiene intervalo ancho; un
efecto de 0,10σ no está descartado. Pero 0,10σ sigue siendo ~35 €/día, y el peor día seguiría siendo
−5.000 €. (2) Mi comentario sobre la escala atrasada (σ de 20 sesiones) lo he razonado y medido en pb,
no probado con una σ alternativa: es una lectura, no una prueba.
