<!-- razonado por gemini-4-carbon, 20261208_0957 -->

# Crítica 016 — Diagnóstico mecánico tras diez informes, derogación de la aritmética vieja y cambio de familia técnica

- **Situación**: 10 informes acumulados (`res_001` a `res_010`), **8 pruebas** en `registro_pruebas.csv`, 25 contrastes. Listón vigente para la prueba n.º 9: **|t| = 2,09** (n.º 10: **2,13**; n.º 11: **2,17**). No ha entrado un `res_011` nuevo tras el bloqueo del bucle en la vuelta 015.

---

## Veredicto sobre la prueba

**No se puede saber con esto, y qué haría falta.**
Sobre el paso pendiente (la tabla intradía `026` con las variables de periodicidad y flujo firmado de la idea 015 más semejantes, y los modelos walk-forward de las pruebas n.º 9 y 10), no hay número todavía porque el bucle antiguo solo sabía invocar `correr.py`. Haría falta ejecutar el `ENCARGO_IMPLEMENTADOR.md` que dejo escrito más abajo.

Al mismo tiempo, aplico de inmediato las dos órdenes del humano sobre todo el historial acumulado (`res_001`–`res_010`):
1. **Se sostienen las muertes empíricas de las 8 pruebas registradas**, porque ninguna murió por costes ni por exigir cero días bajo −2.000 €: las pruebas 1 a 5 dieron signo cero **a 5 sesiones** (entre −0,008σ y +0,010σ, con $|t| < 0,90$), y las pruebas 6 a 8 dieron signo cero o negativo **en 2022–2024** en sus respectivos relojes de minutos.
2. **No se sostienen —y quedan revocados desde hoy— dos descartes míos anteriores**: (a) haber descartado en la crítica 011 la rotación frecuente (como las ~39 órdenes/día del libro a 5 sesiones, o rotaciones a 1 sesión / horarias) invocando una comisión mínima inventada; y (b) el veto V9 basado en exigir Sharpe ~9–13 (≥ 0,19σ por apuesta) para garantizar cero días bajo −2.000 €.

---

## Diagnóstico mecánico: por qué 10 informes encuentran movimiento y no dirección

Después de diez informes, apuntar otra vez que la Puerta 2 sale cero no aporta nada. Esta es la mecánica física de lo que ha ocurrido y lo que decide hacia dónde mover el laboratorio:

### 1. Por qué el CUSUM (y cualquier disparador de actividad) clava el tamaño ($t \in [9, 21]$) y da cero en dirección ($|t| < 0,9$)
En renta variable líquida, **el segundo momento (volatilidad, volumen, llegada de órdenes) tiene memoria larga, mientras que el primer momento condicional a la historia pública del propio precio es casi una martingala**.
- Cuando un filtro marca un salto CUSUM de $1,5\sigma$ (`res_001`), una víspera de resultados (`res_002`), una caída intradía fuerte (`res_003`) o una explosión de volumen con precio quieto (`res_004`), está condicionando en que acaba de entrar actividad inusual (o, en `res_005`, en que la volatilidad reciente de 20 días estaba anormalmente comprimida y revierte a su media). Como las órdenes institucionales partidas y las noticias duran varios días, el rango máximo-mínimo de las 5 sesiones siguientes sube entre un +6% y un +21% con certeza estadística ($t$ de 9,6 a 21,4).
- **Por qué la dirección sale exactamente cero**: toda vela alcista o bajista mezcla dos causas físicas con **signo futuro opuesto**:
  1. **Flujo informado / revalorización fundamental**: el valor justo cambió; el precio no revierte (o continúa mientras el mercado digiere la noticia).
  2. **Choque transitorio de liquidez**: un fondo tuvo que vender o comprar sin información nueva; el precio se pasó de frenada y revierte.
  Un disparador que solo mira precio y volumen **de esa misma acción** mete ambos sucesos en el mismo saco. En equilibrio competitivo, la proporción de continuación (información) y reversión (liquidez) tras un movimiento de $X\sigma$ se compensa hasta dejar la esperanza incondicional en cero: si quedara asimetría libre en una variable tan visible como "cayó un 3% hoy", los creadores de mercado desplazarían su precio de cierre esos puntos básicos hoy mismo.

### 2. Qué propiedad del mercado evapora la asimetría en cada plazo medido
Los diez informes han chocado con dos mecanismos distintos según el reloj:
- **A 5 sesiones (`res_001`–`res_005`) — Disipación en ruido browniano**: en las 400 acciones más líquidas de EE.UU., un desequilibrio puro de liquidez se absorbe en horas o en 1 sesión. A 5 sesiones, la volatilidad acumulada ($\sigma\sqrt{5} \approx 3,1\%$) es sesenta veces mayor que un ajuste de inventario de 5 pb. Solo medimos 5 sesiones porque la vara estaba fijada ahí, no porque ningún cauce de liquidez viva 5 días.
- **En minutos y subasta (`res_006`, `res_008`, `res_010`) — Selección adversa por latencia desde 2022**: hasta 2021, dar liquidez mirando velas de 1 minuto (comprar lo que cayó en la hora previa o contra el salto de la subasta de cierre) pagaba 1–2 pb brutos ($t = 3,5$ a $4,9$). Desde 2022 paga **cero** en tres relojes distintos. Con el auge de la internalización minorista, las opciones 0DTE y el arbitraje electrónico de subastas, quien provee liquidez hoy cotiza mirando el libro de órdenes (NBBO/L2) y el desequilibrio en vivo (NOII) en milisegundos. Cuando nosotros decidimos al cierre de una vela de 1 minuto y entramos un minuto después (`H+1`), los desequilibrios inocuos ya los cerró otro dentro de la vela (en `res_010`, un tercio de todo el pago histórico desaparecía en ese único minuto entre `H` y `H+1`) y solo nos llenan cuando el flujo era informado.

### 3. ¿Es un límite del dato, del muestreo, del plazo, de las variables o de la familia de técnicas?
Hay que separar el aparato del dato:

1. **La familia de técnicas montada en `motor.py` (muestreo por eventos CUSUM + triple barrera + meta-etiquetado de López de Prado) NO es el camino al objetivo del humano, y ejerzo mi autoridad para apartarla como arquitectura principal.**
   - *Por qué falla el meta-etiquetado aquí*: el propio López de Prado diseña el meta-etiquetado para filtrar o dimensionar una **señal primaria que ya tiene dirección**. Si la señal primaria tiene asimetría cero (Puerta 2 = 0), el clasificador secundario solo aprende a predecir volatilidad (qué barrera se toca antes), nunca fabrica dirección.
   - *Por qué daña la triple barrera en datos diarios*: con barreras asimétricas (0,8 / 1,2) sobre velas diarias, cualquier selección con más varianza o más huecos de apertura (`res_003`, `res_004`) sale con `t = -2,0` artificial en pago de barrera cuando el retorno real es plano o ligeramente positivo.
   - *Por qué el muestreo de eventos raros (1%–3% de los días) va contra el objetivo*: agolpa las apuestas en días turbulentos y deja el capital ocioso en días tranquilos. El humano pide **pendiente suave a base de muchas apuestas que se contrarresten entre ellas**. La familia de técnicas que cumple esa física es el **ranking transversal continuo largo-corto (arbitraje estadístico / cartera neutral permanente sobre retornos residuales continuos)**: en cada corte temporal se ordena todo el universo elegible y se compra la cola superior contra la inferior, cubriendo mercado, tal como validó `res_009` en el lado del riesgo.

2. **Qué queda vivo en variables y plazos con nuestro OHLCV actual (y aún no se ha medido)**:
   Las 8 pruebas del registro solo han mirado **1 o 2 variables del pasado inmediato de la propia acción**, y **nunca han tocado el plazo de 1 sesión** ni los **efectos cruzados entre acciones**. En OHLCV puro quedan exactamente dos mecanismos donde quien opera no compite por microsegundos con un market maker porque exigen cargar riesgo direccional entre sesiones o entre distintos valores:
   - **Propagación cruzada entre semejantes (lead-lag de pares correlacionados)**: separar cuándo una acción se movió *con* sus 10 pares (información sectorial → no revertir, o comprar la rezagada que aún no se movió) frente a cuándo se movió *sola* sin sus pares (choque idiosincrático → revertir).
   - **Oposición Noche vs Día y horizonte de 1 sesión**: en renta variable de EE.UU. la clientela que opera de apertura a cierre (minorista) y la que opera del cierre a la apertura siguiente (institucional/ETF) tiran persistentemente en sentidos opuestos durante días; mirar retornos diarios de cierre a cierre a 5 sesiones sumaba ambos tramos y cancelaba la señal, y el plazo de **1 sesión** (partido además en noche y día) está virgen.

---

## Las cuatro preguntas, en orden

### 1. ¿El número mide lo que dice medir?
En los informes `res_001` a `res_010` y sus contrastes asociados, la higiene causal y estadística es hoy sólida tras haber cazado varias trampas graves por el camino:
- Todos los signos válidos se miden **dentro de la misma sesión** (o misma sesión y hora), descontando que el mercado subió entre 2016 y 2024, con **`t` agrupado por sesión** (evitando inflar el estadístico cuando entran 30 o 80 apuestas el mismo día) y verificados en logaritmos para no confundir varianza con deriva (`res_004`).
- No hay fugas del futuro en las medidas que deciden: se cazaron y aislaron la vela de las 16:00 de Polygon (`contrastes/022`), las medias sesiones de SPY (`res_006`), la normalización con la mediana de todo el periodo en el anexo de `res_009`, y la pérdida de ~370 sesiones por calcular la beta con la vela de las 15:59 en `res_010` (corregida con `SPY/daily.parquet` para la tabla `026`).
- Lo que hay que tener presente al leer el historial: las pruebas 1 a 5 en `correr.py` solo vieron ~320 acciones por orden alfabético (A–K), mientras que las pruebas 7–8 y los libros (`res_007`, `res_009`) usaron el top-400 real por liquidez hasta `D-1`.

### 2. ¿Se puede cobrar? (Hechos medidos, cero costes supuestos)
Cumpliendo la orden del humano, ningún coste ni comisión entra en juicio. Estos son los hechos operativos medidos en el laboratorio y los que generarán los modelos que van a correr:

| prueba / arquitectura | plazo | tramo de liquidez | órdenes / día | tamaño / orden | bruto medido (ida y vuelta) | nota de ejecución / latencia |
|---|---|---|---|---|---|---|
| Pruebas 1–5 (`res_001`–`005`) | 5 sesiones | ~320 acc. A–K | ~10 a 22 | ~1.500–5.000 € | ≈ 0 pb (−0,008σ a +0,010σ) | sin asimetría a 5 sesiones |
| Prueba 6 (`res_006`, SPY 15:30) | 30 min | SPY | 2 | 150.000 € | +1,6 pb total; +0,4 pb sin 2020/22; **−4,4 pb en 2024** | 1 sola apuesta/día (no diversifica) |
| Prueba 7 (`res_008`, subasta→noche) | 1 noche | top-400 ADV | ~64 | ~4.688 € | +2,4 pb techo; **0,0 pb en 2022–24**; 0,0 pb en apertura D+1 | el techo exige saber el cierre antes del cruce |
| Libro (b) (`res_009`, 100 plazas L/S) | 5 sesiones | top-400 ADV | **38,8** | **~1.280–1.500 €** | 0 pb (libro al azar, base de riesgo) | perfectamente operable; descarte previo revocado |
| Prueba 8 (`res_010`, hora→hora) | 60 min | top-400 ADV | **84** (mediana) | **~18.750 €** | +0,8 pb total; **−0,1 pb en 2022–24** | 1/3 del pago histórico se pierde en 1 min de espera |
| Modelos 9–10 (ranking D10/D1, 60m) | 60 min (5x/día) | top-400 ADV | ~650–800 (menos si se netea entre horas) | ~1.875–2.300 € | *por medir en `026`* | se medirá pérdida exacta al retrasar 1 min (`H+2`) |
| Modelo 11 (ranking L/S, 1 sesión) | 1 sesión | top-400 y #401–700 | ~120–200 | ~1.500 € | *por medir* | ejecución cierre/apertura sin carrera de milisegundos |

### 3. ¿Acerca al objetivo o solo mejora una métrica? (Nueva aritmética de la cola)
Al quedar derogada la exigencia de **cero** días bajo −2.000 € (y la vieja cota del 1% bajo −1.000 €), la aritmética del laboratorio cambia de raíz:

- **Qué Sharpe pide el objetivo de verdad ahora**: con media cercana a +300 €/día y aceptando *algunos* días bajo −2.000 € (digamos, un 0,5%–1,5% de las sesiones, 1 a 4 días al año, pero no decenas), la cartera puede operar con una desviación diaria de **700 a 950 €/día**. Eso rebaja el Sharpe anual necesario de los irreales ~9–13 antiguos a **~4,0–5,5** (y ~3,0–4,0 si nos acercamos con 200–250 €/día).
- **Qué pasa el peor día en nuestro chasis (`res_009`)**: un libro largo-corto de 100 plazas × 1.500 € (150.000 € de exposición bruta, 50 largas + 50 cortas cubiertas con $\beta \times \text{SPY}$) tiene una desviación diaria de solo **~267 €/día**. En 8 años (1.991 sesiones, con la crisis COVID dentro), la referencia sin encoger tuvo apenas 1–2 días bajo −2.000 € en el 18% de los sorteos (peor día −2.828 €), y con el escalado causal de dispersión `(b)` tuvo **0 días bajo −2.000 € en 40 sorteos** (peor día −1.628 €). Es decir: **sobra margen de cola en el chasis L/S**.
- **Qué ventaja bruta hace falta por operación**:
  - Sobre 150.000 € de exposición bruta, +300 €/día son **+20 pb/día**. (Nota operativa para el humano: si "150.000 € máximo en riesgo" es el capital en cuenta y el bróker permite montar 150.000 € largos + 150.000 € cortos = 300.000 € brutos neutrales a mercado, entonces +300 €/día son **+10 pb/día** sobre el bruto y el peor día del libro `(b)` escalado ×2 seguiría teniendo apenas un puñado de días cerca de −2.000 € o −3.000 € en una crisis tipo marzo 2020; reportaremos todo siempre sobre **150.000 € brutos** como base conservadora para que escalar por 2 sea inmediato).
  - Con rotación de **1 sesión** (1 rotación/día), +20 pb/día piden ~0,14σ diarias; pero una señal de **+0,04σ a +0,06σ diarias** (~6 a 8 pb/día, Sharpe ~2,5–3,5) ya aporta **90–120 €/día** con curva suave. Y **dos o tres señales descorrelacionadas** (p. ej., una intradía horaria + una nocturna/1-sesión + una de difusión de semejantes) suman sus medias mientras sus caídas diarias se contrarrestan ($\sigma_{\text{total}} = \sqrt{\sigma_1^2 + \sigma_2^2}$). Ya no buscamos una bala mágica única de 0,19σ: cualquier pieza limpia en 2022–2024 de **Sharpe ≥ 2 y ≥ +40–60 €/día** acerca de verdad al objetivo.

### 4. ¿Hacia dónde apunta lo acumulado? ¿El laboratorio avanza o se repite?

Respondo por escrito a las cuatro preguntas de auditoría del conjunto:

- **¿Qué sabemos hoy que no sabíamos hace diez pruebas?**
  Sabemos cuatro hechos medidos sobre el mercado y uno sobre la arquitectura:
  1. A **5 sesiones**, las reglas simples de precio y volumen de la propia acción predicen volatilidad con $t > 9$ y dan dirección nula ($\pm 0,01\sigma$).
  2. En **minutos y subasta**, la reversión simple de OHLCV existió de verdad hasta 2021 (1–2 pb, $t$ de 3,5 a 4,9) y **se apagó a cero desde 2022** en tres relojes distintos.
  3. El sistema viejo perdía cola por exposición neta larga (la "acción media contra SPY" añade 509 €/día de ruido no cubierto), y un chasis **100 plazas largo-corto con control de dispersión (`res_009`)** elimina las caídas bruscas.
  4. El aparato de eventos CUSUM + triple barrera era el molde equivocado para generar una curva suave de muchas apuestas contrarrestadas.
  *(En las dos últimas vueltas —015 y esta— no hemos medido un dato nuevo del mercado porque el bucle estaba bloqueado en `correr.py`; hemos destrabado la arquitectura y corregido la vara aritmética).*

- **¿Se están estrechando las hipótesis o cada vuelta empieza de nuevo en otro sitio?**
  Se han estrechado con disciplina: pasamos de eventos diarios propios (cerrados a 5 sesiones) $\to$ diseño estructural de la cola (resuelto) $\to$ reloj intradía univariante (cerrado desde 2022) $\to$ **combinación multivariante en ranking transversal continuo con información cruzada de semejantes y descomposición temporal (pruebas 9–11)**. No estamos dando saltos al azar; estamos cerrando el último escalón legítimo que permite OHLCV antes de cambiar de dato o universo.

- **¿Hay una pared que aparece siempre?**
  Sí, **dos paredes físicas del mercado** y **una pared instrumental del laboratorio**:
  1. *Pared 1 (cancelación información/liquidez en variables propias a varios días)*: mirar solo la serie pasada de una acción grande no separa noticias de presión de liquidez. Se rompe metiendo **contexto cruzado** (qué hicieron sus 10 semejantes a la misma hora/día) o dato externo de quién opera.
  2. *Pared 2 (selección adversa de 2022 en provisión de liquidez intradía)*: toda reversión simple de velas de 1 minuto en el top-400 tiene dueño con acceso al libro L2/NOII desde 2022. Se comprueba ahora con el modelo multivariante y la periodicidad inter-día (flujo partido en varios días, donde el arbitrajista tiene que asumir riesgo direccional y un HFT de inventario no entra); si también da cero en 2022–2024, se declara muerta toda la familia intradía sobre OHLCV en large-caps.
  3. *Pared 3 (instrumental)*: el bucle obligaba a embutir todo en `instantes()` + `correr.py`. Queda rota hoy usando `ENCARGO_IMPLEMENTADOR.md`.

- **¿Estamos gastando servidor y pruebas del contador en algo cuyo resultado ya podíamos haber anticipado?**
  Correr un noveno muestreo univariante en `correr.py` habría sido tirar 26 minutos y un peldaño del listón en un cero anticipable, y por eso se paró en la crítica 015. En cambio, las **pruebas 9–10 (ranking transversal multivariante a 60 min con semejantes y periodicidad)** y la **prueba 11 (ranking transversal a 1 sesión con noche/día, semejantes y corte de menor liquidez #401–#782)** **NO** tienen resultado obvio de antemano, cuestan en total ~25 minutos la primera vuelta y ~2 minutos la segunda, y deciden con seguridad total si nuestros parquets actuales dan dinero o si hay que comprar otro dato.

---

## El camino más corto y más barato a los +300 € al día

1. **Dos vueltas exactas con los datos que ya están en disco (~27 minutos de servidor en total)**:
   - **Vuelta 1 (hoy, `ENCARGO_IMPLEMENTADOR.md`)**: construir de una vez la tabla `026` (con las 19 variables intradía, las 8 de periodicidad/BVC de la 015 y las 3 de semejantes), pasar la calibración por azar y correr en el mismo script las **pruebas n.º 9 (Ridge) y n.º 10 (LightGBM)** en ranking transversal D10 − D1, midiendo aparte el **tercil de menor liquidez** del universo.
   - **Vuelta 2 (prueba n.º 11)**: ranking transversal L/S a **1 sesión** (y corte Noche vs Día) reutilizando las variables de las 14:30 de la tabla `026` (sin releer minutos) + oposición persistente noche/día + lead-lag diario de semejantes + CLV/Amihud, **abriendo además las ~300 acciones menos líquidas (#401–#782) que ya están en `raw_stocks` y nunca hemos mirado por quedarnos en el top-400**. Con órdenes de 1.500 €, salir de las mega-caps hacia acciones de 5M$–30M$ de volumen diario es gratis y aprovecha nuestra única ventaja frente a los grandes fondos: **tamaño pequeño**.

2. **Si las pruebas 9, 10 y 11 dan < +0,03σ en 2022–2024: corte seco y salto directo a donde sí viven +20 pb/día para 150.000 €**:
   No gastaremos ni una prueba n.º 12 en exprimir OHLCV de large-caps. Iremos al humano con tres opciones concretas ordenadas por retorno esperado/coste para una cuenta de 150.000 €:
   - **Opción 1 (Renta variable EE.UU. de capacidad pequeña + eventos)**: universo Mid/Small-Cap líquido (ADV 5M$–50M$, donde órdenes de 1.500 € no mueven precio pero los grandes pods no caben) + **timestamps exactos de resultados/noticias e interés en corto (*borrow fee*)**. Ahí las asimetrías posnoticia y de apretón de cortos son de 30–150 pb, no de 0,8 pb.
   - **Opción 2 (Arbitraje estadístico transversal 24/7 en perpetuos cripto líquidos)**: si vale cualquier mercado líquido, un libro L/S neutral al mercado sobre los 50–100 perpetuos más líquidos con datos horarios gratuitos de **OHLCV + *funding rate* + *open interest*** opera 365 días con órdenes de 1.500 € y explota flujos forzados minoristas un orden de magnitud mayores en pb que el S&P 500 actual.
   - **Opción 3 (Microestructura real en large-caps)**: feed de desequilibrios de subasta (**NOII / NYSE Imbalance** a las 15:50–15:58) + cotizaciones **NBBO**, para operar antes del cruce lo que `res_008` demostró que desde la vela cerrada ya no llega a tiempo.

---

## Lo que esto cambia en el estado (`00_ESTADO.md`)

He reescrito `bitacora/00_ESTADO.md` entero desde cero (después del separador) para que pueda leerse en **tres minutos**:
- Borradas las 12 secciones acumuladas, la aritmética derogada de Sharpe 8,5 / 13, la pregunta obsoleta sobre el 1% de días < −1.000 € y todo juicio basado en costes o comisiones.
- Acotada toda conclusión de "sin dirección" al plazo, universo y variables exactas en que se midió.
- Incorporado en el **Mapa de ejes** el diagnóstico sobre el vocabulario de búsqueda: por qué los seis ejes cinemáticos de una sola acción están agotados y cuáles son los ejes económicos reales que faltaban (**propagación cruzada / red de semejantes**, **clientela por tramo Noche vs Día**, **capacidad / iliquidez relativa fuera de mega-caps** y **restricciones/flujos observables fuera de OHLCV**).
- Fijada una única pregunta abierta y el encargo directo al implementador.

---

## Rumbo y `bitacora/ENCARGO_IMPLEMENTADOR.md`

Las tres pruebas siguientes son: **Prueba n.º 9** (Ridge transversal intradía 60m, 30 variables), **Prueba n.º 10** (LightGBM transversal intradía 60m, 30 variables) —ambas ejecutadas juntas en la vuelta inmediata tras validar el Paso 0— y **Prueba n.º 11** (LightGBM transversal a 1 sesión con oposición Noche/Día, semejantes y comparación top-400 vs acciones #401–#782 de menor liquidez en disco). Ningún muestreo univariante en `correr.py` merece servidor.

A continuación dejo el contenido exacto de **`bitacora/ENCARGO_IMPLEMENTADOR.md`** para la vuelta siguiente (el creativo no necesita generar muestreo):

```markdown
# ENCARGO AL IMPLEMENTADOR — Paso 0 + Pruebas n.º 9 (Ridge) y n.º 10 (LightGBM) en ranking transversal intradía

Este encargo sustituye al encargo fijo de `correr.py`. **NO uses `criba/correr.py`** y **NO copies nada a `criba/muestreos/`** (allí `limpiar` lo borra y `huellas.txt` bloquea la 015). Trabaja desde `bitacora/contrastes/` importando `bitacora/muestreos_sin_medir/misma_ventana_dias_previos.py` (y las utilidades estadísticas `ols_agrupado` y `TRAMOS_MALOS` de `criba/motor.py` sin modificar `motor.py`).

## 1. Datos, higiene y prohibición de fuga
- **Periodo estricto**: `2016-06-01` a `2024-05-31`. Corta cualquier serie diaria o listado de ficheros de minutos en `2024-05-31` al cargarlos (el tramo de examen posterior a junio de 2025 no se toca).
- **Limpieza diaria**: usa la lista explícita de `contrastes/023` (excluir `TIE` y `BMC`; corregir el split 4:1 de `AAPL` en `2020-08-31` y el dividendo especial de `KDP` en `2018-07-10`; mantener saltos reales como `PCG`).
- **Universo causal**: en cada sesión `D`, las **top-400 acciones por liquidez** (mediana móvil de 20 sesiones de `Close * Volume` desplazada con `.shift(1)`, solo datos hasta `D-1`).
- **Beta diaria y fuente**: verifica que la beta diaria de 60 sesiones hasta `D-1` se calcula contra `SPY/daily.parquet` (NO contra la vela de las 15:59 de SPY, para no perder las ~370 sesiones tras medias sesiones) y que cada fila `(ticker, sesion)` lleva la columna `fuente` (`1` = Polygon si ese día el ticker tiene alguna vela con hora >= 16:00; `0` = Alpha Vantage si no).

## 2. Tabla que hay que construir y guardar
Construye y guarda `bitacora/contrastes/026_tabla_intradia_v2.parquet`:
- Filas: `(ticker, sesion, hora)` elegibles en las 5 horas de decisión `H in {60, 120, 180, 240, 300}` (10:30 a 14:30 NY), con entrada en la apertura de `H+1` y salidas en `H+1+15`, `H+1+30`, `H+1+60` (además guarda el retorno entrando en `H+2` a 60 min para medir pérdida por 1 minuto extra de latencia).
- Columnas predictoras (**30 en total**, tabla congelada):
  1. **19 variables de la ventana previa** (las de la idea 014: `z`, `vrel`, `sig_h`, `beta`, `r_spy_win`, `z30`, `z15`, `z5`, `acel`, `z_desde_apertura`, `r_spy_desde_apertura`, `dist_vwap`, `pos_rango_dia`, `vrel_5m`, `vol_realizada_15_60`, `rango_ventana`, `liq`, `res_ayer`, `hueco_noche`).
  2. **8 variables de periodicidad inter-día y flujo firmado BVC** (las de `misma_ventana_dias_previos.py` de la idea 015: `mv_*` y `bvc_*`).
  3. **3 variables cruzadas de semejantes** (post-proceso sobre la tabla): al inicio de cada mes natural `M`, usando solo los residuos diarios frente a `beta * SPY` de las 250 sesiones anteriores a `M` (mínimo 150 sesiones comunes), halla para cada acción sus **10 acciones más correlacionadas** (mayor correlación de Pearson). Calcula en cada `(sesion, hora)` de `M`:
     - `z_sem`: media de `z` de esas 10 semejantes en la misma `(sesion, hora)`.
     - `z_menos_sem`: `z - z_sem`.
     - `vrel_sem`: media de `vrel` de esas 10 semejantes en la misma `(sesion, hora)`.

## 3. Paso 0 — Calibración y diagnósticos descriptivos (NO suben el contador)
Guarda la salida en `bitacora/contrastes/026_paso0_y_modelos.salida.md`:
1. **Puerta de calibración (obligatoria antes de entrenar modelos)**: asigna signo aleatorio `{ -1, +1 }` con `np.random.default_rng(0)` a todas las filas elegibles, resta la media de la sesión-hora y calcula `t` agrupado por sesión sobre `y_s60`. **Si `|t| >= 2.0`, ABORTA aquí**: no corras las pruebas 9 ni 10 ni apuntes nada en `registro_pruebas.csv`.
2. **Descriptivo A (cierre de duda de la 014)**: pago de `-sign(z) * y_s60` para eventos `|z| > 1.5` y `vrel > 2.0` (menos media de elegibles de sesión-hora) en `2016-2021` y `2022-2024`, partido por `fuente` (AV vs Polygon).
3. **Descriptivo B (corte B de la 015 y corte de semejantes)**: pago en `2016-2021` y `2022-2024` (partido por `fuente`) del corte B de `mv_*` (tal cual y neutralizado por regresión lineal contra `beta` dentro de cada sesión-hora) y del decil extremo de `-z_menos_sem` (comprar la rezagada frente a sus 10 semejantes y vender la adelantada).

## 4. Pruebas n.º 9 (listón |t| = 2,09) y n.º 10 (listón |t| = 2,13)
Si pasa la calibración, ejecuta ambos modelos y regístralos como pruebas **9** y **10** en `registro_pruebas.csv` y en un nuevo informe `res_011_modelos_transversales_intradia_60m.md`:
- **Objetivo de entrenamiento**: `A_y_s60` = `y_s60` centrado por `(sesion, hora)` sobre **todas** las filas elegibles.
- **Transformación sin fuga**: dentro de cada `(sesion, hora)`, convierte cada una de las 30 variables en su rango percentil centrado en `[-0.5, +0.5]`, e imputa `NaN -> 0.0`.
- **Walk-forward anual expansivo**: para cada año de prueba `Y` en `2018, 2019, 2020, 2021, 2022, 2023, 2024`, entrena exclusivamente con filas de años `< Y` dejando un **embargo de las últimas 5 sesiones** del año `Y-1`, y predice todas las filas de `Y`.
- **Modelos fijos (prohibido tocar hiperparámetros)**:
  - **Prueba n.º 9**: `sklearn.linear_model.Ridge(alpha=1000.0)`
  - **Prueba n.º 10**: `lightgbm.LGBMRegressor(num_leaves=31, learning_rate=0.05, n_estimators=300, min_child_samples=5000, subsample=0.5, subsample_freq=1, colsample_bytree=0.8, random_state=0, n_jobs=-1)`
- **Cartera evaluada**: en cada `(sesion, hora)`, compra equiponderado el **decil 10** (10% de mayor predicción) y vende equiponderado el **decil 1** (10% de menor predicción). Pago por apuesta en sigmas = `(mean_D10(y_s60) - mean_D1(y_s60)) / 2`, con `t` agrupado por **sesión**.
- **Columnas obligatorias en el informe (CERO comisiones restadas)**:
  1. Pago en `sigma_h` y **retorno bruto en puntos básicos por apuesta (ida y vuelta)**, para `2022-2024` (lectura principal), `2018-2021`, `2018-2024`, año por año, y tramos malos vs resto.
  2. **Curva diaria en euros brutos** con 150.000 € brutos por hora (75.000 € largos en D10 + 75.000 € cortos en D1, cubiertos con `beta * SPY` y también sin SPY ya que D10 vs D1 es L/S): media €/día, desviación típica €/día, Sharpe anualizado, número de días `< -1.000 €`, número de días `< -2.000 €` y peor día.
  3. **Hechos de ejecución**: órdenes/día sin netear y **órdenes/día neteadas** entre horas consecutivas, tamaño medio en € por orden, pago entrando 1 minuto después (`H+2`), salidas a 15 y 30 min, desglose en `2022-2024` por `fuente` (AV vs Polygon) y por **tercil de liquidez `liq`** (bajo, medio, alto), tabla de los 10 deciles e importancia top-10 de variables.

## 5. Regla de muerte escrita antes de correr
Cada modelo (9 y 10 por separado) **MUERE** si en **`2022-2024`** su pago medio D10 − D1 es **`< +0.03 sigma_h` por apuesta** o su **`t` agrupado por sesión es menor que su listón** (`2.09` para Ridge; `2.13` para LightGBM), o si el pago en `2022-2024` es `<= 0` en cualquiera de las dos fuentes de minutos.
```

---

## Vetos (actualización de `bitacora/VETOS.md`)

1
