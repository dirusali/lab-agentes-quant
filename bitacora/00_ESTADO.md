# Punto de partida: qué queremos, dónde estamos y por qué no llegamos

Este documento lo leen **todos los agentes antes de cada vuelta**. Si propones,
implementas, criticas o falsas algo sin haberlo leído, estás trabajando a ciegas.

Está escrito en lenguaje llano a propósito. **Escribe tú igual.** Si no sabes
explicar una idea sin jerga, probablemente no la entiendes del todo.

---

## 1. El objetivo, en números

No buscamos el máximo retorno. Buscamos una **pendiente suave hacia arriba** que
luego se pueda apalancar, porque una curva que oscila poco aguanta
apalancamiento y una que oscila mucho te revienta antes de llegar.

| | objetivo |
|---|---|
| ganancia media por día | **+300 €** |
| ganancia media al año | **+75.000 €** |
| días peores que −1.000 € | **como mucho el 1%** |
| días peores que −2.000 € | **ninguno** |
| semanas peores que −4.000 € | prácticamente ninguna |
| días y semanas buenos | claramente mejores que los malos |

Sobre un capital de **150.000 €**, repartido en **30 plazas de 5.000 €**.

La forma importa tanto como el total. **+75.000 € al año con un día de −8.000 €
no vale**; +75.000 € subiendo poco a poco, sí.

### Qué significa eso para el diseño

Muchas apuestas con ventaja pequeña, **no pocas con ventaja enorme**. Y
—esto es lo que más se ha descuidado hasta ahora— **las apuestas tienen que
ayudarse entre ellas**, no sumar el mismo riesgo 30 veces.

---

## 2. Dónde estamos

Lo medido a 30 de septiembre de 2026, con validación walk-forward: se entrena
con todo lo anterior a un año y se opera ese año, sin verlo nunca antes.

| año | sistema | comprar el índice |
|---|---|---|
| 2019 | **−23,7%** | +28,7% |
| 2020 | +8,5% | +15,1% |
| 2021 | +4,3% | +28,8% |
| 2022 | −12,4% | −19,9% |
| 2023 | +15,4% | +24,8% |
| 2024 | +13,2% | +24,0% |
| 2025 | +21,6% | +16,6% |

**Media: +5,4% al año.** Sobre 150.000 €, son unos **+8.100 € anuales**, o
**+32 € al día**.

### La distancia al objetivo

| | objetivo | actual | factor |
|---|---|---|---|
| ganancia anual | +75.000 € | **+8.100 €** | **9 veces corto** |
| peor año | sin años malos | **−35.550 €** | muy lejos |
| peor caída | nada de −5.000 € | **−37.771 €** (2019) | muy lejos |

No es que falte afinar. **Falta casi todo**, y por eso tiene sentido replantear
en vez de retocar.

---

## 3. Por qué no llegamos: cinco mecanismos concretos

Esto no son teorías. Cada uno está medido y cada uno es un sitio donde atacar.

### 3.1 El filtro CUSUM encuentra movimiento, pero no dirección

Tras un evento de 1,5σ hay un **12,7% más de recorrido** disponible en los 5
días siguientes que en un día cualquiera. Eso es real y aguanta fuera de muestra.

**Pero el recorrido extra es simétrico**: hay más arriba *y* más abajo. Para una
apuesta direccional eso no da dinero por sí solo — tocas más el objetivo pero
también más el stop, y se cancelan.

El CUSUM **amplifica** lo que tenga el modelo. No crea ventaja.

### 3.2 El modelo aprendió volatilidad, no dirección

Con la etiqueta «¿toca el objetivo?», el modelo daba AUC 0,65 y parecía bueno.
Mirando el detalle por deciles:

| decil | % que toca objetivo | % que toca stop |
|---|---|---|
| 0 | 8,8 | **9,0** |
| 5 | 32,5 | **33,8** |
| 9 | 45,9 | **46,1** |

**Suben juntos, clavados.** El modelo ordenaba por «a esta acción le va a pasar
algo», y le pasaba igual de bien que de mal.

Preguntado directamente **«¿cuál de las dos barreras toca primero?»**, el AUC se
desploma a **0,48-0,53**. Una moneda. No hay dirección.

> Esta es la pregunta central sin resolver: **cómo extraer dirección**, no
> movimiento.

### 3.3 Las apuestas no se ayudan entre ellas

Aquí está la razón directa de que los días malos sean tan malos.

Las 30 posiciones abiertas son, en la práctica, **una sola apuesta repetida 30
veces**: en el mejor resultado que tuvimos, el 77% eran largos, sobre acciones
grandes de EEUU, en el mismo mercado y con las mismas variables de contexto
mandando. Cuando el mercado cae, caen las 30 a la vez.

La diversificación es **nominal, no real**. Treinta nombres distintos no son
treinta apuestas distintas si todas dependen de lo mismo.

Lo que haría falta: apuestas cuyos errores **no coincidan en el tiempo**. Eso
puede venir de operar los dos lados de verdad, de horizontes distintos, de
grupos de acciones que no se muevan juntos, o de señales de naturaleza
diferente. Pero tiene que ser una decisión de diseño, no un accidente.

### 3.4 El stop no protege de un hueco

Caso medido, NVDA el 20-23 de noviembre de 2026:

- El CUSUM disparó el viernes a las 14:17 con el precio en 131,96.
- Apuesta en corto: objetivo en 124,36, stop en 143,35 (pérdida máxima prevista
  del 8,6%).
- El mínimo del viernes fue **124,50**: se quedó a 14 céntimos de cobrar.
- El lunes abrió en **167,03**, por una noticia publicada a las 08:55 del lunes.
- **Pérdida real: 26,6%. Tres veces lo que el stop pretendía limitar.**

Un stop solo funciona si el precio pasa *negociando* por ese nivel. Si llega
mientras el mercado está cerrado, no hay nada que cruzar. Toda la gestión de
riesgo actual asume que el precio pasa por los sitios.

Episodios así son el mecanismo más probable detrás de años como 2019.

### 3.5 Todas las apuestas son del mismo tamaño

Se arriesgan 5.000 € tanto si el modelo da una probabilidad del 51% como del
80%. La probabilidad se usa para **filtrar**, no para **dimensionar**.

Y filtrar más no ayuda, porque vacía la cartera: con el corte al percentil 98
solo entran 313 operaciones y el dinero está parado el 83% del tiempo. **El
dinero parado no gana.**

---

## 4. Lo que ya está establecido: no lo vuelvas a probar

- **Barras de dólares con objetivo de 400 al día** y umbral calculado con la
  mediana causal de 20 sesiones por el factor 0,75 (las velas de un minuto solo
  recogen el 75% del volumen diario).
- **Umbral del CUSUM a 1,5σ diarias.** Medido contra control y validado fuera de
  muestra. El 0,3σ que se usaba antes daba un recorrido extra del 1,7% frente al
  12,7% de 1,5σ.
- **De 248 variables solo hay 153 dimensiones reales.** El resto son copias: los
  tríos micro/meso/macro de la misma medida son casi la misma columna.
- **Las exposiciones a clusters de correlación aportan información nueva**, y
  los percentiles transversales también (8 de los 19 probados).
- **El algoritmo da igual.** LightGBM, XGBoost o cualquier otro razonable caen
  en la misma banda. Lo que decide es el dato.

## 5. Lo que está muerto: no lo resucites

- **Seguir la dirección del evento CUSUM.** Medido con grupo de control: el
  aporte sobre comprar al azar es de −0,006 a −0,026 en las 36 celdas probadas.
  Cero.
- **Vender tras caídas extremas (3σ a 5σ).** En entrenamiento parecía un
  hallazgo fuerte y monótono; **fuera de muestra el signo se dio la vuelta**.
  Era minería de datos.
- **Filtrar por probabilidad para mejorar.** Mejora poco y con forma de joroba,
  y nunca alcanza al índice, porque vacía la cartera.

---

## 6. Las dos trampas que ya nos engañaron

Léelas antes de alegrarte por cualquier resultado.

**Medir deriva sin grupo de control.** Entre 2016 y 2024 el mercado subió:
comprar cualquier cosa cualquier día da +0,0668σ a 5 días. Hubo celdas con `t`
de **+5** que eran puramente eso. Beta disfrazada de alfa.

> Ninguna deriva se publica sin su control al lado.

**Apuntar el resultado el día que se abre la posición.** El simulador hacía eso,
y por el camino infravaloraba la volatilidad un **44%** e inflaba el Sharpe un
**45%**. El total salía bien; el camino, no. Y del camino salen la caída máxima
y el peor día, que son justo los números del objetivo.

> Toda curva se valora día a día, con cada posición abierta al cierre de su
> acción.

Una tercera, más sutil, que también nos mordió hoy: **simular solo sobre las
operaciones que acaban tocando una barrera**. El día que entras no sabes cuál
acabará plana. Ese error subió un Sharpe de 2,90 a 9,27.

---

## 7. Cómo se escribe una idea en esta bitácora

Una sola idea por vuelta. Cinco apartados, sin excepción:

1. **LA IDEA EN LLANO.** Qué se mide y por qué debería llevar información. Si no
   sabes explicar el mecanismo, no la propongas.
2. **CÓMO SE CONSTRUYE.** Dato de entrada, transformación, parámetros. Con el
   detalle que necesita quien la va a implementar.
3. **QUÉ PREDICE Y A QUÉ PLAZO**, de forma medible.
4. **LA PREDICCIÓN FALSABLE.** Qué número concreto esperas si la idea es buena,
   y **cuál sería el valor que la mata**. Sin esto, la idea no entra.
5. **POR QUÉ ESTA Y NO OTRA.** Qué la hace la mejor inversión de la próxima
   prueba, dado todo lo anterior.

Y di siempre **a cuál de los cinco mecanismos de la sección 3 ataca**. Una idea
que no ataca ninguno probablemente no merece la prueba.

---

## 8. Cómo se prueba, y por qué barato

Cada prueba cuesta tiempo y dinero, y **cuenta para la corrección por pruebas
múltiples**: si se prueban 30 ideas y se elige la mejor, el listón sube a
`sqrt(2·ln(30)) = 2,6`. Proponer ideas mediocres no es gratis: encarece el
listón de las buenas.

La criba tiene tres puertas y **se para en la primera que falle**:

1. **¿El muestreo encuentra algo?** Recorrido extra sobre el control, sin
   etiquetas y sin modelo. Si no hay más movimiento que en un día cualquiera, da
   igual lo que pongas encima.
2. **¿Hay asimetría?** Etiqueta de triple barrera del camino de precios, y
   aporte sobre el control. Si no hay asimetría, no hay dirección que aprender.
3. **¿La hay con modelo?** 20 variables baratas, no 250. Si 20 no dan nada, las
   otras 230 rara vez rescatan eso.

Con 60 acciones, no 600. Para descartar basta; para confirmar ya se escala.

**El tramo de 2025-06 en adelante no se toca nunca.** Solo el agente crítico
puede autorizar una confirmación final, y una sola vez.

### Obligatorio: partir el resultado por régimen

La criba corre sobre **2016-06 a 2024-05**, que incluye tres tramos malos: el
último trimestre de 2018, el desplome de marzo de 2020 y todo 2022, cuando el
índice cayó un 19,9%.

Pero **no vale dar el resultado agregado y ya**. Una idea que gana mucho en 2021
y pierde en 2022 sale bien en el promedio y parece que funciona. Ese es
exactamente el error que nos ha engañado tres veces.

Todo resultado de la criba se reporta **partido en dos como mínimo**:

| tramo | qué es |
|---|---|
| mercado al alza | 2016-2018(Q3), 2019, 2021, 2023-2024 |
| **mercado a la baja o lateral** | **2018(Q4), marzo 2020, todo 2022** |

Y la regla de decisión no es el promedio: **una idea que se derrumba en los
tramos malos no pasa**, por bueno que sea su agregado. El objetivo es aplastar
los días malos, así que una señal que desaparece justo cuando hace falta no
sirve para nada.

Dicho de otro modo: si el resultado bueno viene de que el mercado subía, lo que
has encontrado es beta, y beta ya la tienes gratis comprando el índice.

### La puerta 3 se hace año por año, no de una vez

Entrenar cuesta **segundos**, no horas. Lo caro siempre fue construir las
variables, y la criba no las construye. Así que no hay excusa para evaluar con
una sola partición.

La puerta 3 se hace en **walk-forward**: para cada año, se entrena con todo lo
anterior y se opera ese año sin haberlo visto. Sale una fila por año.

Y la regla de decisión tiene tres condiciones, las tres obligatorias:

1. **Positiva en la mayoría de los años**, no solo de media.
2. **No se derrumba en 2018(Q4), 2020 ni 2022.** Puede ganar menos; no puede
   hundirse.
3. **El último año disponible del tramo de entrenamiento no es el mejor.** Si lo
   es, sospecha: suele significar que la idea se ajusta al régimen reciente.

Un promedio bueno con un año a −20% **no pasa**. El objetivo es una pendiente
suave, y un año así la rompe entera.

### Puedes partir el universo en varios modelos

Hasta ahora hay **un solo modelo para las 600 acciones**, y puede que ahí esté
parte del problema: una minera de oro, una tecnológica y una eléctrica no se
comportan igual, y obligarlas a compartir modelo hace que el modelo aprenda el
promedio de todas, que no describe bien a ninguna.

Tienes libertad para proponer **varios modelos**: por grupo de correlación, por
tipo de acción, por nivel de volatilidad, por liquidez, o por lo que tú veas.
Las exposiciones a clusters ya están calculadas y disponibles.

Tres avisos antes de que lo hagas:

- **Partir en N modelos divide la muestra por N.** Con 272.000 filas y 153
  dimensiones, partir en 8 grupos deja 34.000 filas por grupo. Puede que
  compense y puede que no: hay que medirlo, no suponerlo.
- **Los grupos se calculan de forma causal**, con datos anteriores a cada fecha.
  Agrupar con los 10 años enteros es mirar al futuro.
- **Cada grupo cuenta como una prueba más** para la corrección múltiple. Probar
  8 modelos y quedarse con el que mejor salió es la forma clásica de engañarse.

La alternativa barata, antes de partir nada: **meter la pertenencia al grupo
como una variable más** y dejar que el árbol decida dónde separar. Si con eso no
mejora, partir a mano rara vez ayuda.
