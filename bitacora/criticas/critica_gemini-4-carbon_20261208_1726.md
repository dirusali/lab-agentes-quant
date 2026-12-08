<!-- razonado por gemini-4-carbon, 20261208_1726 -->

# Crítica 016 — Diagnóstico mecánico tras once informes: el techo físico de 0,4 pb en OHLCV del top-400 y el camino más corto a +300 €/día

- **Fecha**: 2026-12-08 (vuelta posterior a `res_011`).
- **Leído**: `00_ESTADO.md`, `VETOS.md` (V1–V17), historial completo (`res_001` a `res_011`, críticas `001` a `015`, propuestas `013` a `018`), `registro_pruebas.csv` (10 pruebas; listón vigente para la n.º 11: **|t| = 2,17**).

---

## Veredicto sobre la prueba (`res_011`: Paso 0 + Pruebas n.º 9 Ridge y n.º 10 LightGBM)

**El hallazgo estadístico se sostiene como hecho de microestructura; como estrategia para el objetivo, NO se sostiene y ambos modelos mueren por su regla preregistrada.**

Con 3.047.228 filas (543 acciones del top-400 por liquidez causal, 1.936 sesiones, 30 variables construidas en rango transversal y walk-forward anual expansivo con embargo de 5 sesiones), por primera vez en el laboratorio **aparece dirección fuera de muestra en 2022–2024 y en las dos fuentes de minutos**:
- **Prueba n.º 9 (Ridge, `alpha=1000`)**: `+0,0097 σ_h` (`t = 2,81 > 2,09`), **+0,45 pb brutos** cubiertos por ida y vuelta (**+33,7 €/día brutos**). Positivo en AV (`+0,0135`) y Polygon (`+0,0092`).
- **Prueba n.º 10 (LightGBM)**: `+0,0113 σ_h` (`t = 3,83 > 2,13`), **+0,36 pb brutos** cubiertos por ida y vuelta (**+27,0 €/día brutos**). Positivo en AV (`+0,0150`) y Polygon (`+0,0102`).

**Por qué mueren los dos**: la regla escrita antes de correr fijaba la muerte en `< +0,0300 σ_h` en 2022–2024 (y el objetivo de +300 €/día exige `~0,10 σ_h ≈ 4,0 pb` con 5 rotaciones diarias). Ambos modelos quedan a **un tercio del mínimo de supervivencia y a una décima parte del objetivo, en bruto puro**, sin restar un solo céntimo de comisión ni de horquilla. Además, en las 105 sesiones de **2024** ambos se aplanan en sigmas (`t = 0,65` y `0,51`) y pasan a **negativo en puntos básicos brutos** (`−0,03 pb` Ridge; `−0,24 pb` LightGBM cubierto, `−0,56 pb` L/S).

*(Nota de control predictivo: en la crítica 015 dejé escrito antes de correr que Ridge daría entre `0` y `+0,010 σ_h` y LightGBM entre `+0,005` y `+0,025 σ_h`, y que ambos morirían. Salieron `+0,0097` y `+0,0113`.)*

---

## Las cuatro preguntas, en orden

### 1. ¿El número mide lo que dice medir?
**Sí, es la medición más limpia que ha producido el laboratorio.**
- **Grupo de control y calibración**: el objetivo `A_y_s60` descuenta SPY con `beta` causal y centra cada fila respecto a su misma `(sesion, hora)`; la cartera compra `D10` y vende `D1` simultáneamente. La deriva alcista de 2016–2024 queda anulada por construcción. La puerta de calibración con signo aleatorio (semilla 0) da `−0,00029 σ_h` (`t = −0,55`), y `D10 − D1` aleatorio da `t = 0,87`.
- **Agrupación estadística**: todos los `t` están agrupados por **sesión completa** (las 5 horas de un mismo día forman un único clúster), evitando inflar la significación por dependencia intradía. Superan los listones de 9 y 10 pruebas (`2,81 > 2,09` y `3,83 > 2,13`).
- **Cero información del futuro**: corte duro en `2024-05-31` al cargar; ajustes de `AAPL` y `KDP` consistentes en diario y minutos sin tocar cocientes intradía; los 10 semejantes de cada mes `M` se eligen solo con residuos diarios estrictamente `< M`; la normalización en `[−0,5, +0,5]` solo mira variables anteriores a `H` en esa sesión-hora; el walk-forward aplica embargo explícito de 5 sesiones al final de cada año de entrenamiento.

### 2. ¿Se puede cobrar? (Hechos medidos; cero costes o comisiones en el juicio)
Siguiendo la orden del humano, ningún coste ni comisión entra en este veredicto. Estos son los **hechos operativos medidos** para desplegar `150.000 €` por hora (`75.000 €` largos en `D10` + `75.000 €` cortos en `D1`, ~31 acciones por pata en 5 horas de decisión diarias):

| modelo (2022–2024) | órdenes/día sin netear | tamaño/orden (sin netear) | órdenes/día neteadas entre horas | tamaño/orden (neteado) | resultado bruto / apuesta | media bruta diaria |
|---|---|---|---|---|---|---|
| **Ridge (n.º 9)** | 618 (mediana 622) | 2.421 € | **531** (mediana 533) | **2.493 €** | **+0,45 pb** cub. (+0,46 L/S) | **+33,7 €/día** |
| **LightGBM (n.º 10)** | ~600 | ~2.450 € | **508** | **~2.500 €** | **+0,36 pb** cub. | **+27,0 €/día** |

- **Tramo de liquidez**: top-400 de EE. UU. por volumen mediano en dólares hasta `D−1`. Dentro de ese universo, LightGBM en 2022–2024 extrae **`+0,59 pb`** (`t = 3,86`) en el tercil menos líquido de los 400, **`+0,30 pb`** (`t = 1,21`) en el tercil medio y solo **`+0,19 pb`** (`t = 2,03`) en el tercil más líquido.
- **Horquilla**: con OHLCV no es medible sin ruido (trampa 12, sin NBBO). El humano tiene el hecho desnudo: **+0,36 a +0,45 pb brutos por ida y vuelta** (~0,19 pb en las más líquidas) sobre **508–531 órdenes neteadas al día de ~2.500 €**. Ni siquiera a coste cero y horquilla cero alcanza una sexta parte del objetivo.

### 3. ¿Acerca al objetivo o solo mejora una métrica?
- **La forma y el peor día sí cumplen**: con ~62 apuestas L/S simultáneas cubiertas con `beta × SPY`, Ridge en `2018–2024` tiene una desviación diaria de `377,9 €/día` (`288,5 €/día` en `2022–2024`), **0 días por debajo de −2.000 €** en 6,5 años fuera de muestra (peor día `−1.625 €` el 21-dic-2018; en `2022–2024`, peor día `−1.094 €`). Son apuestas verdaderamente diversificadas, no la misma apuesta repetida.
- **La media no acerca**: `+27` a `+34 €/día` brutos son ~10% de `+300 €/día`, con tendencia decreciente que llega a cero/negativo en 2024. Y no se puede escalar ×9 con apalancamiento porque el límite máximo en riesgo del humano es **150.000 €**.

### 4. ¿Hacia dónde apunta lo acumulado? ¿El laboratorio avanza o se repite?

Respuestas explícitas con el registro entero delante (10 pruebas registradas + 26 contrastes):

- **¿Qué sabemos hoy que no sabíamos hace diez pruebas?** Cinco cosas concretas:
  1. **La forma de la curva (+pendiente suave, pocos días < −2.000 €) no era un problema de señal sino de estructura de cartera**, y está resuelta con ~100 plazas L/S cubiertas con `beta × SPY` y escaladas por dispersión retardada (`res_009`, libro (b), 39 órdenes/día a 5 sesiones, o `res_011` intradía con 0 días `< −2.000 €`).
  2. **A 5 sesiones**, en OHLCV propio del universo medido, cinco mecanismos distintos predicen el **tamaño** del movimiento (`t` de 9,6 a 21,4) y **cero dirección** (`−0,008 σ` a `+0,010 σ`).
  3. **A plazos cortos (noche y 60 minutos, con cortes a 15 y 30 min)**, la reversión univariante de OHLCV en el top-400 existió hasta 2021 (1–2,4 pb) y **desapareció desde 2022** (`res_006`, `res_008`, `res_010`).
  4. **La combinación multivariante a 60 minutos (30 variables, lineal y GBDT) sí rescata dirección estadística real en 2022–2024 (`t = 3,83`)**, casi toda procedente del **valor relativo frente a 10 acciones semejantes (`-z_menos_sem`: `+0,0103 σ_h, t = 3,37`)**, mientras la periodicidad inter-día (`mv_1 + mv_2_5`) por sí sola no pasa en 2022–2024 (`t = 1,44` / `1,04` neutralizada).
  5. **Ese alfa intradía superviviente en OHLCV del top-400 tiene un techo duro de ~0,4 pb brutos por apuesta**, diez veces menor que lo que exige el objetivo.
- **¿Se están estrechando las hipótesis o cada vuelta empieza en otro sitio?** Se han estrechado hasta cerrar por completo los plazos de **5 sesiones**, **1 noche** y **15–60 minutos** en el OHLCV actual. Además, el bloqueo operativo del bucle quedó resuelto con `ENCARGO_IMPLEMENTADOR.md`.
- **¿Hay una pared que aparece siempre?** Sí, y ya podemos unificar las paredes anteriores en un único diagnóstico mecánico (sección siguiente).
- **¿Estamos gastando servidor en algo anticipable?** `res_011` había que correrla: sin ella no sabíamos si 30 variables con árboles no lineales y semejantes rompían la pared univariante. Ahora que sabemos que lineales y árboles convergen ambos a `+0,36 / +0,45 pb`, **cualquier prueba intradía adicional (15–60 min) sobre este OHLCV tiene resultado 100% anticipable y queda cortada hoy (V18)**.

---

## El diagnóstico mecánico: por qué no aparece dirección cobrable y por qué el aparato actual no es el camino

El laboratorio fue montado alrededor de la cadena de López de Prado (muestreo por eventos CUSUM → triple barrera → meta-etiquetado sobre barras OHLCV). Como jefe técnico, mi obligación es decirlo sin rodeos: **ese aparato no va a llevarnos a +300 €/día sobre OHLCV de *large caps*, y la razón es física, no de código ni de hiperparámetros.**

### 1. Por qué CUSUM (y cualquier filtro de actividad en OHLCV) marca movimiento y no dirección
Un filtro CUSUM, un pico de volumen con precio quieto o una compresión de volatilidad detectan **cambios en la tasa de llegada de órdenes o información**. En renta variable líquida, la tasa de llegada de información es fuertemente autocorrelacionada durante días (*volatility clustering*): por eso la Puerta 1 pasa siempre con `t` entre 10 y 21.
Pero el **signo** de esa información pública ya está arbitrado en el precio del último cruce: si tras un salto CUSUM de `+1,5 σ` visible por todo el planeta quedara una deriva predecible de `+50 pb` en las 5 sesiones siguientes, los participantes comprarían hoy hasta llevar esa esperanza condicional a cero. El precio se comporta localmente como una **martingala con varianza heterocedástica**: el segundo momento condicional es muy predecible y el primer momento condicional es cero. El meta-etiquetado de López de Prado solo funciona cuando se monta *encima* de una señal primaria que ya tiene asimetría direccional; sobre OHLCV propio no fabrica dirección, solo reescala volatilidad. **Mando aparcar formalmente la familia CUSUM / triple barrera / meta-etiquetado sobre OHLCV puro.**

### 2. Qué propiedad del mercado fija el techo intradía en ~0,4 pb (la banda de no-arbitraje del jugador marginal)
Cuando bajamos a 60 minutos y metimos 30 variables en `res_011`, la dirección **no fue cero**: salió `t = 3,83`, tirada por la reversión relativa frente a 10 semejantes (`-z_menos_sem`: comprar la acción que se atrasó en la última hora respecto a sus 10 pares históricos). ¿Por qué existe esa asimetría y por qué vale exactamente **+0,36 a +0,45 pb** y no +4,0 pb?

Mírese el desglose por liquidez de LightGBM en `res_011` (2022–2024):
- Tercil más líquido del top-400: **+0,19 pb** (`t = 2,03`)
- Tercil medio: **+0,30 pb** (`t = 1,21`)
- Tercil menos líquido del top-400: **+0,59 pb** (`t = 3,86`)

Esa escalera es una radiografía exacta de la microestructura moderna. En las 400 mayores empresas de EE. UU. operan mesas de *stat-arb* y creadores de mercado HFT con acceso directo al libro de órdenes (ITCH/Pillar) y latencia de microsegundos. Su propia fricción marginal (media horquilla efectiva e impacto adverso al cruzar) ronda **0,2 a 0,6 pb** según el tercil de liquidez. Toda discrepancia de precio superior a esa banda la arbitran ellos *dentro del mismo minuto*, antes de que cierre nuestra vela `H` y entremos en `H+1`. Lo único que dejan vivo en las velas cerradas de minuto es **el residuo que cae dentro de su propia banda de no-arbitraje (~0,4 pb)**.

### 3. ¿De quién es el límite?
- **No es de la familia de aprendices**: Ridge (lineal) da `+0,45 pb` y LightGBM (árboles no lineales) da `+0,36 pb` (correlación OOS `+0,47`). Cambiar a redes neuronales sobre las mismas velas no sacará 4 pb de una banda de no-arbitraje cerrada a 0,5 pb.
- **No es del muestreo**: en `res_011` eliminamos los eventos y usamos los 3 millones de filas del corte transversal completo, logrando resolución de `±0,003 σ_h`.
- **En los plazos ya medidos (15–60 min, 1 noche y 5 sesiones), es un límite conjunto del DATO (solo OHLCV, sin información fundamental ni de libro/posicionamiento) y del UNIVERSO (operar exclusivamente el top-400 más arbitrado del mundo con órdenes de apenas ~2.000 €).**
- **En los plazos aún NO medidos con variables construidas (1 sesión y 20 sesiones)**: todavía no podemos afirmar ausencia de dirección porque no se han corrido. El plazo de 1 sesión se cierra en ~3 minutos en la vuelta siguiente (Prueba n.º 11).

---

## El camino más corto y más barato a los +300 €/día

La cuenta del objetivo del humano es clara: **+300 €/día con ≤ 150.000 € en riesgo** son **+20 pb/día sobre el capital**, conseguidos con decenas de apuestas pequeñas (`1.500 € – 2.500 €` por plaza) montadas sobre una estructura largo-corto diversificada como el libro (b).

Hoy tenemos una ventaja competitiva enorme que el laboratorio **estaba desperdiciando**: **nuestro tamaño por orden es de 1.500 € a 2.500 €**. Meter órdenes de 2.000 € a competir usando solo velas de 1 minuto en Apple, Microsoft y Exxon contra Citadel y Jane Street es pelear donde ellos caben y ven antes. En cambio, un fondo cuantitativo de 500 M$ **no puede** meter órdenes en acciones que negocian entre **5 M$ y 50 M$ al día**, mientras que una orden nuestra de 2.000 € es el **0,004% – 0,04% de su volumen diario** (capacidad de sobra, sin mover el mercado).

Si la Prueba n.º 11 a 1 sesión confirma lo anticipado, el camino más corto y barato a los +300 €/día sale de combinar **cambio de universo + dato fuera de OHLCV**, en este orden estricto de coste/beneficio:

1. **Prioridad 1 (El camino principal: Universo ampliado a *Mid/Small Caps* líquidas + Catalizadores fundamentales con timestamp exacto)**:
   - **Qué comprar/descargar**:
     - (a) OHLCV diario e intradía de **todas las acciones de EE. UU. con liquidez (ADV) entre 3 M$ y 100 M$/día** (~1.800–2.500 acciones, incluyendo bajas históricas para no introducir sesgo de supervivencia).
     - (b) **Calendario real de resultados con timestamp exacto (BMO / AMC) + consenso y sorpresa de EPS/Ingresos** (y, si el proveedor lo incluye en el mismo paquete barato —tipo Polygon + Benzinga / FMP—, **titulares de noticias corporativas y cambios de guía/analistas con timestamp al segundo**).
   - **Por qué es el camino más corto a +300 €/día**: combina dos fuentes de alfa documentadas de decenas de pb que siguen vivas fuera de las mega-caps: (i) **deriva post-resultados y post-noticia (PEAD)** a 1–5 sesiones en empresas con poca cobertura de analistas (donde las sorpresas extremas dejan derivas brutas de **30 a 150 pb**, no 0,4 pb), y (ii) **reversión relativa a semejantes (`-z_menos_sem`)** a 1 sesión / 60 min trasladada a ese tramo de liquidez de 5–50 M$/día donde la banda de no-arbitraje es varias veces mayor que en el top-400.

2. **Prioridad 2 (Dato gratuito o barato de posicionamiento y asimetría informativa, para sumar como columnas al mismo libro diario)**:
   - **Compras de *insiders* de la SEC (Form 4 en EDGAR — GRATUITO, con `acceptanceDatetime` exacto al segundo)** + **Interés en corto diario / coste de préstamo (*Short Interest & Borrow Fee*)**. Identifican quién tiene información interna real (clusters de compras de directivos en *mid/small caps*) y quién está forzado por inventario/préstamo caro a 1–10 sesiones.

3. **Prioridad 3 (Solo si el humano prefiere operar exclusivamente Large Caps a minutos/subasta)**:
   - **Feed de desequilibrios de subasta (NOII de Nasdaq / NYSE Imbalance, 15:45–15:59) y cotizaciones NBBO**. Es más caro, exige ejecución muy cuidada antes del cruce y compite de frente en el top-400, por lo que lo sitúo **detrás** de las prioridades 1 y 2 para un capital de 150.000 €.

---

## Rumbo inmediato: las siguientes pruebas

1. **Vuelta inmediata (Prueba n.º 11, listón `|t| = 2,17`, ~3 minutos de servidor): Modelo transversal a 1 sesión (MOC de `D` → MOC de `D+1`) con variables construidas inter-día + intradía hasta las 15:31 + semejantes**, y lectura descriptiva de la misma predicción mantenida a **5 y 20 sesiones**.
   - **Argumento**: Cuesta solo ~3 minutos porque reutiliza `026_tabla_intradia_v2.parquet` ya guardada en disco (sin reabrir un solo fichero crudo de minutos) junto con `daily.parquet` (~11 s). Cierra sin ningún hueco los dos plazos que aún estaban `sin medir` con variables construidas (`1 sesión` y descriptivo a `20 sesiones`) usando ejecución en subastas de cierre (`Close_D → Close_{D+1}`) decidida a las **15:35** (29 minutos después del último dato usado a las 15:31: cero fuga y cero rebote de horquilla).
2. **Después de la Prueba n.º 11**:
   - **Si muere** (`< +0,040 σ_d` en 2022–2024 o `t < 2,17`; mi predicción es `0,000 a +0,020 σ_d`, es decir, `0 a +3 pb/día`): **NO hay Prueba n.º 12 sobre `raw_stocks` actual**. Queda firmado con números en todos los plazos (15m, 30m, 60m, noche, 1d, 5d, 20d) que el OHLCV del universo actual está agotado, y el laboratorio pasa directamente a ingerir los datos de la **Prioridad 1 (+ Form 4 SEC gratuito)**.
   - **Si pasa** (`≥ +0,075 σ_d`, `t ≥ 2,17`, positivo en 2023 y 2024): pasa al falsador y se monta sobre el libro (b) midiendo su cola.
3. **Qué NO merece servidor (cortado)**:
   - Ningún modelo más a 15, 30 o 60 minutos sobre el OHLCV actual (redes neuronales, barrido de hiperparámetros, meta-etiquetado, filtros de percentil extremo): pasa a **V18**.
   - Ningún muestreo nuevo del creativo para `correr.py`.

---

## Encargo concreto al implementador (`bitacora/ENCARGO_IMPLEMENTADOR.md`)

> El bucle debe entregar este encargo exacto al implementador en la próxima vuelta en lugar de su encargo fijo, sin que el creativo escriba muestreo nuevo:

```markdown
# ENCARGO AL IMPLEMENTADOR — Prueba n.º 11: Modelo transversal a 1 sesión (MOC D → MOC D+1) + lectura descriptiva a 5 y 20 sesiones

## 0. Reglas duras
- **NO uses `criba/correr.py`**, **NO modifiques `criba/motor.py`** y **NO abras ningún fichero crudo de minutos** (toda la parte intradía ya está calculada en `bitacora/contrastes/026_tabla_intradia_v2.parquet`). Tiempo total esperado: **< 3 minutos**.
- Corta todos los `daily.parquet` estrictamente en `<= 2024-05-31` nada más leerlos. El tramo posterior a junio de 2025 sigue prohibido.
- Limpieza de datos diarios exacta de `contrastes/023`: excluye `TIE` y `BMC`; aplica los factores de ajuste de `AAPL` (`< 2020-08-31`) y `KDP` (`< 2018-07-10`). **Nunca mezcles precios en niveles entre `daily.parquet` y la tabla intradía** (solo se cruzan columnas adimensionales por `(ticker, sesion)`).
- Esta ejecución consume **1 sola plaza** en `bitacora/registro_pruebas.csv`: **Prueba n.º 11 (LightGBM 1 sesión, listón `|t| = 2,17`)**. Guarda el script en `bitacora/contrastes/027_modelo_1sesion.py`, su salida literal en `027_modelo_1sesion.salida.md` y el informe en `bitacora/informes/res_012_modelo_transversal_1sesion.md`.

## 1. Universo, instante de decisión y objetivo (cero fuga de los últimos 29 minutos)
- **Universo elegible en sesión `D`**: top-400 acciones por mediana de 20 sesiones de `Close * Volume` hasta `D-1` (`shift(1)`), con `Close_{D-1} >= 5,0`, `beta` válida (60 sesiones hasta `D-1`) y `sig_d` válida (desviación típica de 60 sesiones, mín. 40, del residuo diario `r - beta * rs` hasta `D-1`).
- **Instante de decisión en `D`**: **15:35 NY** (para enviar órdenes MOC a la subasta de cierre de `D` antes del límite de las 15:50).
  - **PROHIBICIÓN CRÍTICA DE FUGA**: Como decides a las 15:35 de `D`, **ninguna variable `X` de la fila `D` puede usar `Close_D`, `High_D`, `Low_D` ni `Volume_D` de `daily.parquet`** (porque contienen información de 15:31 a 16:00). De `daily.parquet` en `D` solo es legal usar `Open_D` (conocido a las 09:30), y todo lo demás de `daily.parquet` va desplazado hasta `D-1`. De `026_tabla_intradia_v2.parquet` se toman las filas con **`hora == 300`** (decisión 14:30, cuya columna `y_s60` mide el tramo `14:31 -> 15:31`, **ya cerrado y conocido a las 15:35**).
- **Etiqueta objetivo principal (1 sesión, MOC `D` → MOC `D+1`)**:
  - `r_d1 = log(Close_{D+1} / Close_D)`, `rs_d1 = log(Close_SPY_{D+1} / Close_SPY_D)`.
  - `y_d1 = (r_d1 - beta * rs_d1) / sig_d` (con `beta` y `sig_d` hasta `D-1`).
  - `A_y_d1 = y_d1
