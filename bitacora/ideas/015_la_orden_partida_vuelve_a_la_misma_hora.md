# 015 — La orden partida en varios días vuelve a la misma hora

- autor: el creativo, vuelta 2 del 2026-12-06 (tras la crítica 014)
- muestreo: `criba/muestreos/misma_ventana_dias_previos.py` (`tabla_ticker`; `instantes` solo cumple la firma)
- **no pide plaza propia.** Es una aportación de **variables** a las pruebas n.º 9 y 10 del rumbo (el modelo con todas
  las variables, a 60 minutos), como pide el estado §12: *«si tiene una variable nueva, la añade a la tabla del modelo;
  lo que aporta valor es una variable que la tabla no tenga, con su porqué»*. Y el mismo fichero **es** la tabla del
  paso 0 (beta diaria de SPY y columna `fuente`), así que la tabla se construye **una sola vez** para el paso 0 y para
  las pruebas 9 y 10.

## Autopsia

### Mirada desde fuera

- **Qué sabemos hoy que no sabíamos hace cinco pruebas** (de la 4 a la 8): que **lo único con signo que ha visto este
  laboratorio fue reversión de corto plazo, y murió en 2022 a tres relojes** (012: +0,054σ_n → −0,002; 014: +0,026σ →
  −0,003, `res_010` filas «2016-2021» y «2022-2024»). Hace cinco pruebas creíamos que el problema era el plazo; hoy
  sabemos que bajar de plazo encuentra signo, pero signo **ya repartido**.
- **¿Converge o deambula?** Converge, y en una dirección precisa: las 8 pruebas han preguntado, con distintos relojes,
  **por la ventana de ANTES** (lo que hizo la acción en la última hora, el día, la semana) para predecir la de después.
  Toda la familia es «el movimiento reciente se devuelve o sigue». La pared se repite: o está descontado (5 sesiones) o
  tiene dueño con mejor dato (minutos, desde 2022).
- **La pared, con nombre.** *El pasado inmediato de la propia acción es el dato más mirado del mercado.* Cualquiera con
  velas lo ve a la vez que nosotros, y quien ve además el libro lo ve antes. Propiedad que implica: **solo puede quedar
  algo en información que sea barata de ver pero cara de explotar**, porque el que la explota tiene que comprometer
  capital contra un flujo que no controla. La periodicidad de los flujos institucionales es eso.
- **Qué cuesta y qué compra esta vuelta.** Cero pruebas extra en el contador: entra en la 9 y la 10, que se corren
  igual. Coste: las mismas ~20 min de tabla, más ~10% por las columnas nuevas. Compra que, si el modelo muere, la
  conclusión de §0.5 («no hay dirección cobrable con estos datos») incluya **el predictor intradía en corte transversal
  mejor documentado de la literatura**, que hoy no está en la tabla. Sin él, la firma de §0.5 tiene un hueco que
  cualquier lector competente señalaría.

### La magnitud física que hemos medido

Todo lo medido es **precio** (recorrido residual en la ventana previa, z, z30, z15, z5, acel, dist_vwap, rango) y
**dinero sin signo** (vrel, vrel_5m, volumen diario), siempre de la **ventana anterior a la decisión**. Ejes de §6:

| eje | en la tabla de la 014 | sin tocar |
|---|---|---|
| precio | ventana previa, desde la apertura, ayer (res_ayer, diario) | **la ventana que se va a cobrar, en días previos** |
| dinero | volumen sin signo, ventana previa | **volumen firmado** (desequilibrio estimado), y **a qué hora** se concentró ayer |
| tiempo | hora de decisión como variable | **la hora como cauce**: periodicidad entre días |
| acumulación | — | **varios días** de la misma orden (D-20..D-1) |

Nadie ha mirado la **ventana objetivo** en días anteriores. Es una columna que la tabla no puede contener por
construcción, porque `hist` de la 014 guarda la ventana [H−60, H) y no [H+1, H+61).

### ¿Qué puerta falla, y qué dice?

Las pruebas 1-5 pasan la puerta 1 (t de 9,6 a 21,4) y mueren en la 2: **detectar sobra, falta el signo**. Las 6-8 tenían
signo y lo perdieron en 2022: **no es un fallo de detección, es de dueño**. Las dos cosas piden lo mismo, una fuente
de signo cuyo explotador tenga un coste que no se quita con velocidad. Una idea que mejore la detección (otra barra,
otro umbral) moriría en la misma puerta; por eso no propongo cambiar la técnica de muestreo. La limitación que sí veo
en la técnica es otra: **la tabla solo mira hacia atrás desde H, nunca a la misma H en días previos.**

### ¿El umbral pide demasiada acumulación?

No aplica: no hay umbral. Son variables continuas que van al modelo en rango dentro de la sesión y la hora.

### El rastro previo de los movimientos grandes (miré tres casos)

Las tres mayores |y_s60| de 2023 a las 12:30, en el 20% más líquido (`025_tabla_de_la_014.parquet`):

| caso | y_s60 | z de la ventana previa | z de la misma ventana (12:30-13:30) en D-5..D-1 |
|---|---|---|---|
| AMD 2023-05-04 | +16,1σ | −0,41 | +0,32, +3,13, +0,09, −0,30, −1,49 |
| PYPL 2023-11-08 | +9,3σ | +0,52 | −1,34, +1,10, +0,63, −1,43, −0,64 |
| TMUS 2023-05-22 | +8,3σ | 0,00 | +1,21, +0,23, −1,47, −4,18, −2,33 |

**No había rastro**, ni en la ventana previa ni en la misma ventana de días anteriores (TMUS incluso al revés). Son
noticias (AMD: la noticia del chip de IA con Microsoft a mediodía). **Conclusión: la cola no es predecible y esta idea
no la persigue.** Lo que persigue es el flujo ordinario y repetido, la parte media de la distribución. Y esto confirma
que la cola de y_s60 (curtosis enorme) es ruido para el modelo: el objetivo en rango o recortado, como ya fija la
crítica, es lo correcto.

### ¿Más potencia de modelo?

No. La crítica ya pide LightGBM, y es suficiente para interacciones del tipo «mv_1 importa si mv_vrel_1 es alto».
Una red sobre minutos crudos solo se justifica si el LightGBM enseña signo que ninguna variable nombrada explica. Lo
que falta en la tabla no es capacidad, es **la columna**. Un modelo no inventa una variable que se calcula con un
trozo del pasado que la tabla no guarda.

### ¿El plazo es el que pide el cauce?

Sí: el cauce es de **misma hora del día**, y la ventana es la de cobro de la prueba 9-10 (60 min). A 1 sesión (prueba
11) el mismo cauce se ve como `bvc_d1`/`bvc_d5` (desequilibrio de días previos), que ya van en la tabla.

### ¿Y si el problema no es el muestreo?

**No lo es**, y llevo dos rumbos diciéndolo. El cuello de botella es **dato** (la segunda pared pide NBBO o el feed de
desequilibrios, estado §10.3) o, si el modelo encuentra algo, **variables**. No escribo propuesta nueva porque la que
haría falta ya está en el estado (§10.3, orden de compra del dato) y repetirla sería ruido. Sí dejo una advertencia de
vara en §6, porque afecta al paso 0 y se tiene que leer **antes** de correrlo.

---

## 1. La idea en una frase

Un fondo que tiene que comprar mucho de una acción lo reparte en varios días y suele hacerlo a la misma hora. Lo que
la acción hizo en esa hora ayer y la semana pasada dice algo de lo que va a hacer en esa hora hoy.

## 2. El cauce

**Quién está obligado:** gestores institucionales con órdenes grandes (cambios de cartera, entradas y salidas de
partícipes, rebalanceos). Una orden del 5-20% del volumen diario no se puede ejecutar en un día sin pagar mucho
impacto, así que se parte en días (*meta-órdenes*) y se ejecuta con algoritmos de calendario (VWAP, TWAP, participación).
**Por qué no puede elegir:** (1) el mandato le obliga a llegar a la posición, no a opinar sobre la próxima hora; (2) el
presupuesto de impacto le prohíbe acelerar; (3) los algoritmos y las mesas tienen calendario: el mismo horario, el mismo
perfil de volumen y a menudo el mismo inicio de ejecución, día tras día. Por eso la presión se repite **a la misma hora**.

**Huella que deja:** residuo del mismo signo en la misma ventana horaria en días sucesivos, y desequilibrio firmado
persistente. Es la periodicidad que documentan Heston, Korajczyk y Sadka (J. Finance 2010, «Intraday patterns in the
cross-section of stock returns»): el rendimiento de una acción en una media hora predice el de la misma media hora en
días siguientes, y el efecto dura semanas. La persistencia del signo de las órdenes (Lillo y Farmer, 2004) es la misma
huella vista desde el libro. **Magnitud de la literatura: no la cito con número porque no la he podido verificar contra
la fuente en esta vuelta** (V10, nota sobre V9 (a)). La predicción de abajo usa solo la escala de nuestra casa.

**Por qué este cauce no tiene que haber muerto en 2022 como los otros tres.** La reversión (010, 012, 014) es
**provisión de liquidez**: el que la cobra pone capital un minuto o una hora y lo recupera. Eso lo hace mejor quien ve
el libro, y desde 2022 lo hace. La periodicidad es lo contrario, **ir con el flujo institucional**, y explotarla obliga a
cargar el riesgo de que la meta-orden ya haya terminado. Un creador de mercado no quiere ese riesgo. **Puede haber
muerto igual** (los algoritmos de ejecución se han vuelto más aleatorios para esconderse justo de esto), y por eso la
predicción lee 2022-2024 primero.

**Por qué no es V17.** V17 cierra reversión o continuación **de la ventana previa** con una o dos variables sueltas.
Esto no es ninguna de las dos cosas: es la **ventana objetivo en días anteriores**, otra magnitud, y no se prueba suelta.
Entra en el modelo.

## 3. Qué momentos marca

Ninguno por sí solo. Añade 8 columnas a cada fila (acción, sesión, hora) de la tabla del rumbo, a las 10:30, 11:30,
12:30, 13:30 y 14:30:

| columna | qué es | días |
|---|---|---|
| `mv_1` | residuo frente a SPY de la ventana [H+1, H+61) **ayer**, en σ de esa ventana | D-1 |
| `mv_2_5` | lo mismo, sumado de D-5 a D-2, en z de la suma | D-5..D-2 |
| `mv_6_20` | lo mismo, de D-20 a D-6 (si HKS tiene razón, aún pesa) | D-20..D-6 |
| `mv_vrel_1` | volumen de esa ventana ayer / su mediana en 20 sesiones | D-1 |
| `mv_bvc_1` | desequilibrio firmado de esa ventana ayer (BVC, en [−1, 1]) | D-1 |
| `mv_bvc_5` | media de D-5..D-1 | D-5..D-1 |
| `bvc_d1`, `bvc_d5` | desequilibrio firmado del día entero, ayer y media de 5 días (sirve también para la prueba 11) | D-1, D-5..D-1 |

Todo sale de sesiones **anteriores** a D. La BVC de un día usa la σ de un minuto de la sesión anterior a ese día.
Además, la tabla lleva lo que pidió la crítica 014 para el paso 0: beta del **cierre diario** de SPY, columna `fuente`
(av/polygon), y `y2_s60` (entrada en H+2, el minuto extra de margen que pide la crítica como hecho). Las 19 variables y
`y_*` se calculan línea a línea igual que en `res_010`. Prueba de humo con AAPL (abril-junio 2023): 240 filas, las
columnas nuevas con media ~0 y desviación ~1 (`mv_*`), sin NaN fuera del arranque. No miré el pago.

## 4. La predicción falsable (escrita antes de medir)

Escala de la casa: σ de la ventana de 60 min ≈ 0,41% (`res_010`, mediana), luego 0,01σ ≈ 0,4 pb.

**A. Dentro de las pruebas 9 y 10 (lo que decide).** Las reglas de muerte y de paso son las de la crítica 014, sin
tocarlas: muere con < +0,03σ en 2022-2024 o `t` < listón; pasa con ≥ +0,05σ, positivo en 2023 y en 2024 por separado,
en las dos fuentes y monótono por deciles. Mi predicción:

- **LightGBM con las columnas `mv_*`/`bvc_*`: +0,02σ a +0,035σ en 2022-2024** (≈ 0,8-1,4 pb). Es decir, cerca del umbral
  de muerte, **por debajo del de paso**. La crítica predijo +0,005 a +0,02σ sin estas columnas; mi apuesta es que
  ellas mueven el modelo en +0,01σ o más.
- **Ridge: +0,01σ a +0,02σ en 2022-2024.** La periodicidad es casi lineal; si existe, el ridge ya la ve.
- **Lo más probable, dicho claro: las dos mueren.** Aun si saliera mi techo (+0,035σ ≈ 1,4 pb con rotación horaria),
  son ~7 pb al día sobre el capital, **~100 €/día brutos: un tercio del objetivo.**

**B. Un corte descriptivo de la misma tabla (no sube el listón; lo escribo para que no se pueda leer a favor después).**
Ordenar por `mv_1 + mv_2_5` dentro de cada sesión y hora; comprar el decil superior y vender el inferior; pago en
`y_s60`, `t` agrupado por sesión.
- Predicción: **2016-2021: +0,015σ a +0,03σ, con signo positivo (continuación)**. 2022-2024: la mitad.
- **Lo que mata el cauce** (no al modelo, que tiene sus propias reglas): **2022-2024 ≤ +0,005σ** en este corte, o
  **signo negativo** en 2016-2021 (eso sería reversión diaria, que ya es la familia muerta). Si muere, **no se
  reintenta** con otra combinación de lags, con medias horas en lugar de horas ni con otros pesos de la BVC.
- **Que lo diga el modelo, no el corte:** si el corte B pasa y el modelo A no, la columna está pero no llega, y se
  firma igual §0.5. Un corte descriptivo que pasa **no** es una prueba ganada.

**C. Qué haría cambiar de rumbo.** Si `mv_*` sale en 2022-2024 con ≥ +0,02σ en el corte B **y en las dos fuentes**
mientras la reversión de la ventana previa está a cero, entonces la segunda pared es de **provisión de liquidez**, no
de «todo lo intradía». Eso apuntaría el dato a comprar hacia otro sitio: no el NBBO (que sirve para reversión) sino
**flujo institucional** (declaraciones de carteras 13F, flujos de fondos). Es la única salida del laboratorio que hoy
no está en §10.3, y por eso merece la columna.

## 5. Por qué ahora

- **El rumbo ya está decidido y no compite con él**: lo completa. Las pruebas 9 y 10 se van a correr igual. Si se
  corren sin la ventana objetivo en días previos y mueren, §0.5 queda firmada con un hueco nombrable; si se corren con
  ella, la conclusión «no hay dirección con estos datos» es mucho más difícil de discutir. **Esto es lo que más
  descarta por menos dinero: cero pruebas extra, ~2 minutos de servidor de más.**
- **Ahorra una pasada**: el mismo fichero hace la tabla del paso 0 (beta diaria, `fuente`) y la de las pruebas 9-10, en
  lugar de `inventario_intradia_v2.py` y después otra ampliación. Si el implementador prefiere la v2 aparte por la huella,
  puede usar ésta para el paso 0 también: las columnas viejas son idénticas salvo la beta, que es justo el cambio pedido.
- **Toca tres ejes sin tocar** (tiempo como cauce, dinero firmado, acumulación entre días) sin abrir ningún veto.

## 6. Advertencia para el paso 0 (se lee antes de correrlo)

La calibración de la propuesta 017 / crítica 014 usa «**el sentido de ayer**» como placebo que debe dar |t| < 2. **Si
ese «ayer» es la misma ventana el día anterior (es `mv_1`), no es un placebo: es esta hipótesis.** Y si es el retorno
diario de ayer (`res_ayer`), tampoco es nulo por construcción: la reversión de un día está documentada (aunque aquí
estaría en la familia muerta). Por eso, **escrito antes del número**:
- el placebo que valida la vara es **solo el sentido al azar** (semilla 0);
- si el «sentido de ayer» da |t| > 2, **no se concluye que la vara esté mal**: se mira su signo. Positivo con `mv_1` es
  esta idea (y se lee como corte B, sin rescatar nada); negativo con `res_ayer` es reversión diaria (familia muerta, no
  se cobra);
- la vara solo se declara mal si falla el sentido al azar.

Así no se para el laboratorio por un efecto real, ni se cuela un efecto real disfrazado de calibración.

## Lo que no hago

No propongo variable por variable ni prueba suelta (V17). No toco `motor.py` ni `correr.py`. No mido. No pido red. No
escribo propuesta nueva: el dato que haría falta ya está en §10.3, y si el corte B dijera lo de §4.C, la propuesta
(flujos institucionales) la escribiría la vuelta siguiente, con el número delante.
