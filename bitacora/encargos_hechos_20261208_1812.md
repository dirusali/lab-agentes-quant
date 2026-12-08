<!-- Este encargo lo pone el humano, por encima del que dejo el critico.
     Motivo: el critico mando comprar datos teniendo cuatro cosas gratis sin
     medir, y tres de ellas las senalan sus propios numeros.
     Version afilada por el creativo tras auditar el disco (<= 2024-05-31) sin
     desviar ninguno de los cuatro bloques ni tocar la vara de medir. -->

# ENCARGO — Lo que hay que agotar ANTES de pedir un euro

El critico ha concluido que el OHLCV del top-400 esta agotado y ha pedido
comprar datos. Puede que acabe teniendo razon, pero hay cuatro medidas que
cuestan cero euros y que sus propios numeros estan senalando. **Ninguna se ha
hecho.** Se hacen antes.

Mantiene el mismo modelo LightGBM, el mismo walk-forward anual expansivo con
embargo de 5 sesiones y la misma vara de `res_011`. No cambies el motor, no
cambies la forma de medir, no toques `criba/motor.py` ni `criba/correr.py`.
No mires ni abras ninguna fecha `> 2024-05-31`. Agrupa el `t` por sesion en
intradia y usa correccion exacta de solape en horizontes `>= 5` sesiones.

---

## 0. Reglas duras, limpieza auditada en disco y control de calidad (obligatorio antes de medir)

La auditoria directa de `raw_stocks/` y `026_tabla_intradia_v2.parquet` hasta
`2024-05-31` ha destapado **tres fallos de datos que hay que corregir antes de
entrenar** (cuestan cero euros y evitan resultados falsos o contaminados):

1. **Arreglo obligatorio de `hueco_noche` (escala de splits + fuga de splits futuros en `026`)**:
   - En disco, `daily.parquet` esta ajustado por splits retroactivamente hasta
     2026 (salvo `AAPL < 2020-08-31` y `KDP < 2018-07-10`), mientras que
     `intraday/*.parquet` guarda precios **sin ajustar** tal como cotizaron.
   - Por eso `misma_ventana_dias_previos.py` (`log(a["O"][0] / c_d.shift(1))`)
     dejo `hueco_noche` corrupto en **93 acciones y 220.416 filas** (`7,23%` de
     `026`; `48.498` filas = `5,18%` en 2022-2024), metiendo ademas **fuga de
     splits posteriores a mayo de 2024** (`AVGO +2,30`, `NVDA +2,30`,
     `CMG +3,91`, `LRCX +2,30`, `GOOGL +3,00`, `NOW +1,61`, `BKNG`, `NFLX`,
     `ORLY`, `SMCI`, `ANET`, `APH`, `CTAS`, `DECK`, `TSCO`, `WSM`, `IBKR`,
     `ETR`, `FAST`).
   - **Correccion limpia y 100% causal**: deja `026_tabla_intradia_v2.parquet`
     intacta en disco, y en el nuevo pipeline sustituye `hueco_noche` por
     `log(diario["Open"] / diario["Close"].shift(1))` calculado **integramente
     sobre `daily.parquet` limpio y ajustado** (ambos precios en la misma
     escala; `Open_D` se conoce a las 09:30, antes de cualquier `H >= 10:30`).
   - **Control de linea base (15 s)**: antes de empezar el bloque 1, repite el
     LightGBM unico de `res_011` sobre `026_tabla_intradia_v2.parquet` con
     `hueco_noche` arreglado y apunta su pago en `2022-2024` (total y tercil
     bajo T1 del top-400) para comprobar si la linea base (`+0,36 pb` global,
     `+0,59 pb` en T1) se mueve al quitar esa fuga.

2. **Limpieza explicita de series corruptas, microcaps rotas y colisiones de ticker (`daily != intraday`)**:
   - **Exclusion fija (`FUERA`, 17 tickers)** antes de calcular liquidez, betas
     ni correlaciones de semejantes:
     - Diarios corruptos / basura de precios (0 ficheros intradia, pero rompen
       rankings y betas): `TIE`, `BMC`, `CBE`, `CFC`, `GLK`, `PTV`, `RX`, `COL`,
       `MHS`.
     - Microcaps / *reverse-splits* inflados con intradia roto (`< 50-96`
       velas/dia, precio real `$0,18-$3,40`, ADV `< 0,5 M$`, precios diarios
       inflados hasta `$20.352`): `EP`, `MI`, `SLE`, `STI`, `LIFE`, `GRN`.
     - Colisiones permanentes de ticker (`daily` es empresa A, `intraday` es
       empresa B): `BBBY` (`daily` Beyond Inc. `$19` vs `intraday` Bed Bath &
       Beyond quebrada `$0,30`, 7/10 fechas no coinciden), `BNY` (`daily` BNY
       Mellon `308 M$` vs `intraday` fondo cerrado muni `$10,53` y `0,21 M$`,
       desfase `1.494x` en volumen en dolares).
     - Mantener los ajustes diarios+intradia de `AAPL (< 2020-08-31)` y
       `KDP (< 2018-07-10)` y el filtro `len(daily) >= 300` (que ya deja fuera
       reutilizaciones recientes como `SHLD`, `CA`, `EMC`). Documentar ademas
       `USL` (ETF de petroleo) y cualquier otro ticker excluido y el motivo.
   - **Filtro causal obligatorio de colision pre-fusion (`daily` vs `intraday`)**:
     se han detectado en disco **8 tickers** donde antes de una fusion o cambio
     de simbolo `daily.parquet` e `intraday/*.parquet` corresponden a **empresas
     distintas** (`GEN < 2021-04`, `COHR < 2023-01`, `CZR < 2020-06`,
     `WTW < 2019-04`, `DOC < 2023-10`, `IR < 2020-03`, `CTRA < 2021-03`,
     `AXON < 2019-03`). Si se cruzan, `beta`, `liq`, `res_ayer` y los
     semejantes de la empresa A se pegan al retorno intradia de la empresa B.
     **Regla causal**: para cada `(ticker, sesion)` con ambos ficheros, calcula
     `err_oc(D) = |log(C_intra / O_intra) - log(C_daily / O_daily)|` (invariante
     a splits!) y excluye la sesion `D` si la mediana movil de 20 sesiones de
     `err_oc` desplazada un dia (`.shift(1)`) supera `0,015` (1,5%) o si la
     diferencia en el propio `D-1` supera `0,03`. Documenta cuantas sesiones y
     tickers corta esta regla.

3. **Calibracion y contador de pruebas (`registro_pruebas.csv`)**:
   - Corre la misma puerta de calibracion de `026` (signo aleatorio semilla 0
     sobre `A_y_s60`, aborta si `|t| >= 2,00`) sobre la tabla ampliada antes de
     entrenar.
   - Contador actual: 10 pruebas. Este encargo registra **4 pruebas** con los
     listones exactos de `criba/motor.listón(n)`:
     - Bloque 1 (universo ampliado + quintiles de liquidez): **Prueba n.º 11**,
       liston **`|t| = 2,19`**.
     - Bloque 2 (modelos por grupo): **Prueba n.º 12**, liston **`|t| = 2,23`**.
     - Bloque 3 (cartera combinada): **Prueba n.º 13**, liston **`|t| = 2,26`**.
     - Bloque 4 (horizontes 1, 5 y 20 sesiones): **Prueba n.º 14**, liston
       **`|t| = 2,30`**.

---

## 1. Las acciones que nadie ha mirado (la escalera de liquidez, estirada) — Prueba n.º 11 (`|t| >= 2,19`)

El reparto de `res_011` en 2022-2024 fue: tercil mas liquido `+0,19 pb`, medio
`+0,30 pb`, **menos liquido `+0,59 pb`**. La senal se triplica al bajar.

### Hechos verificados en disco que condicionan la construccion
- **Tamano real y sesgo de supervivencia**: `raw_stocks/` tiene 782 carpetas,
  **pero 145 estan completamente vacias** (sin `daily.parquet` ni `intraday/`,
  todas bajas historicas del S&P 500: `ATVI`, `AGN`, `ANSS`, `ANTM`, `BCR`,
  `BHI`, `CELG`, `CERN`, `CHK`, `COV`, `BRCM`, `BLL`...), y otras 24 con
  `daily.parquet` tienen 0 ficheros intradia. De los 592 tickers con ficheros
  intradia en `2016-06..2024-05`, **solo 5 terminan antes de mayo de 2024**
  (`BBBY`, `BF-B`, `BRK-B`, `FISV`, `LIFE`). **El sesgo de supervivencia existe
  y es severo**: documentalo con numeros exactos en el informe (no basta con
  decir que se comprobo), señalando que Q1 omite quiebras y OPAs pasadas.
- **Por que NO se puede simplemente "pegar 43 tickers nuevos" a `026`**: en
  `2022-2024`, el **78,8% de los accion-dia con `rk > 400`** (`92.068` de
  `116.872`) pertenecen a las **543 acciones que ya estaban en `026`**, en las
  sesiones en que cayeron por debajo del puesto 400 y fueron recortadas por
  `U[rk <= 400]`. Si solo se añadieran los ~42 tickers nunca vistos en `026`, el
  tramo `#401+` quedaria sesgado y mutilado al 21%.
  **Construye `bitacora/contrastes/028_tabla_intradia_ampliada.parquet`**
  corriendo `tabla_ticker` sobre **todos** los tickers limpios con intradia
  (~575-580, ~22-25 min en 7 procesos, sin el recorte `rk <= 400`), aplicando el
  arreglo de `hueco_noche` y el filtro causal de colision de §0, y recalculando
  los 10 semejantes mensuales causales sobre el universo ampliado completo.
- **Variable gratis del mismo calculo de semejantes (0 lecturas extra)**: en el
  mismo bucle mensual `construir_semejantes`, calcula y guarda en la tabla dos
  columnas adicionales 100% causales:
  - `res_ayer_menos_sem`: residuo diario de `D-1` (`res_ayer`) menos la media de
    `res_ayer` de sus 10 semejantes (valor relativo **diario** frente a pares,
    que se usara como pata de distinta frecuencia en el Bloque 3).
  - `disp_sem`: desviacion tipica transversal de `z` entre los 10 semejantes en
    `(sesion, hora)` (mide si el grupo esta disperso o en bloque).
  **Importante**: para que el Bloque 1 sea 100% comparable a `res_011`, el
  LightGBM principal del Bloque 1 entrena exactamente sobre las **mismas 30
  variables (`COLS_30`)** (con `hueco_noche` arreglado).
- **Hueco de cobertura en 2022 (corte obligatorio gratis)**: en disco, **135
  tickers tienen 0 ficheros intradia en todo 2022** y reaparecen enteros en
  2023-2024 (440 tickers activos en 2022 vs 576 en 2023 y 582 en 2024). En 2022
  el quintil Q1 son aun casi puestos `#350-#440`; solo en 2023-2024 Q1 son
  realmente puestos `#460-#580` (ADV mediana ~52 M$, ~80-92 acciones/hora tras
  el filtro de `>= 45` velas).

### Que medir y reportar
Entrena el mismo LightGBM walk-forward anual con embargo de 5 sesiones sobre el
universo ampliado y divide las filas de cada `(sesion, hora)` en **5 quintiles
causales de liquidez `liq`** (Q1 = menos liquido .. Q5 = mas liquido). Reporta
en cada quintil (y en el corte binario `top-400` vs `#401+` estricto):
- Pago en `sigma_h` y en **pb brutos cubiertos** (y L/S sin SPY), con `t`
  agrupado por sesion, tanto en (a) apuestas de los deciles globales `D10/D1`
  caidas en ese quintil como en (b) cartera `D10 - D1` formada **dentro** de
  cada quintil.
- Ordenes/dia (sin netear y neteadas entre horas), tamano medio por orden (con
  150.000 EUR/hora), ADV mediana en M$, y **media horquilla Abdi-Ranaldo en pb**
  por quintil junto al bruto (hecho descriptivo, sin matar por ella sola).
- **Cortes obligatorios que salen gratis del mismo OOS**:
  1. `2022-2024` agregado **y partido en `2022` vs `2023-2024` y `2024` solo**.
  2. **Con y sin acciones `< 5 $`** (`Close_{D-1} >= 5,0`; excluye micro-ruido
     de `ADCT`, `TMC`, `PBI`, `LUMN`).
  3. **Fuente `AV` vs `Polygon`** y **latencia `+1 min` (`y2_s60`)** en Q1.

### Regla de muerte preregistrada (Bloque 1, inamovible)
Sea `pb_T1_ref` el pago bruto cubierto en `2022-2024` del tercil bajo del
top-400 tras arreglar `hueco_noche` (referencia `res_011`: `+0,59 pb`,
`+0,0183 sigma_h`). **Esta pieza MUERE si en `2022-2024` (con `Close_{D-1} >= 5$`):**
- el quintil mas bajo `Q1` del universo ampliado (evaluado como `D10 - D1`
  dentro de `Q1` **y** como apuestas globales caidas en `Q1`) paga
  **`<= max(pb_T1_ref, +0,59 pb)`** brutos cubiertos, **O**
- su `t` agrupado por sesion es **`< 2,19`** (liston Prueba n.º 11), **O**
- es `<= 0` en alguna de las dos fuentes (`AV` o `Polygon`).

---

## 2. Un modelo por grupo, en vez de uno para todas — Prueba n.º 12 (`|t| >= 2,23`)

Once informes con un solo modelo para todo el universo. Que el pago varie por un
factor de tres entre tramos de liquidez (y entre horas: `10:30` `+0,83 pb` vs
`11:30` `0,00 pb` y `14:30` `-0,04 pb` en `res_011`) sugiere que agrupar
regimenes distintos en los mismos arboles puede destruir senal.

### Hechos verificados en disco y diseño causal exacto
- **No existe tabla de sectores/GICS en disco** (auditado `/opt/lopez_prado` y
  `/opt/lab`). Se usa el plan de respaldo del encargo: **grupos de acciones
  correlacionadas**.
- **Evitar la trampa de permutacion de clusters**: NO hagas clustering mensual
  para entrenar un LightGBM por ID de cluster `k` sobre varios años (el cluster
  `k` cambia de identidad cada mes y mezclaria sectores distintos en
  entrenamiento). En su lugar, **dentro de cada fold anual `Y` (`2018..2024`)**:
  1. Calcula la matriz de correlaciones de Pearson de los residuos diarios
     `r_i - beta_i * r_SPY` usando **exclusivamente las 250 sesiones
     estrictamente anteriores al embargo de 5 sesiones previo a `Y`** (tickers
     con `>= 150` sesiones validas).
  2. Forma **`K = 5` clusters jerarquicos** (enlace Ward o promedio sobre
     distancia `sqrt(2 * (1 - rho))`), imponiendo un minimo de **40 tickers por
     cluster** (si un cluster queda `< 40`, fusionalo con el cluster mas
     cercano). Asigna a cada ticker su etiqueta fija `c_Y(ticker)` tanto en el
     entrenamiento (`< Y`, pre-embargo) como en la prueba (`Y`). Los tickers sin
     150 sesiones previas a `Y` usan la prediccion del modelo unico global (y se
     reporta su porcentaje de filas).
- **Evitar la trampa de `min_child_samples=5000` en grupos pequeños**: en
  `026`, `min_child_samples=5000` estaba dimensionado para `500k-2,88M` filas.
  Dividido entre 5 grupos con `subsample=0,5`, en el fold `2018` (`~50k` filas
  efectivas/arbol) limitaria los arboles a ~5-8 hojas en vez de 31.
  **Regla fija**: en cada grupo, usa el **mismo** LightGBM (`num_leaves=31`,
  `learning_rate=0,05`, `n_estimators=300`, `subsample=0,5`, `subsample_freq=1`,
  `colsample_bytree=0,8`, `random_state=0`) escalando proporcionalmente solo
  `min_child_samples = max(500, int(round(5000 * n_tr_grupo / n_tr_total)))`.
  Descarta (cayendo al modelo global) cualquier grupo con `< 50.000` filas de
  entrenamiento, y reporta el numero de filas del grupo mas pequeno en cada fold.

### Que cortes entrenar y como comparar
Sobre la tabla ampliada limpia (`028_tabla_intradia_ampliada.parquet`, con
`COLS_30` y `hueco_noche` arreglado), entrena LightGBM por separado en **tres
cortes** (todos cuestan lo mismo en CPU porque parten las mismas filas en 5):
1. **Por quintil causal de liquidez (`Q1..Q5`)** (5 modelos).
2. **Por cluster causal de correlacion (`K = 5`)** (5 modelos).
3. **Corte gratis adicional — Por hora de decision (`10:30, 11:30, 12:30, 13:30,
   14:30`)** (5 modelos; cuesta ~2 min y comprueba si la dinamica de apertura,
   mediodia y tarde se estorban entre si en el modelo unico).

**Comparacion justa (exactamente las mismas filas)**:
- Para cada corte, ensambla la prediccion OOS en las mismas filas del modelo
  unico de dos formas: (a) **ensamblado crudo** (`D10 - D1` global en cada
  `(sesion, hora)`) y (b) **estandarizado dentro de grupo** (rango/z-score
  dentro de cada `(sesion, hora, grupo)` para evitar que un grupo acapare D10).
- Compara contra el modelo unico sobre **exactamente las mismas filas** (y
  reporta tambien el subconjunto restringido al `top-400` para separar el efecto
  del Bloque 1 del efecto del Bloque 2), dando la **diferencia pareada dia a dia
  `pnl_grupos(D) - pnl_unico(D)` y su `t` pareado agrupado por sesion**.

### Regla de muerte preregistrada (Bloque 2, inamovible)
**Esta pieza MUERE si en `2022-2024` NINGUNO de los tres cortes** (quintiles de
liquidez, clusters de correlacion, hora de decision) supera al modelo unico
sobre las mismas filas en **ambas** metricas (`sigma_h` y `pb` brutos cubiertos)
con `t` del corte **`>= 2,23`** (liston Prueba n.º 12) y diferencia pareada
`grupos - unico > 0`. (Reporta siempre `t(grupos - unico)` para saber si la
mejora es real o ruido.)

---

## 3. La cartera que suma, no las piezas sueltas — Prueba n.º 13 (`|t| >= 2,26`)

Esto es lo que no se ha hecho nunca y es lo que pide el humano: **muchas
apuestas que se contrarresten entre ellas** bajo un tope duro de **`150.000 EUR`**.

### Patas candidatas (todas con signo positivo previo o gratis del mismo calculo)
Construye y mide primero cada pata por separado sobre la tabla ampliada limpia
(con `150.000 EUR` de referencia para poder compararlas), y mete en la cartera
conjunta todas las que sean positivas en `2018-2021` (regla causal de seleccion,
**sin** elegir patas mirando `2022-2024`!):
1. `pred_lgbm`: LightGBM unico a 60 min (Bloque 1).
2. `pred_ridge`: Ridge(`alpha=1000`) a 60 min (**gratis en ~2 s**; en `res_011`
   pago `+0,45 pb` frente a `+0,36 pb` de LightGBM y tuvo correlacion OOS de
   solo **`+0,469`** con LightGBM).
3. `-z_menos_sem`: valor relativo intradia frente a los 10 semejantes.
4. `mv_1 + mv_2_5`: periodicidad inter-dia (misma hora en dias previos).
5. `-res_ayer_menos_sem`: **pata gratis de frecuencia diaria** (valor relativo
   de `D-1` frente a los 10 semejantes, calculada en el Bloque 1).
6. **Mejor corte por grupo del Bloque 2** (si supero al modelo unico en el
   entrenamiento/validacion causal previo a `2022`).
7. **Mejor horizonte largo del Bloque 4** (si es positivo en `2018-2021`, en
   cuyo caso se reparte el presupuesto diario dentro de los mismos `150.000 EUR`
   en riesgo simultaneo).

*(Nota critica de diagnostico: `-z_menos_sem` y `mv_1 + mv_2_5` ya son columnas
de entrada de LightGBM y Ridge. La matriz de correlaciones dia a dia dira de
inmediato si aportan diversificacion real o si son la misma apuesta repetida.)*

### Como combinar bajo el tope estricto de `150.000 EUR` (cero apalancamiento extra)
Mide los dos esquemas de pesos pedidos — **(i) ponderacion igual (`1/K`)** y
**(ii) ponderacion inversa a la volatilidad estrictamente causal** (desviacion
tipica movil de 60 sesiones del P&L diario de cada pata hasta `D-1`,
`.shift(1)`, con piso de 20 sesiones usando `1/K` durante el arranque; **NUNCA**
volatilidad de 2022-2024!) — en dos formas de ejecucion:
- **(A) Combinacion de carteras con neteo real de posiciones**: repartir los
  `150.000 EUR` entre las `K` patas segun el peso causal y **netear las
  posiciones simultaneas en el mismo `(ticker, sesion, hora)` y entre horas
  consecutivas** (asi dos patas con signos opuestos se cancelan a 0 ordenes y no
  inflan la rotacion).
- **(B) Meta-ranking (combinacion de puntuaciones)**: promediar el rango
  transversal `[-0,5, +0,5]` de las patas (igual e inverso-vol causal) y tomar
  un solo `D10 - D1` de `150.000 EUR` por hora.

Reporta para `2022-2024` (y desglosado por **`2022`, `2023`, `2024` por
separado**, mas `2018-2024`):
- **Matriz completa de correlaciones dia a dia** entre todas las patas.
- Media en **EUR/dia brutos**, desviacion tipica diaria, Sharpe anualizado y `t`
  agrupado por sesion.
- Forma de la cola: `% dias < -1.000 EUR`, `dias < -2.000 EUR`, **peor dia (EUR
  y fecha)**, `% semanas < -4.000 EUR` y peor semana.
- Ordenes/dia neteadas y tamano medio por orden de la cartera conjunta.

### Regla de muerte preregistrada (Bloque 3, inamovible)
No se aplica el liston de `+0,03 sigma` a las piezas sueltas: juzga la cartera
conjunta con `150.000 EUR` en bruto (0 comisiones) en **`2022-2024`**. **Esta
pieza MUERE si la mejor combinacion (igual o inverso-vol causal, esquema A o B):**
- hace **`< +100 EUR/dia` brutos** (menos de un tercio de los `+300 EUR/dia`
  objetivo antes de comisiones ni horquilla), **O**
- tiene `t` diario **`< 2,26`** (liston Prueba n.º 13), **O**
- es **`<= 0 EUR/dia` en 2024**, **O**
- rompe la cola (`> 1,0%` de dias `< -1.000 EUR` o `> 2` dias `< -2.000 EUR` en
  2022-2024).

---

## 4. El mismo pronostico, aguantado mas tiempo (1, 5 y 20 sesiones) — Prueba n.º 14 (`|t| >= 2,30`)

La prediccion a 60 minutos (`pred_lgbm`, ya calculada en el Bloque 1), ¿cuanto
paga si la apuesta se mantiene **1 sesion, 5 sesiones y 20 sesiones**?

### Ejecucion sin fugas, sin error de escala y sin inflacion de `t` por solape
- **Entrada y salida 100% en `daily.parquet` limpio y ajustado**: no mezcles
  nunca un precio de entrada intradia con un cierre de `daily.parquet` (117
  tickers tienen escalas de split distintas entre ambos). Usa como señal del dia
  `D` el pronostico `pred_lgbm` ya conocido a las **14:30 NY** en dos versiones:
  1. `pred_lgbm` de la ultima hora **`hora == 300`** (14:30 NY, 90 min antes del
     cierre; lectura principal), y
  2. media del dia `D` de las 5 predicciones `pred_lgbm` (`10:30..14:30`,
     tambien cerrada a las 14:30 NY).
  Entra al cierre **`Close_D`** (orden MOC) y sale en **`Close_{D+1}`**,
  **`Close_{D+5}`** y **`Close_{D+20}`** sobre `daily.parquet` ajustado (mismas
  exclusiones de §0 y `Close_{D-1} >= 5$`), cubierto con `beta * SPY` hasta `D-1`.
- **Corte gratis de 1 sesion (Noche vs Dia)**: para `h = 1`, descompone
  `Close_D -> Close_{D+1}` en **Noche (`Close_D -> Open_{D+1}`)** y **Dia
  (`Open_{D+1} -> Close_{D+1}`)** usando solo `daily.parquet` (0 segundos extra).
- **Correccion obligatoria de solape (`HORIZONTE_SOLAPE = 5` en `motor.py`)**:
  a 5 y 20 sesiones, los retornos de dias consecutivos se solapan 4 y 19 dias y
  agrupar `t` por sesion inflaria el `t` por ~`2,2x` y `4,5x`. Mide **ambas**
  cosas en cada horizonte (`h = 1, 5, 20`):
  1. **Libro de tramos solapados marcado a mercado dia a dia** (exactamente como
     `contrastes/023`): cada sesion entra `1/h` del capital (`150.000 EUR / h`,
     mitad largo D10 y mitad corto D1) y se mantiene `h` sesiones. Su P&L diario
     `pnl_D` **no tiene solape** entre dias consecutivos → su `t` diario es
     exacto y da directamente **EUR/dia, sd, Sharpe, peor dia y ordenes/dia
     reales** (con neteo de entradas/salidas en `Close_D`).
  2. **Retorno por apuesta `D -> D+h`** (en pb brutos cubiertos y en `sigma_d`)
     con `t` **Newey-West (HAC) de retardo `L = h`** (`L = 1, 5, 20`) y control
     agrupado por semana (`h = 5`) y por mes (`h = 20`).
- Reporta `2022-2024` (y `2022 / 2023 / 2024` por separado, mas `2018-2024`)
  tanto en el **universo ampliado** (y especificamente en `Q1` de liquidez) como
  restringido al **top-400**.

### Regla de muerte preregistrada (Bloque 4, inamovible)
**Esta pieza MUERE si en `2022-2024` NINGUNO de los tres horizontes (`1, 5, 20`
sesiones) cumple a la vez:**
- libro diario de tramos solapados (150.000 EUR, 0 comisiones) con pago
  **`> +35 EUR/dia` brutos** (supera la mejor referencia de 60 min de `res_011`,
  `+33,7 EUR/dia`), **Y**
- `t` diario del libro no solapado **`>= 2,30`** (liston Prueba n.º 14) **Y**
  `t` Newey-West HAC (`L = h`) del retorno por apuesta **`>= 2,30`**.

---

## Lo que escribes

1. Scripts en `bitacora/contrastes/028_construir_tabla_ampliada.py` y
   `bitacora/contrastes/028_cuatro_piezas.py` (con su salida literal
   `028_cuatro_piezas.salida.md`), guardando la tabla ampliada limpia en
   `bitacora/contrastes/028_tabla_intradia_ampliada.parquet`.
2. Apunta las **Pruebas n.º 11, 12, 13 y 14** en `bitacora/registro_pruebas.csv`.
3. Un informe `bitacora/res_012_agotar_ohlcv_cuatro_piezas.md` con la seccion 0
   (auditoria de limpieza, sesgo de supervivencia y efecto de arreglar
   `hueco_noche` en `026`) y las cuatro secciones, cada una con su veredicto
   segun su regla de muerte exacta.
4. Al final del informe, una **tabla resumen de una linea por pieza**: pieza,
   tramo/horizonte ganador, pago bruto (pb y `sigma`), `t` (con metodo de error
   estandar), ordenes/dia neteadas, tamano medio por orden, media en EUR/dia
   brutos (150.000 EUR), peor dia, y veredicto (`PASA` / `MUERE`).

---

## Lo que he cambiado y por que

- **Arreglo de `hueco_noche` en §0**: la auditoria en disco encontro que `026` divide `Open` intradia sin ajustar entre `Close` diario ajustado hasta 2026, corrompiendo 93 tickers (220.416 filas, 7,23%) con fuga de splits futuros (`NVDA`, `CMG`, `AVGO`...); se recalcula limpio desde `daily.parquet` y se verifica la linea base de `026`.
- **Limpieza explicita de 17 tickers + filtro causal de colision `daily != intraday` en §0**: ademas de `CBE`/`CFC`, en disco aparecen 6 microcaps con *reverse-split* roto (`EP`, `MI`, `SLE`, `STI`, `LIFE`, `GRN`), 2 colisiones permanentes (`BBBY`, `BNY`, esta con desfase `1.494x` en volumen) y 8 colisiones pre-fusion (`GEN`, `COHR`, `CZR`, `WTW`, `DOC`, `IR`, `CTRA`, `AXON`); se excluyen de forma causal comparando el retorno diario O->C invariante a splits.
- **Reconstruccion completa de la tabla ampliada y aviso de sesgo de supervivencia en §1**: en disco solo hay ~575-580 acciones limpias con intradia (145 carpetas de `raw_stocks` estan vacias y solo 5 tickers con intradia acaban antes de mayo 2024), y el 78,8% de los accion-dia `#401+` de 2022-2024 son de las 543 acciones ya en `026` recortadas por `rk <= 400`, por lo que hay que generar `028_tabla_intradia_ampliada.parquet` entera en vez de apendizar ~42 tickers.
- **Cortes gratis obligatorios `2022` vs `2023-2024`, `Close >= 5$` y `Abdi-Ranaldo` en §1**: en disco faltan 135 tickers enteros en 2022 (solo 440 activos vs 576-582 en 2023-2024), de modo que sin partir `2022` de `2023-2024` el quintil Q1 mezcla puestos `#350-#440` con `#460-#580`.
- **Dos variables gratis en el bucle de semejantes (`res_ayer_menos_sem` y `disp_sem`) en §1 y §3**: salen sin lecturas extra del mismo producto matricial de pares y aportan al Bloque 3 una pata de valor relativo de frecuencia diaria genuinamente distinta de las variables intradia ya metidas en LightGBM.
- **Clusters causales por fold (no mensuales) y escalado proporcional de `min_child_samples` en §2**: se confirmo en disco que no hay tabla de sectores; agrupar por mes permutaria las etiquetas de cluster al entrenar entre anos, y mantener `min_child_samples=5000` en 1/5 de filas ahogaria los arboles a ~5 hojas; se fijan `K=5` clusters por fold (min. 40 tickers) y `min_child_samples` proporcional (piso 500).
- **Corte gratis por hora de decision y comparacion pareada en §2**: entrenar 5 LightGBM por hora (`10:30..14:30`) cuesta ~2 min y contrasta la heterogeneidad horaria vista en `res_011`, midiendo siempre `t` pareado `grupos - unico` sobre las mismas filas (en universo ampliado y top-400).
- **Seleccion causal de patas, inclusion gratis de `Ridge`, pesos inverso-vol causales y neteo bajo tope `150.000 EUR` en §3**: evita mirar 2022-2024 para elegir patas o volatilidades, suma `Ridge` (correlacion `+0,469` con LightGBM en `res_011`, gratis en 2 s) y netea posiciones simultaneas entre patas y horas para no inflar ordenes ni superar los `150.000 EUR`.
- **Ejecucion pura en `daily.parquet`, corte gratis Noche/Dia y correccion de solape en §4**: evita cruzar precios intradia sin ajustar con cierres ajustados (117 tickers rotos), anade gratis el desglose Noche vs Dia en `h=1`, y corrige la inflacion de `t` a 5 y 20 sesiones mediante libro diario de tramos solapados no solapado + Newey-West HAC (`L = h`).
- **Reglas de muerte inamovibles y listones exactos `motor.listón(11..14)` en §1-§4**: se cierran los vacios de los Bloques 3 y 4 y se precisan los umbrales numericos (`|t| = 2,19 / 2,23 / 2,26 / 2,30` y criterios de pago/cola) para que no puedan moverse despues de ver la salida.
