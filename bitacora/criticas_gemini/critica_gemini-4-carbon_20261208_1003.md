<!-- razonado por gemini-4-carbon, 20261208_1003 -->

# Crítica 016 — Diagnóstico mecánico tras diez informes, corrección de la aritmética y encargo directo del modelo transversal

Fecha: 2026-12-06. Crítico, vuelta 16.
Leído: `00_ESTADO.md`, `VETOS.md` (V1–V17), `00_HISTORIAL.md` completo (`res_001` a `res_010`, críticas 001–015, propuestas 013–018). No hay informe nuevo desde `res_010` (8 pruebas en `registro_pruebas.csv`; listón de la prueba n.º 9: **|t| = 2,09**).

---

### Veredicto sobre la prueba

**No se puede saber con esto, y qué haría falta.**
No ha corrido ninguna prueba nueva desde la crítica 015 porque el bucle solo sabía lanzar `correr.py` sobre un `instantes()` y el paso pendiente es una tabla multivariante con modelo walk-forward. Con el mecanismo nuevo de `bitacora/ENCARGO_IMPLEMENTADOR.md` ese bloqueo termina hoy. Lo que hace falta —y dejo encargado más abajo, listo para correr en ~22 minutos de una sola sentada— es construir la tabla intradía corregida **con señales cruzadas de activos semejantes obligatorias** y correr sobre ella la **Prueba n.º 9**.

Pero antes de gastar un minuto más de servidor, toca hacer el trabajo que explica los diez informes acumulados y corregir dos errores nuestros (la aritmética vieja de la cola y un descarte por comisiones inventadas).

---

### Diagnóstico mecánico: por qué diez informes no encontraron dirección

El hecho bruto es conocido: 8 pruebas de signo y 2 de estructura del libro. Ninguna dio dirección cobrable en 2022–2024. La razón no es mala suerte: son **tres mecanismos físicos distintos**, y separarlos dice exactamente qué está muerto y dónde sí puede haber dinero.

#### 1. Por qué CUSUM y los muestreos de eventos (`res_001` a `res_005`) clavan el movimiento (`t` de 9,6 a 21,4) y dan cero en dirección (`t` entre −0,53 y +0,89)
- **Memoria larga del segundo momento frente a arbitraje del primero:** En las ~400 mayores acciones de EEUU, la varianza condicional $\mathbb{E}[r_{t+1}^2 \mid \mathcal{F}_t]$ se agrupa durante días y semanas (llegada de noticias en racimos, troceo de órdenes institucionales, regímenes de liquidez). Cualquier filtro que seleccione saltos recientes de precio (`cusum_15`, `reversion_cupo`), picos de volumen (`volumen_quieto`), ventanas anuales de resultados (`resultados_calendario`) o compresión extrema de varianza (`calma_residual`, por vuelta a la media de $\sigma$) acierta de lleno el **tamaño** del recorrido futuro. En cambio, el primer momento $\mathbb{E}[r_{t+1} \mid \mathcal{F}_t]$ sobre el precio pasado de una mega-cap aislada está arbitrado hasta el borde de la fricción.
- **El filtro CUSUM es ciego al agente que mueve el precio:** Un desplazamiento acumulado de $1,5\sigma$ mezcla en la misma bolsa dos flujos de signo contrario:
  1. **Flujo informado / revisión fundamental**, que continúa o se queda en el nuevo nivel.
  2. **Demanda puntual de liquidez / presión de inventario**, que revierte.
  Al promediarlos sin una variable que identifique *quién* empuja (o si los pares del mismo negocio se movieron a la vez), continuación y reversión **se cancelan a cero en la media** (`+0,001σ` en `res_001`) mientras **se suman en la varianza** (`+9,1%` de rango extra).
- **El aparato de López de Prado montado aquí (eventos CUSUM + triple barrera 0,8/1,2) no sirve para descubrir dirección, y lo doy por superado:** López de Prado diseñó la triple barrera y el meta-etiquetado dando por supuesto que *ya existe un modelo primario con ventaja direccional*. Sin modelo primario, imponer barreras asimétricas (objetivo $0,8\sigma$, stop $1,2\sigma$) sobre eventos que tienen el doble de huecos nocturnos (10,7%–14,5% frente a 8,1% en el control) fabrica una esperanza negativa artificial en la Puerta 2 ($t \approx -2,0$ en `res_003` y `res_004`) cuando el retorno real a 5 sesiones era cero ($+0,003\sigma$ y $+0,010\sigma$). Además, filtrar un cupo del 2%–5% tira el 95% del panel transversal. **Abandonamos el muestreo de eventos + triple barrera como motor de búsqueda de señal.**

#### 2. Por qué la asimetría de corto plazo en minutos existió hasta 2021 y se evaporó en 2022 (`res_006`, `res_008`, `res_010`)
- En las tres pruebas intradía/nocturnas miramos **reversión univariante de la propia acción (o de SPY)**: lo que paga dar liquidez contra el movimiento reciente.
- En acciones del top-400, la compensación física por dar liquidez es del orden de media a una horquilla efectiva: **1 a 2,4 pb brutos**. Eso es exactamente lo que pagó entre 2016 y 2021 (`res_008`: ~2,4 pb en la subasta; `res_010`: ~1,0 pb en la hora).
- En `res_010` quedó grabada la autopsia mecánica de su muerte en 2022–2024 (`−0,003σ`, `t −0,20`):
  1. **Latencia de vela:** Un tercio del pago histórico desaparecía en el único minuto de espera entre el cierre de la ventana `H` y la entrada en `H+1` (`+0,031σ` → `+0,021σ`, pérdida de 0,4 pb). Quien da liquidez hoy cotiza mirando el libro L2/L3 y el feed de desequilibrios de subasta (NOII/NYSE) *antes* de que cierre la vela de minuto.
  2. **Selección adversa con volumen alto:** En `res_010`, la dosis salió al revés (a más volumen relativo `vrel`, *menos* reversión: `−0,019σ` entre tercil alto y bajo). Cuando una acción grande mueve $>2\sigma$ con 4 veces su volumen normal en una hora sin que sepamos qué hacen sus pares, no es inventario inocente de un creador de mercado: es información nueva, y ponerse delante pierde dinero.

#### 3. Alcance exacto de lo descartado (para no extrapolar de más)
Decir «no hay dirección en OHLCV» sin apellidos es falso. Lo que está demostrado es:
- **A 5 sesiones, con precio y volumen propios de la acción aislada**, no hay dirección distinguible de cero (resolución $\pm 0,01\sigma - 0,02\sigma$).
- **A minutos/subasta (15–60 min y cierre→apertura), con una sola variable de reversión del propio activo**, la prima de liquidez murió en 2022.
- **Lo que NO se ha medido en ningún plazo:** (i) **señales cruzadas entre activos semejantes** (lead-lag: el grupo de pares correlacionados se movió y esta acción aún no, o viceversa, que permite separar noticia común de desequilibrio aislado); (ii) **flujos institucionales partidos en varios días a la misma hora** (`mv_*`, donde cobrar exige aguantar riesgo direccional que un HFT de horquilla no quiere); (iii) **el plazo de 1 sesión (y su partición Noche vs Día)**, completamente virgen en el laboratorio.

---

### Las cuatro preguntas, en su orden

#### 1. ¿El número mide lo que dice medir?
En los diez informes acumulados el armazón estadístico ya es sólido: comparación estricta dentro de la misma sesión (o sesión y hora), `t` agrupado por sesión, contraste en simple y en logaritmos, y lectura prioritaria en 2022–2024.
Quedan **dos defectos técnicos de datos** identificados que corrijo hoy mismo en el encargo antes de entrenar nada:
1. En `res_010`, la beta de SPY se calculó con la vela de las 15:59; cada media sesión dejaba en blanco ~61 sesiones posteriores y borró **374 sesiones (sobre todo de 2023)**. En la tabla `026` la beta sale obligatoriamente de `SPY/daily.parquet` con `.shift(1)`.
2. En `res_010` no se partió 2022–2024 por proveedor de minutos (Alpha Vantage vs Polygon, identificable por tener vela $\ge$ 16:00 como en `contrastes/022`). En la tabla `026` entra la columna `poly` para verificar que ninguna variable (especialmente BVC) sea un artefacto del cambio de proveedor.

#### 2. ¿Se puede cobrar? (Hechos operativos, cero costes supuestos)
Por orden expresa del humano, las comisiones quedan fuera de todo juicio. **Revoco formalmente el argumento de la crítica 011 que descartó operar a 5 sesiones para objetivos intermedios invocando un mínimo por orden sobre 40 órdenes/día.** Nos atenemos exclusivamente a hechos medidos:
- **Libro de referencia (b) a 5 sesiones (`res_009`):** **39 órdenes/día**, tamaño medio **~1.280 € por plaza** (127.700 € brutos medios en 100 plazas, 50 largas y 50 cortas), en el top-400 por volumen en dólares hasta `D-1`. Operable sin mover mercado.
- **Reversión horaria por eventos (`res_010`):** **84 órdenes/día**, tamaño **~19.000 € por orden**, top-400 por liquidez, resultado bruto **+0,8 pb** en 2016–2024 y **−0,1 pb** en 2022–2024; **0,4 pb** se pierden en 1 minuto de espera. No cobrable en 2022–2024 porque el propio bruto es negativo.
- **Requisito operativo para el modelo intradía (Prueba n.º 9):** Operar el decil superior contra el inferior en las 5 horas sin netear generaría **~800 órdenes/día de ~1.900 €**. En el encargo exijo medir el hecho real: **órdenes/día neteando posiciones entre horas consecutivas** (tanto para Decil 10−1 como para Vigintil 20−1, ~20 plazas por lado de **~3.750 €**), bruto en pb por ida y vuelta, y cuántos pb se pierden entrando 1 minuto más tarde (`H+2`). Con esos números el humano resta su estructura real.

#### 3. ¿Acerca al objetivo o solo mejora una métrica? (Nueva aritmética de la cola)
Derogo toda la aritmética vieja que exigía Sharpe 8,5 o Sharpe 13 para tener cero días bajo −2.000 € o $\le 1\%$ bajo −1.000 €. Con el objetivo real del humano (**+300 €/día o lo más cerca posible, máximo 150.000 € en riesgo, pendiente suave con muchas apuestas que se contrarresten, aceptando algunos días bajo −2.000 € pero no muchos**), aparece un hecho clave que no se había dicho:

- **En la cola nos sobra colchón:** El libro (b) (`res_009`, 127.700 € brutos, 100 plazas L/S) tiene una desviación diaria de apenas **~220–230 €/día**, **0 días bajo −2.000 €** en 40 sorteos (peor día −1.628 €) y 0,05% bajo −1.000 €. Como el humano acepta *algunos* días bajo −2.000 € (digamos 5 a 12 días en 8 años, ~1 por año), un libro largo-corto bien diversificado puede trabajar con una desviación diaria de **500 a 750 €/día** (por ejemplo, concentrando en el vigintil extremo 5%/5% = 40 plazas en vez de 100, o sumando rotaciones intradía). Con `sd` de 500–750 €/día, +300 €/día requieren un **Sharpe anual de ~6 a ~9,5**, y +150–200 €/día ("lo más cerca posible") requieren un **Sharpe de ~3,5 a ~5**.
- **Lo que manda ahora es solo el bruto por rotación sobre 150.000 € de exposición máxima:** +300 €/día sobre 150.000 € son **+20 pb/día**.
  - A **5 sesiones** (0,2 rotaciones/día): hacen falta **~100 pb por apuesta** ($\sim 0,32\sigma_{5d}$).
  - A **1 sesión** (1 rotación/día, o 2 si se separan Noche y Día): hacen falta **~20 pb por sesión** ($\sim 10\text{ pb}$ por tramo Noche/Día, $\sim 0,15\sigma_{1d}$).
  - A **60 minutos** (5 rotaciones/día): hacen falta **~4 pb por apuesta** ($\sim 0,10\sigma_{60m}$); y con **2 pb por apuesta** ($\sim 0,05\sigma_{60m}$) ya estamos en **+150 €/día** brutos con curva suave.

#### 4. ¿Hacia dónde apunta lo acumulado? ¿El laboratorio avanza o se repite?
- **¿Qué sabemos hoy que no sabíamos hace diez pruebas?** Sabemos cuatro cosas medidas: (1) a 5 sesiones el precio/volumen propio predice amplitud del rango y cero dirección; (2) el sistema viejo perdía la cola por ir solo largo mal cubierto de beta; (3) un libro L/S de 100 plazas escalado por dispersión retardada resuelve la cola sin ventaja; (4) la reversión univariante de minutos/subasta pagaba 1–2 pb hasta 2021 y está a cero desde 2022. **De las dos últimas vueltas sin informe no hemos aprendido nada del mercado.**
- **¿Se estrechan las hipótesis?** En reglas simples de una acción aislada se estrecharon hasta agotarse. Lo que queda en estos datos es exactamente **el cruce transversal multivariante (pares + periodicidad entre días)** en dos relojes: **60 minutos** y **1 sesión (Noche/Día)**.
- **¿Estamos a punto de gastar servidor y contador en algo anticipable? Sí, y corto la mitad del plan de la crítica 015 ahora mismo:**
  1. La crítica 015 planeaba gastar **dos pruebas del contador** en la misma tabla intradía: Prueba 9 con Ridge (`alpha=1000`) y Prueba 10 con LightGBM (`num_leaves=31, n_estimators=300`), prediciendo ella misma que Ridge iba a dar cero y morir. Eso es quemar una bala del registro en confirmar lo obvio (un modelo lineal no puede separar reversión cuando los pares están quietos de continuación cuando los pares acompañan) y usar además un LightGBM demasiado profundo (31 hojas $\times$ 300 árboles memorizan ruido intradía cuando $R^2 < 0,05\%$). **Lo unifico en UNA sola prueba (Prueba n.º 9, listón 2,09):** un ensamble fijo 50/50 en rango de `Ridge(alpha=1000)` + `LightGBM somero (max_depth=3, num_leaves=8, lr=0.03, n_estimators=150, min_child_samples=10000, reg_lambda=100)`.
  2. La crítica 015 dejaba las columnas de semejantes como *"si no da tiempo, se corre sin ellas"*. **Lo prohíbo.** La divergencia frente a las 10 acciones más correlacionadas es el único mecanismo de la tabla que cruza información entre activos (arbitraje estadístico real) y calcularla vectorizada tarda menos de 15 segundos. Pasa a **5 columnas obligatorias**.
  3. La crítica 015 gastaba una vuelta entera solo en guardar el parquet (Paso 0) y otra en correr el modelo. Como construir la tabla tarda ~19 min y entrenar el walk-forward tarda ~2 min, **van juntos en el mismo encargo**, con un cortafuegos: si la calibración aleatoria da $|t| \ge 2,0$, el script aborta antes del modelo y no gasta prueba.

---

### Lo que esto cambia en el estado

Reescribo `bitacora/00_ESTADO.md` entero (después del separador) para que se lea en tres minutos:
1. Limpio toda la aritmética derogada de Sharpe 8,5 / 13 y cualquier juicio basado en comisiones.
2. Acoto cada línea muerta al plazo y variables exactos en que se midió.
3. Sustituyo las seis casillas originales de ejes por un **marco profesional de cinco fuentes de alfa y quién las paga**, explicando qué faltaba en el mapa viejo (relaciones cruzadas entre activos, descomposición Noche/Día a 1 sesión, eventos/noticias punto-en-el-tiempo y tramo de capitalización mid-cap).
4. Dejo una sola pregunta abierta y el encargo directo de la Prueba n.º 9.

---

### Rumbo: las tres próximas direcciones (y cuál es el camino más corto a +300 €/día)

1. **Dirección 1 — Prueba n.º 9 (listón |t| = 2,09), AHORA MISMO vía `ENCARGO_IMPLEMENTADOR.md`:**
   Tabla intradía corregida (`SPY/daily.parquet`, columna `poly`, salida `H+2`) + **5 variables cruzadas de los 10 semejantes** + 8 de periodicidad/BVC (015) + 19 intradía (014) = **32 variables en rango transversal**, evaluadas con el ensamble fijo 50/50 Ridge + LightGBM somero en walk-forward anual 2018–2024 a 60 minutos. Coste: ~22 minutos, 1 prueba.
2. **Dirección 2 — Prueba n.º 10 (listón |t| = 2,13), a 1 sesión partida en Noche (Cierre → Apertura) y Día (Apertura → Cierre):**
   Es el gran hueco sin medir (`00_ESTADO.md` §1) y cuesta **< 3 minutos de servidor** porque reutiliza `daily.parquet` (con las correcciones de splits de `023`) y la foto de las 14:30 de la tabla `026` sin volver a abrir minutos. Mide el arbitraje estadístico clásico de residuos a 1–5 días contra los 10 semejantes y contra 5 componentes PCA, aprovechando el *tug-of-war* documentado entre flujos nocturnos y diurnos. Corre tanto si la 9 muere (para cerrar el diagnóstico de OHLCV) como si la 9 vive (para sumar una segunda pata descorrelacionada que suavice la curva hacia +300 €/día).
3. **Dirección 3 — El camino más corto y real a +300 €/día si las Pruebas 9 y 10 dan $< +0,05\sigma$ en 2022–2024: CERO pruebas más en OHLCV del top-400 y cambio de dato + tramo de liquidez:**
   Si dos modelos transversales completos (a 60 min y a 1 sesión, con pares y periodicidad) dan cero en 2022–2024, queda demostrado con seguridad que **las velas OHLCV de las 400 mega-caps de EEUU no contienen +20 pb/día**. En ese instante se para en seco toda búsqueda en este dataset y el camino más corto a +300 €/día con 150.000 € pasa a ser:
   - **Primero, Noticias y Resultados punto-en-el-tiempo (timestamp exacto + sorpresa de resultados / titulares) + ampliación a Mid-Caps líquidas (Russell 1000/2000 con volumen diario de 5 M$ a 50 M$):** Con órdenes de 1.500–3.500 €, nuestro impacto en una acción de 10 M$/día de volumen es nulo (0,02% del ADV), mientras los grandes pods multi-billón no caben y las derivas post-noticia / post-earnings duran de horas a 3 días con recorridos de **30 a 150 pb**, un orden de magnitud por encima del techo de 1 pb del OHLCV en mega-caps.
   - **Segundo (solo si el humano prefiere microestructura pura intradía):** Cotizaciones L1 (NBBO bid/ask por minuto o segundo) + feed histórico de desequilibrios de subasta (NYSE/Nasdaq 15:50–15:59).

**Qué NO merece servidor:** Más muestreos CUSUM o triple barrera (V18); reglas sueltas de 1–2 variables en minutos (V17) o a 5 sesiones (V1, V5–V9); operar barras OHLCV a 1 minuto sin NBBO (es medir rebote bid-ask ilusorio); redes profundas sobre OHLCV antes de ver qué da GBDT somero; afinar más la cola en vacío (V14–V15).

---

### Contenido exacto para `bitacora/ENCARGO_IMPLEMENTADOR.md`

```markdown
# Encargo directo al implementador (Crítica 016) — Tabla intradía v2 + Semejantes + Prueba n.º 9

Ignora el encargo fijo de correr `criba/correr.py`. NO copies nada a `criba/muestreos/` ni llames a `correr.py`.
Construye y ejecuta un único script reproducible: `bitacora/contrastes/026_tabla_y_modelo_intradia.py`.

## 1. Construcción de la tabla (`bitacora/contrastes/026_tabla_intradia_v2.parquet`)
Parte del código de `bitacora/muestreos_sin_medir/misma_ventana_dias_previos.py` sobre el periodo `2016-06-01` a `2024-05-31` (PROHIBIDO abrir o cargar fechas posteriores a `2024-05-31`), filtrando a las elegibles del **top-400 por liquidez en dólares hasta D-1** (mediana de 20 sesiones de `Close * Volume` con `.shift(1)` y lista de limpieza diaria de `contrastes/023`: fuera `TIE` y `BMC`, corregidos `AAPL 2020-08-31` y `KDP 2018-07-10`, quitando acciones-día con alguna ventana de `|retorno| > 25%`).

Antes de generar la tabla, verifica y asegura estas **3 correcciones** en el constructor:
1. **`beta` diaria desde `SPY/daily.parquet`**: covarianza/varianza rolling de 60 sesiones con `.shift(1)` usando el cierre diario de `SPY/daily.parquet` (NUNCA la vela de las 15:59 de minutos, que perdía 374 sesiones tras medias sesiones). Comprueba que el total de sesiones útiles ronda ~1.980–2.000 (y ~590 en `2022-2024`).
2. **Columna `poly` (booleana)**: `True` si el fichero de minutos de ese `(ticker, sesion)` tiene alguna vela con hora `>= 16:00` (hora NY), `False` en caso contrario (Alpha Vantage).
3. **Columna `y_s60_m2`**: igual que `y_s60` (retorno residual frente a `beta * SPY` dividido por `sig_h`), pero entrando 1 minuto más tarde: desde la apertura de `H + 2` hasta `H + 62`. Guarda también el retorno residual simple en puntos básicos (`ret_res_pb_s60` y `ret_res_pb_s60_m2`) para reportar pb exactos sin aproximaciones.

## 2. Las 5 columnas cruzadas de semejantes (OBLIGATORIAS, post-proceso vectorizado)
Al cierre de cada mes `M-1`, usando solo retornos residuales diarios (`r_i - beta_i * r_SPY`) de las 250 sesiones previas `<= fin de M-1` (mínimo 150 sesiones válidas comunes), calcula la matriz de correlación entre las acciones del universo activo en ese cierre de mes y asigna a cada acción `i` sus **10 vecinas con mayor correlación de Pearson** (lista fija para todas las sesiones del mes `M`; antes de tener 150 sesiones iniciales, deja `NaN`).
Sobre la tabla pivotada por `(sesion, hora)`, añade estas 5 columnas (media sobre las vecinas con dato válido en esa sesión y hora; `NaN` si hay `< 3` vecinas con dato):
1. `z_sem`: media de `z` de las 10 semejantes.
2. `z_div_sem`: `z - z_sem`.
3. `vrel_sem`: media de `vrel` de las 10 semejantes.
4. `z_ap_div_sem`: `z_desde_apertura` propio menos media de `z_desde_apertura` de las 10 semejantes.
5. `ayer_div_sem`: `res_ayer` propio menos media de `res_ayer` de las 10 semejantes.

Guarda el parquet completo en `bitacora/contrastes/026_tabla_intradia_v2.parquet`.

## 3. Paso 0 — Calibración y cortes descriptivos (no suben el contador)
Define `A_y_s60` = `y_s60` menos la media de `y_s60` de todas las elegibles de la misma `(sesion, hora)`. Todos los estadísticos `t` se calculan agrupando errores por **`sesion`** (`ols_agrupado` del motor).
1. **Calibración obligatoria**: signo aleatorio `{-1, +1}` con `np.random.default_rng(0)` multiplicado por `A_y_s60` sobre todas las elegibles. **Si `|t| >= 2.0`, ABORTA el script con error y NO corras el modelo ni escribas en `registro_pruebas.csv`.**
2. **Descriptivos en la salida**:
   - Relectura de la regla 014 (`|z| > 1.5` y `vrel > 2.0`, pago `-sign(z) * A_y_s60`) en `2016-2021` y `2022-2024`, y `2022-2024` partido por `poly == False` (AV) vs `poly == True` (Polygon).
   - Corte B de la idea 015 (§4.B) en `2016-2021` y `2022-2024`, partido por `poly`, y versión con `mv_*` ortogonalizado contra `beta` dentro de `(sesion, hora)`.
   - Corte puro de divergencia de pares: decil inferior menos decil superior de `z_div_sem` en `2016-2021` y `2022-2024`.

## 4. Prueba n.º 9 del registro (listón |t| = 2,09) — Modelo transversal walk-forward
- **32 variables predictoras**: las 19 de la 014 (`z`, `vrel`, `sig_h`, `beta`, `r_spy_win`, `z30`, `z15`, `z5`, `acel`, `z_desde_apertura`, `r_spy_desde_apertura`, `dist_vwap`, `pos_rango_dia`, `vrel_5m`, `vol_realizada_15_60`, `rango_ventana`, `liq`, `res_ayer`, `hueco_noche`) + las 8 de la 015 (`mv_*`, `bvc_*`) + las 5 de semejantes (`z_sem`, `z_div_sem`, `vrel_sem`, `z_ap_div_sem`, `ayer_div_sem`). *(Nota: verifica los nombres exactos de las 19+8 columnas en `misma_ventana_dias_previos.py`; no metas jamás ninguna columna `y_*` ni `yb_*` ni `ret_res_*` ni `poly` en X).*
- **Transformación causal transversal**: dentro de cada `(sesion, hora)`, transforma cada variable `X_j` a rango uniforme en `[-0.5, +0.5]`, rellenando los `NaN` con `0.0`.
- **Walk-forward expansivo por años**: para `Y` en `2018, 2019, 2020, 2021, 2022, 2023, 2024`, entrena con todas las filas de años `< Y` (con objetivo `A_y_s60` recortado a `[-5.0, +5.0]` SOLO en entrenamiento) y predice `Y` (evaluando SIEMPRE sobre `A_y_s60` y `ret_res_pb_s60` SIN recortar).
- **Aprendiz único (1 sola fila en `registro_pruebas.csv`, prueba n.º 9)**:
  - `m1 = Ridge(alpha=1000.0, random_state=0)`
  - `m2 = LGBMRegressor(num_leaves=8, max_depth=3, learning_rate=0.03, n_estimators=150, min_child_samples=10000, reg_lambda=100.0, subsample=0.5, subsample_freq=1, colsample_bytree=0.8, random_state=0, n_jobs=-1, verbose=-1)`
  - Señal combinada en cada `(sesion, hora)`: `S = 0.5 * rango_sh(pred_m1) + 0.5 * rango_
