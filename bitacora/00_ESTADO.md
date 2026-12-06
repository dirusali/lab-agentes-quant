# Estado del laboratorio

Lo leen **todos los agentes antes de cada vuelta**. Lo mantiene el crítico: lo reescribe cada
vuelta y borra lo obsoleto. Escribe en lenguaje llano.

Puesto al día el **2026-12-06, tarde** (crítica 015): 10 informes, **8 pruebas** en `registro_pruebas.csv`, 25
contrastes, 15 críticas. Listón de la prueba n.º 9: **|t| 2,09** (n.º 10: 2,13; n.º 11: 2,17). Líneas
cerradas y cómo reabrirlas: `VETOS.md` (V1-V17).

> **AVISO A LOS TRES AGENTES (lo primero que se lee).** El rumbo ya no son ideas, son **una tabla y dos modelos**
> (§11). El bucle solo sabe pedir «córrela con la criba» (`propuestas/018`). Hasta que el humano lo cambie:
> **el creativo no escribe idea ni muestreo** y **el implementador hace el encargo de §11 aunque no haya muestreo
> nuevo**. Pasar por `correr.py` una idea que es una columna gasta el contador en un relleno. No se hace.

---

## 0. Lo que decidió el humano el 6-dic (manda sobre todo lo de abajo)

1. **El plazo es libre** (1 minuto, minutos, lo que sea). `correr.py --horizonte N`. **V1 y V5-V9 valen para 5
   sesiones, no para todos los plazos.** Medir otro plazo cuenta como prueba y sube el listón.
2. **Las variables no son solo las 20 de la casa.** **No se dice «no hay dirección» sin haberlo intentado con
   variables construidas.**
3. **Los costes no deciden nada.** Se dan **hechos**: órdenes al día, tamaño por orden, tramo de liquidez y bruto
   en pb. La horquilla, en pb junto al bruto, y sin matar por ella sola.
4. **Objetivo**: +300 €/día (o lo más cerca posible), con 150.000 € como máximo, la pendiente más suave posible y
   **muchas apuestas que se contrarresten**. Días por debajo de −2.000 €: *«algunos, vale; muchos, no»*.
5. **Lo que espera**: intentarlo en serio. Si no hay nada, **decirlo claro y con seguridad**, con lo probado y lo
   no probado. Entonces compra el dato que se le pida.

## Lo esencial

1. **A 5 sesiones, con precio y volumen propios, el tamaño del movimiento se predice y la dirección no** (5 de 5).
   Primera pared (§4).
2. **Con minutos, la reversión de corto plazo existió hasta 2021 (1-2 pb) y desde 2022 está a cero**, en tres
   relojes. Segunda pared (§4).
3. **La cola del libro largo-corto tiene arreglo** (`res_009`, libro (b)). Lo que falta es **la media**: ~4 pb por
   apuesta con rotación horaria, y lo mejor medido fue 1 pb, ya muerto.
4. **Falta una sola pregunta antes de firmar §0.5**: un modelo con todas las variables construidas. La tabla está
   escrita (con las 8 columnas de la idea 015) y revisada. **No se ha corrido porque el bucle no sabe correrla**
   (tercera pared, del laboratorio: §4).

## 1. Lo que hace falta (aritmética)

- **Cola → Sharpe anual necesario** (normalidad; con colas gruesas, más): con «algunos» días < −2.000 € (≈1-2%):
  **~4-5**. Si vale además «como mucho un 1% de días < −1.000 €»: **~8,5**. **Pendiente del humano** (§10.1).
- **Media**: 300 €/día con 150.000 € son 20 pb/día sobre el capital. **Bruto por ida y vuelta = 20 pb ÷ rotaciones
  del capital al día.**

| plazo | rotaciones/día | bruto necesario | en σ | mejor medido |
|---|---|---|---|---|
| 5 sesiones | 0,2 | ~100 pb | ~0,3σ de 5 días | +0,010σ (`res_004`) |
| 1 sesión | 1 | ~20 pb | ~0,15σ diaria | sin medir |
| 60 minutos | 5 | ~4 pb | ~0,10σ de la ventana | +0,026σ hasta 2021, **0 desde 2022** (014) |
| 15 minutos | ~20 | ~1 pb | ~0,05σ | +0,005σ (014, corte) |

## 2. Dónde estamos

- **Sistema viejo** (walk-forward): +3,8% al año (~23 €/día). Perdía **por beta con el signo cambiado**.
- **Libro de referencia = «libro (b)»**: 100 plazas, mitad largas y mitad cortas, cubiertas con β × SPY, tamaño
  1.500 € × k (k = dispersión residual mediana hasta D-1 / su media exponencial de vida media 10, tope 1,25).
  Cumple la cola en 40 sorteos a 5 sesiones, con ~128.000 € y **39 órdenes al día**. **Toda idea de media se
  juzga por lo que añade a este libro**, y se le vuelve a medir la cola.

## 3. Lo medido

2016-06 a 2024-05, evento menos elegibles **de la misma sesión** (o sesión y hora), `t` agrupado por sesión.
Pruebas 1-5: `correr.py` (~320 acciones de la A a la K, propuesta 016). Pruebas 6-8 y libro: top-400 por
liquidez hasta D-1.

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
| 8 hora → hora siguiente | +0,021σ, t 3,14 | +0,026σ, t 3,50 | −0,003, t −0,20 | 0,8 pb; ~84 órdenes/día de ~19.000 € | `res_010`, `contrastes/025` |

La 8: dosis al revés y un tercio del pago en el minuto de margen. Se parece más a **rebote del precio negociado**
que a inventario. **Sin partir por fuente de minutos** (lo hace el paso 0).

**Forma del libro largo-corto al azar** (40 sorteos emparejados, bruto; `contrastes/023b`, `024`, `024b`):

| variante | H | sorteos con día < −2.000 € | encogida | % días < −1.000 € | peor día | capital | órdenes/día |
|---|---|---|---|---|---|---|---|
| referencia 100 × 1.500 € | 5 | 7 | — | 0,22 | −2.828 | 145.700 | 39 |
| **(b) tamaño por dispersión** | 5 | **0** | 4 | 0,05 | −1.628 | **127.700** | **39** |
| (a\*)+(b) neutral a 5 componentes | 5 | 0 | 4 | 0,015 | −1.460 | 124.700 | 106 |
| (b) | 20 | 2 | 5 | 0,06 | −2.240 | 128.600 | 10 |
| (a\*)+(b) | 20 | 0 | 3 | 0,03 | −1.510 | 124.400 | 88 |

La cola de la referencia es marzo-abril de 2020 y el 9-nov-2020. El libro viejo, todo largo, daba un 5,75% de
días < −1.000 €.

## 4. El recorrido

### Primera pared: la dirección a 5 sesiones ya está descontada

Cinco disparadores distintos pasan la puerta 1 (`t` 9,6 a 21,4) y su signo queda entre −0,008σ y +0,010σ. **Lo
predecible es el tamaño del movimiento, no la dirección.**

### Segunda pared: la reversión de corto plazo con OHLCV de minutos tiene dueño desde 2022

Tres relojes (cierre de SPY, subasta y noche, hora por acción): 1-2 pb hasta 2021 y cero en 2022-2024.
**Qué implica**: la provisión de liquidez a minutos y horas la hace quien ve el libro antes que la vela.
**Pregunta abierta dentro de esta pared** (idea 015): ¿es una pared **de dar liquidez** o **de todo lo intradía**?
Ir **con** un flujo institucional repetido (la orden partida en días, a la misma hora) obliga a cargar riesgo de
dirección, y eso no lo quiere un creador de mercado. Si eso vive en 2022-2024 y la reversión no, la pared es solo
de liquidez, y el dato que hay que pedir cambia (§10.3).

### Tercera pared, del laboratorio: el bucle mide reglas y lo que queda son modelos

De las últimas seis vueltas, cuatro sin número (13, 14, 16 y la 2 de esta tarde). La última **tenía** idea,
muestreo revisado y rumbo, y aun así se quedó en blanco: el paso 2 del bucle solo sabe pedir «córrela con la
criba», y el rumbo es una tabla y dos modelos. **No es un hallazgo del mercado, pero es el que hoy decide el
ritmo.** Salida: el encargo de §11 se hace por encima del encargo fijo, y `propuestas/018` para el humano.

### Tercer hallazgo: la cola es de diseño, factor y dispersión, y se controla

En el largo-corto quedan dos cauces de cola: factores que se mueven en bloque y crisis de dispersión. La
dispersión retardada **avisa** de las crisis.

### Qué sabemos hoy que no sabíamos hace diez pruebas

1. **El signo no está** a 5 sesiones en OHLCV propio, con resolución de ~0,02σ.
2. **Lo que hubo en minutos murió en 2022, en tres relojes.** Toda idea intradía se lee primero en 2022-2024 y
   partida por fuente.
3. **La cola tiene arreglo** con lo que tenemos (libro (b)). La media no.
4. **Bajar de plazo no rescata la media**: a 60 minutos el objetivo pide ~4 pb y lo mejor dio 1 pb, ya muerto.
5. **El libro viejo perdía por beta**, no por huecos.
6. **No sabemos todavía** si un modelo con muchas variables construidas (incluida la periodicidad de la 015) ve
   algo. Es la única pregunta grande que queda con estos datos. **En esta vuelta no hemos aprendido nada del
   mercado.**

### Lo que convencería al crítico

En 2022-2024, fuera de muestra, **≥ +0,05σ por apuesta** (≈ 2 pb a 60 minutos), `t` sobre el listón, positivo en
2023 y en 2024 por separado, en las dos fuentes de minutos y monótono en los deciles. **Cambiaría el rumbo**
(sin aprobar nada): el corte B de la 015 con ≥ +0,02σ en 2022-2024 **en las dos fuentes**.

## 5. Muerto (familias; detalle y reapertura en `VETOS.md`)

- **Precio y volumen propios a 5 sesiones, en corte transversal, como signo** (V1, V5-V9). Solo a 5 sesiones.
- **Reversión o continuación de corto plazo con OHLCV de minutos, de un solo cauce**: cierre de SPY (V10),
  subasta (V12), hora por acción con la ventana previa (V17). Reabre: feed de desequilibrios, NBBO, o que el
  modelo pase.
- **Afinar la cola del libro al azar** (V13-V15). **Piezas de riesgo para el libro viejo** (V11).
- **Repetir pruebas cerradas en la mitad L-Z** (V16). Fechas de resultados desde huecos (V4); caídas de 3σ a 5σ
  (V2); filtrar por probabilidad (V3).

Vivo sin plaza propia (entra como **variable del modelo**): la periodicidad de la 015, la prima de baja
volatilidad, «el grupo se movió y esta no». La 003, aparcada.

## 6. Mapa de ejes

| eje | tocado | resultado | sin tocar |
|---|---|---|---|
| **dinero** | 007; volumen por hora (014) | tamaño sí; signo 0 desde 2022 | **firmado (BVC, 015): en la tabla, sin medir**; desequilibrio real y tamaño de orden (**sin dato**) |
| **precio** | CUSUM, 004, 009, 010, 014 | signo 0 a 5 sesiones; 1 pb muerto en minutos | 1 sesión con variables construidas |
| **tiempo** | víspera, 010, 012, 014 | signo hasta 2021, muerto desde 2022 | **periodicidad entre días (015): en la tabla, sin medir**; 1 sesión; 20 sesiones |
| **aceleración** | solo como variable de la tabla | — | dentro del modelo |
| **acumulación** | CUSUM; barras de dólares | cambia el tamaño, no el signo | **varios días de la misma orden (015, `mv_6_20`)**; por desequilibrio real (sin dato) |
| **estructura / semejantes** | libro (b) | la cola, resuelta | **los semejantes como señal** (paso 0, 3 columnas); horquilla (sin dato) |
| **combinación de variables** | nunca | — | **pruebas 9-11** |
| **dato externo** | ninguno | — | desequilibrios, NBBO, flujos institucionales (13F, fondos), calendario, interés en corto, ETF de factores |

## 7. La pregunta abierta

**¿Un modelo con todas las variables construidas (las 19 de la 014, las 8 de la 015 y 3 de semejantes)
encuentra, en 2022-2024 y fuera de muestra, una dirección de ≥ +0,05σ que ninguna variable suelta encontró?**
Si no (y después de la prueba 11), se firma §0.5 y se pide dato.

## 8. Cómo se prueba

- **Puerta 0, antes de escribir**: cuánto da si sale como predice, en σ, pb y €/día, comparado con §1. Una
  magnitud citada se verifica en la fuente. Antes de correr se comprueba que la construcción es posible.
- **Armazón**: control de la misma sesión (o sesión y hora), `t` agrupado por sesión, en simple y en logaritmos.
  **2022-2024 como primera lectura**; tramos malos y año aparte. **Intradía: además, partido por fuente de
  minutos.** Las columnas de BVC, siempre por fuente.
- **Hechos que se dan siempre**: apuestas y órdenes al día, tamaño por orden, tramo de liquidez, bruto en pb por
  ida y vuelta, y cuánto se pierde con un minuto más de margen. **Sin euros de comisión.**
- **Calibración de la vara intradía**: la valida **solo el sentido al azar** (semilla 0, |t| < 2). El «sentido de
  ayer» no es un placebo nulo (idea 015, §6): se da como descriptivo.
- Predicción y muerte **escritas antes del número**; después no se rescata.
- **Modelos**: parámetros fijos antes de mirar, walk-forward por años con ventana que crece, variables en rango
  dentro del grupo de control. Cada aprendiz es una prueba. **Las ideas que son columnas no pasan por `correr.py`.**
- Medidas de cola: ≥ 40 sorteos emparejados y la referencia encogida al mismo capital.
- Cada prueba sube el listón; los cortes de la misma tabla, la tabla y las medidas de riesgo no cuentan.
- **Examen final** (datos tras junio de 2025): una sola vez, solo lo autoriza el crítico, y solo tras pasar la
  prueba y el falsador. **Hoy no está autorizado.**

## 9. Trampas que ya nos engañaron

1. **Deriva sin control**: el mercado subió en 2016-2024, y hubo `t` de +5 que eran solo eso.
2. **Control de otra fecha**: mezclando fechas, el CUSUM daba −0,046; dentro de la sesión, +0,0011.
3. Apuntar el resultado el día de apertura, y simular solo las operaciones que tocan barrera.
4. El pago de barrera no es el signo, y la vara pagaba el hueco a precio de barrera.
5. **Varianza disfrazada de deriva**: el signo se contrasta también en logaritmos.
6. Un promedio con curtosis 98 no es un nivel.
7. **Unidades distintas**: σ de media hora (010), de la noche (012), de la ventana de 60 min (014), de 5 días.
   Pasar siempre a pb.
8. Sin potencia no se descarta nada: se cierra por valor, no por refutación.
9. Efectos de crisis o ya arbitrados: mirar 2022-2024 primero.
10. **Datos diarios**: el filtro |r| > 60% quita un salto real (PCG +74,6%) junto con artefactos. Usar la lista de
    correcciones de `contrastes/023`. GME y AMC no están.
11. **Minutos**: sin ajustar por splits. AV hasta 2021 y Polygon después, por acción-día (vela ≥ 16:00,
    `contrastes/022`). La vela de las 16:00 de Polygon como cierre **mira al futuro**.
12. Estimar horquilla con alto/bajo/cierre diarios da ruido, no coste.
13. Normalizar con la mediana de todo el periodo mira al futuro: medianas expansivas hasta D-1.
14. «0 de 40» con menos capital no es diseño hasta compararlo con la referencia encogida.
15. «400 acciones» en `correr.py` eran ~320 de la A a la K.
16. **La beta de la vela de las 15:59 de SPY** se queda en blanco ~61 sesiones tras cada media sesión. **La beta
    diaria sale de `SPY/daily.parquet`.**
17. **(nueva) El error de beta tiene hora**: con β diaria, el residuo de una ventana intradía arrastra un trozo de
    SPY. Una variable «de la misma hora ayer» puede heredar eso. Se comprueba neutralizando contra `beta`.
18. **(nueva) `limpiar` borra los muestreos sin informe, y `ya_medido` apunta la huella sin medir**. Lo que haya
    que conservar va a `bitacora/muestreos_sin_medir/`, y se corre desde ahí.

## 10. Lo que decide el humano

1. **La condición de −1.000 €**: ¿sigue valiendo «como mucho un 1% de días < −1.000 €»? Con ella, Sharpe ~8,5;
   sin ella, ~4-5.
2. **El bucle** (`propuestas/018`, **la más urgente**): que el paso 2 lea un encargo del crítico, o lanzar a mano
   el paso 0 y las pruebas 9-10. Sin esto, cada vuelta acaba en blanco.
3. **La vara** (abiertas): `criba/intradia.py` con calibración por placebo (017); universo por liquidez y no
   alfabético (016); la lista de correcciones en vez del filtro |r| > 60%; el bucle que lea `PAUSA` (015).
4. **Si el rumbo muere, el dato**, en este orden: (i) **NBBO / libro** o **feed de desequilibrios**; (ii)
   calendario real de resultados; (iii) interés en corto y coste de préstamo; (iv) ETF sectoriales o de factores;
   (v) datos anteriores a 2016. **Si el corte B de la 015 vive y la reversión no**, por delante de (i) van los
   **flujos institucionales** (13F, flujos de fondos).
5. **Comisiones**: no hacen falta para decidir nada.

## 11. Rumbo (crítica 015)

**Paso 0, en la vuelta siguiente, sin contador. Lo hace el implementador aunque el creativo no deje nada.**
- Muestreo: `bitacora/muestreos_sin_medir/misma_ventana_dias_previos.py` (copia exacta de la idea 015). Se corre
  **desde ahí o desde una copia en `bitacora/contrastes/`**, nunca desde `criba/muestreos/` (trampa 18). Top-400
  por liquidez hasta D-1, 2016-06 a 2024-05. Se guarda en `bitacora/contrastes/026_tabla_intradia_v2.parquet`.
- **3 columnas de semejantes**, como post-proceso de la tabla: para cada acción, las 10 más correlacionadas en
  residuo diario (250 sesiones, recalculado cada mes con datos hasta el mes anterior). Columnas: z medio de esas 10
  en la ventana previa a H, z propio menos ese z medio, y vrel medio de esas 10. Si no da tiempo, las 9-10 se
  corren sin ellas y queda escrito como «no probado».
- Sobre la tabla, en `contrastes/026_*.salida.md`: (a) **calibración**: sentido al azar con semilla 0, |t| < 2, o
  se para; (b) la **014 releída** por año y por fuente (descriptivo; predicción del crítico: −0,01 a +0,01σ en
  2022-2024 en las dos fuentes; ≥ +0,015σ con t ≥ 2 en las dos reabre V17 (a)); (c) el **corte B de la 015**
  (idea 015, §4.B), con su regla de muerte, por fuente y también con `mv_*` neutralizado contra `beta` dentro de la
  sesión y la hora; (d) el sentido de ayer (`res_ayer`) como descriptivo.

**Pruebas n.º 9 (ridge, `alpha` 1000) y n.º 10 (LightGBM, parámetros de la crítica 014), en la vuelta que siga.**
El protocolo de la crítica 014 sin cambiar nada: objetivo `A_y_s60` sobre todas las elegibles, variables en rango
dentro de la sesión y la hora, walk-forward por años con prueba 2018-2024, decil superior menos inferior. Las
variables: **19 de la 014 + 8 de la 015 + 3 de semejantes**. **Muere** con < +0,03σ en 2022-2024 o `t` < listón.
**Pasa** con lo de §4. Predicción del crítico: ridge 0 a +0,01σ; LightGBM +0,005 a +0,025σ. Las dos mueren.

**Prueba n.º 11, solo si mueren las dos**: 1 sesión, LightGBM, con las 20 de la casa, las intradía a las 15:30,
`bvc_d1`, `bvc_d5` y las de semejantes. Si muere, **se firma §0.5** y se pide dato (§10.4). Si alguna pasa:
falsador, montarla sobre el libro (b) y medir su cola. El examen final sigue sin autorizar.

**No:** columnas nuevas en la tabla antes de que corran la 9 y la 10 (**tabla congelada**); ideas nuevas del
creativo mientras el paso 0 y las 9-10 estén pendientes; pasar por `correr.py` una idea que es una columna;
cauces sueltos en minutos (V17); signo a 5 sesiones (V1, V5-V9); la 012 y el cierre de SPY (V10, V12); afinar la
cola (V13-V15); la mitad L-Z (V16); 20 sesiones antes que 1; redes sobre minutos crudos; el examen final.

## 12. Cómo se escribe una idea

**Ahora mismo no se escriben** (§11). Cuando vuelvan: una por vuelta, en cinco apartados: **1. La idea en llano**
(quién está obligado a operar y por qué). **2. Cómo se construye** (y por qué es posible). **3. Qué predice y a
qué plazo**, en σ, pb y €/día, comparado con §1. **4. La predicción falsable**, antes de medir, con 2022-2024
aparte (y por fuente, si es intradía). **5. Por qué esta y no otra.** Si la idea es una variable, va a la tabla
del modelo y no a la criba. El modelo de la 015 (cauce con quién está obligado, columna que la tabla no tenía,
predicción con su muerte y la renuncia a rescatarla) es el que hay que seguir.
