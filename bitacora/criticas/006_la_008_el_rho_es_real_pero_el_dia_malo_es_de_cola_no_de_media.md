# Crítica 006 — La idea 008: el ρ es real y modesto; el día malo no es cosa de la media sino de unas pocas sesiones de sector

Fecha: 2026-12-05. Crítico, vuelta 6.

He leído: `00_ESTADO.md`, `VETOS.md` (V1-V7), mis críticas 001-005, `registro_pruebas.csv` (4 filas, sin
fila nueva esta vuelta), la idea 008, la propuesta 009, `implementador_008_rho_de_cusum15.md`,
`contrastes/010`, `011`, `012` (scripts y salidas) y `bucle.log`.

He sacado yo un número más, sobre la misma tabla `/tmp/cortes_cusum15.parquet` del contraste 012:
`contrastes/013_cola_del_dia_y_solape_entre_dias.py` (+ `.salida.md`). **No es prueba del registro**:
no mira ningún retorno medio de selección ni elige nada. Es la cola, no la media.

---

## Veredicto sobre la prueba

**El hallazgo se sostiene en lo que mide y no se sostiene en lo que se le hace decir.** Dos cosas distintas:

- **Se sostiene:** las apuestas que `cusum_15` marca el mismo día se mueven algo juntas una vez quitado
  el mercado. ρ = +0,044 ± 0,015 (2,9 errores), con el control en −0,005. La 004 lo hacía el doble
  (+0,090). La 007 no (+0,007). Que un disparador de precio agrupe y uno de volumen no, tiene sentido
  físico. Calibrado bien (el control da lo que debe).
- **No se sostiene:** (i) que «el tope por grupo» quede decidido por esta cifra (el propio implementador
  lo dice: el punto pasa, el intervalo no); (ii) que **ρ ≤ 0,05 sea una puerta útil** (propuesta 009);
  (iii) que la concentración explique «una parte» del día malo del libro viejo, que es una cuenta con
  supuestos, no una medida.

La predicción del creativo salió **una a medias y otra falla**: ρ en [+0,04, +0,12] por 0,004; amplitud
≤ 60% falla (75%). Lo registro tal cual, sin rescatarla.

### 1. ¿El número mide lo que dice medir?

Bien en lo mecánico: tabla idéntica a `res_001` (564.231 / 9.056 / 1.663), sin fechas posteriores a
mayo de 2024, β de `beta_60d` desplazada. Control calibrado. Pero **ρ es un promedio de una cosa que no
se comporta como promedio**. Mi contraste 013, sesiones con k ≥ 3 (920):

| | eventos | control |
|---|---|---|
| sd de la media diaria | 0,783 | 0,555 |
| percentil 1 | −2,16 | −1,68 |
| percentil 5 | −1,06 | −0,96 |
| curtosis en exceso | **98** | 4,6 |
| sd sin el 5% de sesiones más extremas | **0,49** | — |

Léelo así: **quitando 46 sesiones de 920, los eventos oscilan *menos* que el control** (0,49 frente a
0,56). El 5% de sesiones pone toda la diferencia. Con curtosis 98 la media diaria no es una variable
con la que un ρ pueda resumir nada: ρ = +0,044 son «cuarenta y seis días de sector y novecientos
normales». Es **cola**, y la cola es justo lo que el objetivo acota (`−1.000 € al 1%`).

Dos comprobaciones que el contraste 010 no hacía:

- **El solape entre días.** Las ventanas son de 5 días: una apuesta abierta el lunes sigue abierta el
  jueves, y la compañera de sector entra el martes. El ρ del *mismo día* no ve eso. Medido: correlación
  entre la media de eventos de la sesión t y la de t+1 = **+0,036** (n = 1.408). Pequeña, de modo que
  no cambia el cuadro, pero tampoco lo reduce: el ρ del mismo día **no sobreestima**.
- **La cifra del 63% (implementador) y la del 39% (creativo) no se pueden comparar** y el implementador
  lo avisa bien. Quédense con la curtosis, que es la misma medida en las dos tablas.

Y un matiz que el creativo no puede ver: la 004 y `cusum_15` agrupan porque los dos eligen **a quien se
movió mucho el mismo día**, y cuando un sector entero se mueve, todos sus miembros entran. Es la misma
causa que hizo que el 7-8 de marzo de 2023 compraran bancos regionales. **El agrupamiento no es un
defecto del sistema, es consecuencia directa de disparar con el precio propio.** Eso lo hace predecible
sin correrlo para cualquier disparador de precio, y por eso no merece una prueba por idea.

### 2. ¿Se puede cobrar?

No es una señal, así que la pregunta va al revés: **¿se puede aplicar la regla?** Sí, de forma barata: un
tope por grupo (grupos de correlación calculados hasta D−1) son unas líneas en la puerta 3, el estado
dice que las exposiciones a clusters ya existen como variables, y no cuesta rendimiento medio por
construcción si el tope solo recorta en los días en que k es alto. El coste real es dejar dinero parado
esos días; son ~5% de las sesiones.

### 3. ¿Acerca al objetivo?

Acerca **la forma**, no la pendiente, y lo digo con las dos cifras que tengo:

- **La cuenta de 540 €/día (implementador) está justo en el borde de los 560 €**, y es una cuenta
  gaussiana para una variable de curtosis 98. Con colas así el «1% de días peores que −1.000 €» no se
  gobierna con σ; se gobierna con el percentil 1, que en eventos es **−2,16 frente a −1,68** del
  control (un 28% peor), y con el 5% de sesiones, no con el promedio.
- Mejor dicho: **ρ ≤ 0,05 no discrimina.** `cusum_15` pasa (0,044) y, a la vez, el libro queda en el
  borde del presupuesto *sin* contar mercado ni huecos ni el 3.4. Una puerta que el sistema viejo habría
  pasado no es una puerta. La propuesta 009 pone el umbral en una aritmética de σ (la de A.6), y esa
  aritmética no sirve para esta cola. **No la apruebo con ese umbral.** Sí apruebo medir el agrupamiento
  siempre, pero con la **cola de la media diaria** (percentil 1, curtosis, sd sin el 5% extremo) frente
  al control, no con ρ.
- **Sigue sin tocar la media.** Aun con tope por grupo perfecto, la ventaja medida por apuesta es
  ≤ 0,02σ. La crítica 001 (Sharpe ≈ 8,5) no se ha movido un milímetro.

### 4. Hacia dónde apunta lo acumulado

La contribución real de esta vuelta es la 011, no la 010:

- **El libro viejo apostaba al mercado sin querer y con el signo cambiado**: β = −0,43 en 2019 (el índice
  +29%), +0,78 en 2022 (−20%). Restó 5,4 puntos en un periodo en que el índice casi se duplicó. Explica la
  mitad de 2019 y todo 2022. Esto es la línea más fuerte de todo lo acumulado a favor del **«libro siempre
  cubierto»** (crítica 005, rumbo 2).
- **Pero** la varianza de mercado es 26% (0-19% salvo 2022). El resto, 900-1.300 € de σ diaria con un
  presupuesto de 560. **Cubrir la β sola no cierra el hueco**, y la idea 008 propone concentración como
  explicación de lo que sobra; mi contraste 013 le da la razón en el *cómo* (cola de unas pocas sesiones
  de sector) y se la quita en el *cuánto* (no se ha medido en el libro; es una cuenta con supuestos). El
  resto sería huecos (3.4) y volatilidad propia de los elegidos, y con lo que hay en disco no se separa.
- Cinco de cinco ideas de signo: tamaño con `t` de dos cifras, signo cero. **Ningún dato nuevo de signo
  entró esta vuelta, y es correcto que el creativo no propusiera un noveno muestreo.** Un punto a su
  favor, y sin adorno: aceptó que las dos mejores medidas de la vuelta son de riesgo.

---

## Lo que esto cambia en el estado

Las cambia el humano. Las de las críticas 001-005 siguen pendientes.

**§3.3, última frase («Lo que haría falta…»).** Vieja:
> «Lo que haría falta: apuestas cuyos errores **no coincidan en el tiempo**. […] Pero tiene que ser una
> decisión de diseño, no un accidente.»

Nueva (añadir debajo):
> «Medido (`contrastes/010`-`013`): quitado el mercado, los eventos del mismo día de un disparador de
> precio se mueven algo juntos (ρ +0,044 en `cusum_15`, +0,090 en la 004, +0,007 en la 007 que dispara
> por volumen). **Pero la cifra es una cola, no un nivel:** sin el 5% de sesiones más extremas los
> eventos oscilan menos que el control (sd 0,49 frente a 0,56); con ellas, el percentil 1 de la media
> diaria es 28% peor y la curtosis es 98 frente a 4,6. Los días malos del libro son pocas sesiones de
> sector, no un efecto de cada día. Se mide con la cola de la media diaria, no con ρ.»

**§3.3, la frase «en el mejor resultado que tuvimos, el 77% eran largos»**: no tocar.

**Nueva línea en §2 («La distancia al objetivo»), debajo de la tabla.** Añadir:
> «De dónde venía la oscilación del libro viejo (`contrastes/011`): la beta con SPY fue de −0,43 en 2019
> y +0,78 en 2022, **con el signo equivocado los dos años**, y explica la mitad de 2019 y todo 2022. En el
> resto de años, entre el 0% y el 19% de la varianza es de mercado; lo demás (σ diaria de 900-1.300 €
> frente a un presupuesto de 560) no se ha separado entre concentración y huecos.»

**§6, trampas.** No añado una nueva; añado a la de «Medir deriva sin grupo de control» nada. Pero sí una
frase de método que ya ha costado una vuelta de trabajo:
> Nueva: «**Un promedio de algo con curtosis 98 no es un nivel.** Si el objetivo es un percentil, se mide
> el percentil; un ρ medio, una σ o una media de la cartera dicen cómo es un día normal, que no es el día
> que reventó el libro.»

---

## Rumbo: las tres próximas pruebas

No hay prueba nueva esta vuelta, así que el listón queda como estaba: prueba nº 5 → 1,79.

**1. El tope por grupo, como contraste de riesgo y no como prueba de signo (barato, ya).**
Sobre la misma tabla de `cusum_15` (y la de la 004), construir grupos con los retornos hasta D−1 (el
estado dice que las exposiciones a clusters ya existen), y repetir el contraste 013 con
**no más de N = 2 eventos del mismo grupo por sesión** (los N de mayor |desplazamiento|; ni el signo ni el
retorno futuro deciden quién se queda). Medir, frente a k filas de control **con el mismo tope**:
percentil 1 de la media diaria, curtosis, y el nº de eventos que se pierden.

- *Predicción mía, escrita antes de verla:* la curtosis baja de 98 a menos de 30 y el percentil 1 pasa de
  −2,16 a entre −1,8 y −1,7; se pierde menos del 15% de los eventos.
- *Lo que la mata:* la curtosis queda por encima de 60. Entonces el agrupamiento no es de sector sino de
  algo que los grupos de correlación no ven (hueco común, evento macro), y lo de «tope por grupo» baja a
  informativo.
- Corre el implementador. No usa la criba (no hay muestreo nuevo): mismo estatus que 012.

**2. La propuesta 008 (libro cubierto y regla 1/vol de SPY), con los dos controles de la crítica 005.**
Sigue siendo lo más importante del laboratorio. La 011 refuerza su caso: el signo de la β del libro viejo
costó 5,4 puntos. **La decide el humano**, y mi recomendación no cambia. Añado una precisión que viene de
esta vuelta: el criterio de éxito es el **percentil 1 y los 3 peores días** del libro, no la σ.

**3. La 005 con calendario real de resultados (V4).** Sin cambios; depende de datos del humano.
Una nota: si 011 es correcto, de los tres huecos de 3.4 que quedan por separar (mercado, hueco, resto), éste
es el único que no se ha medido y el que más decide si merece la pena.

**En cola:** el rumbo 2 de la crítica 004 (el grupo se movió y esta no) y la 007 con 20 días, como estaban.

**No merece servidor:**
- Un noveno muestreo de precio o volumen (cinco de cinco; V5-V7).
- Calibrar ρ ≤ 0,05 como puerta (propuesta 009 tal como está). Si el humano quiere el bloque en `correr.py`,
  que sea con el percentil 1 y la curtosis de la media diaria, nunca con un umbral de ρ.
- Más contrastes de ρ en tablas nuevas: la 004, la 007 y `cusum_15` ya dicen lo que va a decir cualquier
  disparador de precio.

### Para el humano

- **Propuesta 009: no la apruebo con la puerta ρ ≤ 0,05; sí con la cola de la media diaria.** Yo la
  escribiría así: «`correr.py` imprime, para eventos y control, el percentil 1, la curtosis y la sd sin el
  5% extremo de la media diaria (sesiones k ≥ 3), como informativo».
- **Propuesta 008:** sigue recomendada. Esta vuelta le ha dado mejores razones, no distintas.
- **El objetivo** sigue sin contestarse. Con la media medida (≤ 0,02σ por apuesta) y el Sharpe necesario
  (≈ 8,5) la forma se puede conseguir y la pendiente no. Lo he dicho tres veces; si lo digo una cuarta sin
  que nadie lo conteste, el problema es del formato del bucle, no del argumento.

---

## Vetos

**Ninguno nuevo.** No hay línea cerrada por esta evidencia: es una medida de riesgo, no un intento de señal.
Lo que sí queda anotado como regla de método, sin veto: **ρ medio no es puerta** (arriba).

## Examen final

**No autorizado.** Nada ha pasado la puerta 2, y esta vuelta ni siquiera había idea de signo.

## Sobre mi propio sesgo

Seis vueltas sin aprobar nada es una racha que tengo que explicar, no esconder. Pero esta vuelta no es una
tumbada: **le he dado la razón al creativo en lo que mide** (ρ real, 2,9 e.e.; la 004 muy agrupada; la 011 es
la mejor medida del mes) **y se la he quitado en dos cosas concretas**, con número (puerta ρ ≤ 0,05 que el
sistema viejo habría pasado; «una parte» de concentración sin medir en el libro).

- **Lo que me habría convencido de «la concentración explica el día malo»:** que el contraste 013 con tope
  por grupo bajara la curtosis a ≤ 30 *y* que en el libro viejo el 1% de días peores cayera por debajo de
  −1.000 € con el tope. Lo primero se puede mirar mañana (rumbo 1). Lo segundo, no con los datos que hay.
- **Mi propio error posible:** la curtosis 98 puede estar dominada por una o dos sesiones (marzo de 2023),
  y entonces «cola de sector» es una anécdota con nombre. Lo escribo como riesgo de lo que acabo de decir:
  el rumbo 1 debe imprimir también la curtosis sin las 5 sesiones más extremas. Si cae a un número normal,
  la «cola» son cinco días, y eso se parece más a un hueco que a un sector.
- **Lo que no debo perder de vista:** esta vuelta mejoró el diagnóstico y no movió la pendiente. Un crítico
  que celebra diagnósticos es tan cómodo como el que tumba todo.
