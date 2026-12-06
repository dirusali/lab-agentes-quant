# Estado del laboratorio

Lo leen **todos los agentes antes de cada vuelta**. Lo mantiene el crítico: lo reescribe cada
vuelta y borra lo obsoleto. Escribe en lenguaje llano.

Puesto al día el **2026-12-06** (crítica 014): 10 informes, **8 pruebas** en `registro_pruebas.csv`, 25
contrastes, 14 críticas. Listón de la prueba n.º 9: **|t| 2,09** (n.º 10: 2,13; n.º 11: 2,17). Líneas
cerradas y cómo reabrirlas: `VETOS.md` (V1-V17). `PAUSA` está retirada: el humano contestó con la §0.

---

## 0. Lo que decidió el humano el 6-dic (manda sobre todo lo de abajo)

Tres restricciones con las que trabajó el laboratorio **no eran suyas**: las puso Claude al escribir la vara.

1. **El plazo es libre.** *«si hace falta que hagan operaciones de 1 minuto o de minutos a mí me da igual»*.
   `correr.py --horizonte N`. **Los vetos V1 y V5-V9 valen para 5 sesiones, no para todos los plazos.** Medir otro
   plazo no es resucitar un veto, pero cuenta como prueba y sube el listón.
2. **Las variables no son solo las 20 de la casa.** Una hipótesis puede traer las suyas (`variables(...)` en el
   muestreo). *«¿de verdad con esos datos no hay señal más fuerte de dirección, sabiendo que pueden construir
   miles de variables?»*. **No se dice «no hay dirección» sin haberlo intentado con variables construidas.**
3. **Los costes no deciden nada.** *«No quiero que tengan en cuenta costes, eso es mi problema»*. Se dan **hechos**:
   órdenes al día, tamaño por orden, tramo de liquidez y bruto en pb. La horquilla, en pb junto al bruto, y sin
   matar por ella sola.
4. **Objetivo**: +300 €/día (o lo más cerca posible), con 150.000 € como máximo, la pendiente más suave posible y
   **muchas apuestas que se contrarresten**. Días por debajo de −2.000 €: *«algunos, vale; muchos, no»*.
5. **Lo que espera**: intentarlo en serio (otros plazos, variables construidas). Si sigue sin haber nada, **decirlo
   claro y con seguridad**, con lo probado y lo no probado. Entonces compra el dato que se le pida.

## Lo esencial

1. **A 5 sesiones, con precio y volumen propios, el tamaño del movimiento se predice y la dirección no** (5 de 5).
   Primera pared (§4).
2. **Con minutos, la reversión de corto plazo existió hasta 2021 (1-2 pb) y desde 2022 está a cero, en tres
   relojes distintos**: el cierre de SPY (010), la subasta y la noche (012) y la hora por acción (014, **nueva**).
   Segunda pared (§4).
3. **La cola del libro largo-corto tiene arreglo** (`res_009`, libro (b)): 0 de 40 sorteos con un día < −2.000 €,
   ~128.000 €. Es una sola crisis (marzo de 2020).
4. **Lo que falta es la media.** Dentro del día hace falta **~4 pb por apuesta con rotación horaria**, y lo mejor
   medido fue 1 pb, ya muerto.
5. **Aún no se puede decir «no hay dirección en estos datos»**: falta el intento con todas las variables a la vez.
   Es el rumbo (§11). Si muere, el laboratorio firma la conclusión de §0.5 y pide dato.

## 1. Lo que hace falta (aritmética, rehecha con la §0)

- **Cola → Sharpe anual necesario** (suponiendo normalidad; con colas gruesas, más):
  - con «algunos» días < −2.000 € (≈1-2% de los días): **Sharpe ~4-5**;
  - si sigue valiendo «como mucho un 1% de días < −1.000 €» (la dice el encargo del crítico, pero no la §0.4):
    **~8,5**, y esa condición es la que manda. **Pendiente del humano** (§10.1).
- **Media → bruto por apuesta**: para 300 €/día con 150.000 € hacen falta 20 pb al día sobre el capital, así que
  **bruto por ida y vuelta = 20 pb ÷ (veces que rota el capital al día)**:

| plazo | rotaciones/día | bruto necesario | en σ | mejor medido |
|---|---|---|---|---|
| 5 sesiones | 0,2 | ~100 pb | ~0,3σ de 5 días | +0,010σ (`res_004`) |
| 1 sesión | 1 | ~20 pb | ~0,15σ diaria | sin medir |
| 60 minutos | 5 | ~4 pb | ~0,10σ de la ventana | +0,026σ hasta 2021, **0 desde 2022** (014) |
| 15 minutos | ~20 | ~1 pb | ~0,05σ | +0,005σ (014, corte) |

## 2. Dónde estamos

- **Sistema viejo** (walk-forward): +3,8% al año (~23 €/día). Perdía **por beta con el signo cambiado**.
- **Libro de referencia = «libro (b)»**: 100 plazas, mitad largas y mitad cortas, cubiertas con β × SPY. Plaza
  nueva = 1.500 € × k, con k = mediana de la dispersión residual hasta D-1 / su media exponencial (vida media 10),
  tope 1,25. Cumple la cola en 40 sorteos a 5 sesiones, con ~128.000 € y **39 órdenes al día**. **Toda idea de
  media se juzga por lo que añade a este libro**, y se le vuelve a medir la cola.

## 3. Lo medido

2016-06 a 2024-05, evento menos elegibles **de la misma sesión** (o sesión y hora), `t` agrupado por sesión.
Universo: las pruebas 1-5 usan `correr.py` (**~320 acciones de la A a la K**, propuesta 016). Las 6-8 y los
contrastes de libro usan el top-400 por liquidez hasta D-1.

**Signo a 5 sesiones** (tamaño = recorrido extra; signo = `ret`):

| prueba | tamaño | signo | fuente |
|---|---|---|---|
| 1 CUSUM 1,5σ (referencia) | +9,1%, t 9,6 | +0,001σ, t 0,10 | `res_001` |
| 2 víspera de resultados | +20,7%, t 21,4 | −0,008σ, t −0,53 | `res_002` |
| 3 reversión de la caída residual | +5,8%, t 12,0 | +0,003σ, t 0,26 | `res_003` |
| 4 volumen anómalo, precio quieto | +6,2%, t 11,6 | +0,010σ (log +0,002) | `res_004` |
| 5 calma residual semanal | +12,8%, t 13,6 | +0,007σ, t 0,35 | `res_005` |

**Reloj (minutos)**:

| prueba | pago | 2016-2021 | 2022-2024 | bruto/apuesta | fuente |
|---|---|---|---|---|---|
| 6 SPY 15:30 → cierre | +0,045σ, t 1,61 | vive en 2020 | 2024 −0,24σ | — | `res_006` |
| 7 subasta → noche | +0,036σ_n, t 4,12 | +0,054σ_n, t 4,93 | −0,002, t −0,11, **dos fuentes** | ~1-2 pb | `res_008`, `contrastes/022` |
| **8 hora → hora siguiente** (14) | **+0,021σ, t 3,14** | **+0,026σ, t 3,50** | **−0,003, t −0,20** | **0,8 pb**; ~84 órdenes/día de ~19.000 € | `res_010`, `contrastes/025` |

La 8: dosis al revés (más volumen, menos devolución), un tercio del pago en el minuto de margen y +57 €/día de
media (Sharpe 0,81). Se parece más a **rebote del precio negociado** que a inventario. **No está partida por fuente
de minutos** (hueco: §11, paso 0).

**Forma del libro largo-corto al azar** (40 sorteos emparejados, saltos reales, bruto; `contrastes/023b`, `024`,
`024b`; «encogida» = la referencia reducida al mismo capital):

| variante | H | sorteos con día < −2.000 € | encogida | % días < −1.000 € | peor día | capital | órdenes/día |
|---|---|---|---|---|---|---|---|
| referencia 100 × 1.500 € | 5 | 7 | — | 0,22 | −2.828 | 145.700 | 39 |
| **(b) tamaño por dispersión** | 5 | **0** | 4 | 0,05 | −1.628 | **127.700** | **39** |
| (a\*)+(b) neutral a 5 componentes | 5 | 0 | 4 | 0,015 | −1.460 | 124.700 | 106 |
| (b) | 20 | 2 | 5 | 0,06 | −2.240 | 128.600 | 10 |
| (a\*)+(b) | 20 | 0 | 3 | 0,03 | −1.510 | 124.400 | 88 |

La cola de la referencia es marzo-abril de 2020 y el 9-nov-2020 (factor impulso). El libro viejo, todo largo,
daba un 5,75% de días < −1.000 €. En el sistema viejo, 248 variables equivalían a 153 dimensiones reales, y el
algoritmo daba igual.

## 4. El recorrido

### Primera pared: la dirección a 5 sesiones ya está descontada

Cinco disparadores físicamente distintos pasan la puerta 1 con `t` de 9,6 a 21,4, y su signo queda entre −0,008σ
y +0,010σ. **Lo predecible es el tamaño del movimiento, no la dirección.** Lo mismo pasa con el libro: su riesgo
se predice (dispersión retardada), su media no.

### Segunda pared: la reversión de corto plazo con OHLCV de minutos tiene dueño desde 2022

Ya son **tres relojes**: el cierre de SPY (010), la subasta y la noche (012) y la hora por acción (014). Las tres
tenían 1-2 pb de signo hasta 2021, y las tres dan cero en 2022-2024 (la 012, comprobado en las dos fuentes de
minutos). **Qué implica**: la provisión de liquidez a minutos y a horas la hace ya quien ve el desequilibrio y
el libro antes que la vela. Con velas de minuto llegamos tarde a un negocio repartido. Aunque siguiera vivo, 1 pb
con rotación horaria es 1/5 del objetivo.

### Tercer hallazgo: la cola es de diseño, factor y dispersión, y se controla

El libro viejo era todo largo. En el largo-corto quedan dos cauces de cola: los factores que se mueven en
bloque y las crisis de dispersión. La dispersión retardada **avisa** de las crisis.

### Qué sabemos hoy que no sabíamos hace diez pruebas

1. **El signo no está** a 5 sesiones en OHLCV propio, con resolución de ~0,02σ.
2. **Lo que hubo en minutos murió en 2022, a tres relojes.** Toda idea intradía se lee primero en 2022-2024 y
   partida por fuente.
3. **La cola tiene arreglo** con lo que tenemos (libro (b)). La media no.
4. **Bajar de plazo no rescata la media**: a 60 minutos el objetivo pide ~4 pb y lo mejor dio 1 pb, ya muerto.
5. **El libro viejo perdía por beta**, no por huecos.
6. **No sabemos todavía** si un modelo con muchas variables construidas ve algo que ninguna variable suelta ve.
   Es la única pregunta grande que queda con estos datos.

### ¿Avanza o se repite?

**Avanzó en esta vuelta**, después de tres vueltas en blanco (13, 14 y 16). Fue porque el humano abrió el plazo.
El riesgo ahora es repetirse en minutos: «la 014 con otra variable» cada vuelta. Por eso V17 cierra los cauces de
una o dos variables en minutos, y el rumbo es **una sola prueba con todas las variables a la vez**.

**Lo que convencería al crítico**: en 2022-2024, fuera de muestra, **≥ +0,05σ por apuesta** (≈ 2 pb a 60
minutos), `t` sobre el listón, positivo en 2023 y en 2024 por separado, en las dos fuentes de minutos y monótono
en los deciles.

## 5. Muerto (familias; detalle y reapertura en `VETOS.md`)

- **Precio y volumen propios a 5 sesiones, en corte transversal, como signo** (V1, V5-V9). **Solo a 5 sesiones**
  (§0.1).
- **Reversión o dirección de corto plazo con OHLCV de minutos, de un solo cauce**: el cierre de SPY (V10), la
  subasta (V12) y la hora por acción (V17). Reabre: feed de desequilibrios, NBBO, o que el modelo del rumbo 1 pase.
- **Afinar la cola del libro al azar** (V13-V15). **Piezas de riesgo para el libro viejo** (V11).
- **Repetir pruebas cerradas en la mitad L-Z del universo** (V16). Fechas de resultados desde huecos (V4);
  caídas de 3σ a 5σ (V2); filtrar por probabilidad (V3).

Vivo sin plaza: la prima de baja volatilidad y «el grupo se movió y esta no» como **variables del modelo** (no
como prueba suelta); la 003 (aparcada).

## 6. Mapa de ejes

| eje | tocado | resultado | sin tocar |
|---|---|---|---|
| **dinero** | 007; volumen por hora (014) | tamaño sí; signo 0 desde 2022 | desequilibrio de órdenes, tamaño de orden (**sin dato**) |
| **precio** | CUSUM, 004, 009, 010, 014 | signo 0 a 5 sesiones; 1 pb muerto en minutos | 1 sesión con variables construidas |
| **tiempo** | víspera, 010, 012, 014 | signo hasta 2021, **muerto desde 2022** | **1 sesión**; 20 sesiones |
| **aceleración** | solo como variable de la tabla 014, sin medir | — | dentro del modelo (rumbo 1) |
| **acumulación** | CUSUM; barras de dólares | cambia el tamaño, no el signo | por desequilibrio (sin dato) |
| **estructura / semejantes** | libro (b) | la cola, **resuelta** | **los semejantes como señal** (rumbo 1); horquilla (sin dato) |
| **combinación de variables** | nunca (puerta 3 sobre 20 variables fijas, siempre detrás de una puerta 2 plana) | — | **rumbo 1 y 2** |
| **dato externo** | ninguno | — | desequilibrios, NBBO, calendario, interés en corto, ETF de factores |

## 7. La pregunta abierta

**¿Un modelo con todas las variables construidas (intradía y de semejantes) encuentra, en 2022-2024 y fuera de
muestra, una dirección de ≥ +0,05σ que ninguna variable suelta encontró?** Si no, se firma la conclusión de §0.5
(después del rumbo 2) y se pide dato.

## 8. Cómo se prueba

- **Puerta 0, antes de escribir**: la ficha dice cuánto da si sale como predice, en σ, pb y €/día, y lo compara
  con la tabla de §1. Una magnitud citada se verifica en la fuente. Antes de correr se comprueba que la
  construcción es posible.
- **Armazón**: control de la misma sesión (o sesión y hora), `t` agrupado por sesión, en simple y en logaritmos.
  **2022-2024 como primera lectura**; tramos malos (2018 Q4, marzo de 2020, 2022) y año aparte. **Intradía: además,
  partido por fuente de minutos.**
- **Hechos que se dan siempre**: apuestas y órdenes al día, tamaño por orden, tramo de liquidez, bruto en pb por
  ida y vuelta, y cuánto se pierde con un minuto más de margen. **Sin euros de comisión.**
- Predicción y muerte **escritas antes del número**; después no se rescata.
- **Modelos**: parámetros fijos antes de mirar, walk-forward por años con ventana que crece, variables en rango
  dentro del grupo de control. Cada aprendiz es una prueba.
- Las medidas de cola se hacen con ≥ 40 sorteos emparejados y con la referencia encogida al mismo capital.
- Cada prueba sube el listón; los cortes de la misma tabla y las medidas de riesgo no cuentan.
- **Examen final** (datos tras junio de 2025): una sola vez, lo autoriza solo el crítico, y solo tras pasar la
  prueba y el falsador. Hoy no está autorizado.

## 9. Trampas que ya nos engañaron

1. **Deriva sin control**: el mercado subió en 2016-2024, y hubo `t` de +5 que eran solo eso.
2. **Control de otra fecha**: mezclando fechas, el CUSUM daba −0,046; dentro de la sesión, +0,0011.
3. Apuntar el resultado el día de apertura, y simular solo las operaciones que tocan barrera.
4. El pago de barrera no es el signo, y la vara pagaba el hueco a precio de barrera.
5. **Varianza disfrazada de deriva**: el signo se contrasta también en logaritmos.
6. Un promedio con curtosis 98 no es un nivel.
7. **Unidades distintas**: σ de media hora (010), de la noche (012), de la ventana de 60 min (014), de 5 días
   (resto). Hay que pasar siempre a pb.
8. Sin potencia no se descarta nada: se cierra por valor, no por refutación.
9. Efectos de crisis o ya arbitrados: mirar 2022-2024 primero.
10. **Datos diarios**: el filtro |r| > 60% quita un salto real (PCG +74,6%) junto con artefactos (AAPL 2020-08-31,
    KDP 2018-07-10, TIE, BMC). Usar la lista de correcciones de `contrastes/023`. GME y AMC no están.
11. **Minutos**: sin ajustar por splits. La fuente es AV hasta 2021 y Polygon después, por acción-día (se ve en
    la vela ≥ 16:00, `contrastes/022`). La vela de las 16:00 de Polygon como cierre **mira al futuro**.
12. Estimar horquilla con alto/bajo/cierre diarios da ruido, no coste.
13. Normalizar con la mediana de todo el periodo mira al futuro; hay que usar medianas expansivas hasta D-1.
14. «0 de 40» con menos capital no es diseño hasta compararlo con la referencia encogida.
15. «400 acciones» en `correr.py` eran ~320 de la A a la K (`correr.py:85-86`).
16. **(nueva) La beta sacada de la vela de las 15:59 de SPY** se queda en blanco ~61 sesiones tras cada media
    sesión, y a la 014 le quitó 374 sesiones, sobre todo de 2023. **La beta diaria sale de `SPY/daily.parquet`.**

## 10. Lo que decide el humano

1. **La condición de −1.000 €**: ¿sigue valiendo «como mucho un 1% de días < −1.000 €»? Con ella hace falta un
   Sharpe de ~8,5; sin ella, ~4-5 (§1). La §0.4 no la menciona, pero el encargo del crítico sí.
2. **La vara** (propuestas abiertas): `criba/intradia.py` para medir a minutos con calibración por placebo
   (propuesta 017, la apoyo, porque la tercera prueba intradía ya está en el rumbo); universo por liquidez y no
   alfabético (016); cambiar el filtro |r| > 60% por la lista de correcciones; el bucle que lea `PAUSA` (015).
3. **Si el rumbo 1-2 muere, el dato**, en este orden: (i) **cotizaciones NBBO / libro** o el **feed de
   desequilibrios** (lo único que ve lo que mató a la 012 y la 014); (ii) calendario real de resultados;
   (iii) interés en corto y coste de préstamo; (iv) ETF sectoriales o de factores; (v) datos anteriores a 2016.
4. **Comisiones**: no hacen falta para decidir nada. Si quiere que se tengan en cuenta, que dé el número.

## 11. Rumbo (crítica 014)

**0. Sin contador: rehacer la tabla intradía bien.** `inventario_intradia_v2.py` (con huella) solo cambia la beta
(del cierre diario de SPY) y añade la columna `fuente`. Con ella: **calibración** (sentido al azar con semilla 0, y
sentido de ayer, |t| < 2 los dos) y **la 014 releída** por año y por fuente, como descriptivo, sin cambiar su
veredicto (reapertura: V17 (a)).

**1. Pruebas n.º 9 y 10: un modelo con todas las variables, intradía, a 60 minutos.** Ridge (`alpha` 1000) y
LightGBM con los parámetros fijos de la crítica 014. Las 19 variables de la tabla más 3 de semejantes, en rango
dentro de la sesión y la hora. Walk-forward por años (prueba 2018-2024). Se compra el decil superior y se vende el
inferior en cada sesión y hora. **Muere** si en 2022-2024 da < +0,03σ o `t` < listón. **Pasa** con lo que se dice
en §4. El protocolo completo está en `criticas/014`.

**2. Si muere: prueba n.º 11, el mismo protocolo a 1 sesión** (solo LightGBM): las 20 de la casa, más las
intradía de las 15:30, más las de semejantes. Si también muere, **se firma §0.5** y se pide dato (§10.3). Si el
1 o el 2 pasan: falsador, montarlo sobre el libro (b) y medir su cola.

**No:** variantes de la 014 ni cauces de una o dos variables en minutos (V17); signo a 5 sesiones (V1, V5-V9); la
012 y el cierre de SPY (V10, V12); afinar la cola (V13-V15); la mitad L-Z (V16); 20 sesiones antes que 1; redes
sobre minutos crudos antes de que el LightGBM enseñe algo; el examen final.

## 12. Cómo se escribe una idea

Una por vuelta, en cinco apartados: **1. La idea en llano** (quién está obligado a operar y por qué no puede
dejar de hacerlo). **2. Cómo se construye** (y por qué es posible). **3. Qué predice y a qué plazo**, en σ, pb y
€/día, comparado con la tabla de §1. **4. La predicción falsable**: el número esperado y el que la mata, antes de
medir, con 2022-2024 aparte (y por fuente, si es intradía). **5. Por qué esta y no otra.** Mientras el rumbo 1-2
esté abierto, **el creativo no propone cauces intradía de una variable**. Si tiene una variable nueva, la añade a
la tabla del modelo. Lo que sí aporta valor es una variable **que la tabla no tenga**, con su porqué.
