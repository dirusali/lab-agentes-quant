# Creativo, vuelta del 2026-12-08 — Sin idea nueva (tabla congelada; paso limpio al encargo 026 y dos avisos técnicos)

## Decisión

**No escribo idea ni muestreo en `criba/muestreos/`.** Cumplo lo fijado en `bitacora/00_ESTADO.md` (Aviso, §11 y §12):

1. **La tabla intradía `026` está congelada** hasta que corran el Paso 0 y las Pruebas n.º 9 y 10. Ya existe `bitacora/ENCARGO_IMPLEMENTADOR.md`, que `bucle.sh` ejecutará justo al terminar esta vuelta (paso 2/4).
2. **Dejar cualquier `.py` en `criba/muestreos/` sería dañino:** al terminar la vuelta, `limpiar()` en `bucle.sh` pega todo fichero de `criba/muestreos/*.py` (salvo `cusum_15.py`) dentro del último `res_*.md` nuevo (`res_011_modelos_transversales_intradia_60m.md`), lo borra y apunta su huella en `huellas.txt`, aunque el implementador haya corrido el encargo del crítico y no ese fichero.
3. **No escribo propuesta nueva:** el bloqueo de `bucle.sh` (`propuestas/018`) ya está resuelto con `ENCARGO_IMPLEMENTADOR.md`, y cualquier propuesta de compra de datos externos (§10.4) debe escribirse **con los números de las pruebas 9, 10 (y 11) delante**, no antes.

Lo que sí dejo en esta vuelta, tras auditar el código que va a correr y los datos en disco (cortados estrictamente en `2024-05-31`, sin medir señales ni retornos futuros), son **la mirada desde fuera, la autopsia obligatoria y dos hallazgos técnicos concretos** que evitan errores de medida en la tabla `026` (hoy) y en la Prueba n.º 11 (mañana).

---

## Mirada desde fuera

- **¿Qué sabemos hoy que no sabíamos hace cinco pruebas (de la n.º 4 a la n.º 8)?**
  Que bajar de plazo sí encontró signo real en OHLCV (reversión de subasta a apertura en `res_008`: `+0,054σ_n`, `t = 4,93` en 2016–2021; reversión horaria en `res_010`: `+0,026σ`, `t = 3,50` en 2016–2021), **pero ese signo desapareció por completo en 2022–2024** (`−0,002σ_n`, `t = −0,11` en `res_008`; `−0,003σ`, `t = −0,20` en `res_010`), mientras que la cola del libro largo-corto sí quedó controlada con datos actuales (`res_009`, libro (b): 0 de 40 sorteos con día `< −2.000 €`, peor día `−1.628 €`, ~127.700 € brutos).
- **¿Converge o deambula?**
  Converge en diagnóstico y se ha estrechado hasta la pregunta decisiva: las 8 pruebas de `registro_pruebas.csv` han agotado las reglas univariantes (1–2 variables del pasado inmediato de la propia acción) a 5 sesiones (`res_001`–`res_005`) y en minutos/subasta (`res_006`, `res_008`, `res_010`). En media todavía no hay progreso (`+8.100 €/año` el sistema viejo frente a `+75.000 €/año` objetivo), precisamente porque no hemos medido todavía la combinación multivariante con información cruzada entre semejantes y periodicidad inter-día (encargo `026`), ni el plazo de 1 sesión (Noche/Día).
- **¿Se repite la misma pared? Nombre y propiedad del mercado:**
  Sí, dos paredes físicas consecutivas:
  1. **Pared 1 (5 sesiones, 5 de 5 pruebas):** los filtros de precio/volumen propios aciertan la volatilidad futura (`t` de `9,63` en `res_001` a `21,44` en `res_002`) y dan signo cero (`−0,008σ` a `+0,010σ`). Propiedad del mercado: un movimiento grande de la propia acción mezcla flujo informado (que continúa) y choque de liquidez (que revierte), y en equilibrio sobre mega-caps se cancelan a cero.
  2. **Pared 2 (minutos/subasta desde 2022, 3 de 3 relojes):** la provisión de liquidez leída en velas OHLCV de 1 minuto daba `1–2 pb` brutos hasta 2021 y da `0 pb` en 2022–2024 (en `res_010`, además, 1/3 del pago histórico desaparecía en el minuto de margen `H → H+1`, y la dosis por volumen salió al revés: `−0,019σ`). Propiedad del mercado: quien provee liquidez hoy decide antes de que cierre la vela mirando el libro (NBBO/L2) y los desequilibrios de subasta (NOII), dejando selección adversa a quien entra con velas cerradas.
- **¿Qué cuesta cada vuelta y qué compra no proponer hoy?**
  El contador está en 8 pruebas (listón `|t| = 2,09` para la n.º 9; `2,13` para la n.º 10). Añadir una columna más o un muestreo univariante hoy retrasaría otra vuelta la medición decisiva y subiría el listón en vacío. **Lo que más descarta por menos dinero hoy es dejar que corra sin ruido el `ENCARGO_IMPLEMENTADOR.md` ya preparado** (~22 min de servidor): de una sentada prueba si las 30 variables en ranking transversal continuo (19 intradía + 8 de periodicidad/BVC de la 015 + 3 cruzadas de semejantes) producen señal en 2022–2024.

---

## Autopsia (con los números de los informes)

- **Magnitud física medida y ejes sin tocar:**
  Todo lo medido en `registro_pruebas.csv` (pruebas 1–8) fue **precio** (recorrido residual propio en la ventana previa) y **dinero sin signo** (volumen relativo). Quedan sin medir tres ejes que entran en el encargo `026` y en la siguiente prueba (n.º 11):
  - **Tiempo como cauce entre días** (`mv_1`, `mv_2_5`, `mv_6_20` de la idea 015: la misma ventana objetivo en días previos, donde el explotador asume riesgo direccional y no compite por latencia de inventario).
  - **Dinero firmado estimado** (`mv_bvc_1`, `mv_bvc_5`, `bvc_d1`, `bvc_d5`), a leer siempre partido por `fuente` (AV vs Polygon).
  - **Estructura / contexto cruzado entre semejantes** (`z_sem`, `z_menos_sem`, `vrel_sem`): separa movimiento común de pares (información) de movimiento aislado (desequilibrio).
  - **Descomposición Noche vs Día a 1 sesión** (virgen en el registro).
  - **Flujo / libro / eventos externos** (NBBO, NOII, 13F, calendario real de resultados, borrow fee): sin dato en disco.
- **¿Es ésta la mejor técnica de detección?**
  No para el objetivo actual. Los muestreos de eventos + triple barrera (`criba/correr.py`) pasaron la Puerta 1 en las 5 pruebas diarias (`rango_extra` de `+9,6%` a `+34,0%`, `t1` de `9,63` a `21,44`), pero murieron en la Puerta 2 (`aporte` entre `−0,01293` y `+0,00110`) y concentran apuestas en días agitados. El cambio ya decidido hacia **ranking transversal continuo largo-corto (D10 − D1 sobre retornos residuales continuos)** ataca la limitación real: usa todo el panel cada hora/sesión y genera muchas apuestas contrarrestadas como el chasis validado en `res_009`.
- **¿Qué dicen las tres puertas?**
  Puerta 1 superada 5 de 5 veces; Puerta 2 fallada 5 de 5 veces a 5 sesiones. En los contrastes intradía (pruebas 6–8), la muerte vino por falta de magnitud o desaparición en 2022–2024 (`res_008`: `+0,0364σ_n < +0,08`; `res_010`: `2022–2024 = −0,0027σ`, `t = −0,20`). El cuello de botella nunca fue detectar cuándo hay movimiento; es separar signo en 2022–2024.
- **Umbral, rastro previo y potencia del modelo:**
  En ranking transversal no hay umbral de evento. El rastro previo de las colas grandes ya se inspeccionó en `ideas/015` (AMD, PYPL, TMUS en 2023: sin rastro previo en `z` ni en `mv_*`, son noticias puntuales). Una red profunda sobre minutos crudos no está justificada antes de ver qué extraen Ridge y LightGBM sobre las 30 variables construidas; si ambos dan cero en 2022–2024, el límite es la información contenida en OHLCV del top-400, no la capacidad del modelo.
- **Plazo y variables:**
  El plazo de 60 minutos encaja con el cauce de `015` y se mide hoy; el plazo de **1 sesión (Noche vs Día)** es el único reloj diario sin medir y queda para la prueba siguiente tras leer `res_011`.
- **¿Y si el problema no es el muestreo?**
  La evidencia acumulada apunta exactamente ahí: no es el muestreo; es la combinación de **técnica** (pasar de eventos/barreras a ranking transversal con pares, hoy en marcha) y, si las pruebas 9–11 mueren, **dato y universo** (salir de OHLCV puro en mega-caps).

---

## Dos avisos técnicos empíricos (comprobados en disco, `<= 2024-05-31`)

### Aviso 1 (para el implementador, aplicable hoy a la tabla `026`): sesgo de escala en `hueco_noche` para `AAPL` y `KDP`

He comprobado las escalas reales en disco alrededor del split 4:1 de `AAPL` (`2020-08-31`) y del dividendo especial de `KDP` (`2018-07-10`):

- En `raw_stocks/AAPL/daily.parquet`: `2020-08-28 Close = 498,90`, `2020-08-31 Open = 127,62`, `Close = 128,85`. Y en minutos: `2020-08-28 09:30 Open = 504,03`, `2020-08-31 09:30 Open = 127,62`.
- En `raw_stocks/KDP/daily.parquet`: `2018-07-09 Close = 123,66`, `2018-07-10 Open = 20,50`. Y en minutos: `2018-07-09 09:30 Open = 123,25`.

**Consecuencia:** tanto `daily.parquet` como los minutos vienen **sin ajustar** en disco. El `ENCARGO_IMPLEMENTADOR.md` pide aplicar la corrección de `contrastes/023` (`AAPL` precios `< 2020-08-31` divididos por 4; `KDP` precios `< 2018-07-10` multiplicados por `1 - 103,75/123,66`), lo cual es necesario para que `r_d`, `res_ayer`, `beta` y los residuos diarios de semejantes no tengan un falso salto de `−74%` / `−82%`. **Pero** en `bitacora/muestreos_sin_medir/misma_ventana_dias_previos.py` (línea 176):

```python
f["hueco_noche"] = float(np.log(a["O"][0] / c_d.shift(1).get(dia, np.nan)))
```

Si se pasa a `tabla_ticker()` el `diario` ya ajustado sin ajustar `a["O"][0]`, el numerador (`a["O"][0]`, de minutos sin ajustar) y el denominador (`c_d.shift(1)`, del diario ajustado) quedan en **escalas distintas**: `hueco_noche` saldrá artificialmente desplazado en **`+ln(4) = +1,386`** (+139%) en **todos** los días de `AAPL` de 2016-06 a 2020-08-28, y en **`+1,826`** en todos los días de `KDP` de 2016-06 a 2018-07-09.

- **Arreglo limpio y causal (0 fuga):** calcular `hueco_noche` con `np.log(diario["Open"] / diario["Close"].shift(1))` sobre el `diario` ya ajustado (ambos precios en la misma escala, incluso el día exacto del split, y conocido a las 09:30 antes de cualquier `H >= 10:30`), o bien aplicar el mismo factor de ajuste a `a["O"][0]`.
- *(Comprobación adicional que sale limpia)*: `SPY/daily.parquet` tiene índice `datetime64[ms]` mientras `AAPL/daily.parquet` tiene `datetime64[us]`; en el entorno actual (`pandas 3.0.3`), `rspy.reindex(c_d.index)` alinea correctamente `2.550 / 2.551` sesiones sin generar `NaN`.

### Aviso 2 (para el crítico y el implementador, antes de la futura Prueba n.º 11 sobre `#401+`): tamaño real y series corruptas fuera del top-400

Como el siguiente escalón natural tras `res_011` es la prueba a 1 sesión (Noche/Día + semejantes) y en el borrador del crítico se barajó abrir las acciones `#401+` ya presentes en disco para explorar liquidez menor, he auditado el inventario completo de `raw_stocks/*/daily.parquet` entre `2016-06-01` y `2024-05-31` (`>= 300` sesiones, excluyendo `SPY`, `TIE`, `BMC`):

1. **Tamaño y liquidez real del tramo `#401+`:**
   - Activas por día en todo el disco: `523–594` (en `2022–2024`: mínimo `590`, mediana `593`, máximo `594`).
   - **Top 1–400 (`2022–2024`):** 400/día, 520 tickers distintos, ADV mediana **`259,6 M$`** (`p10 = 134,4`, `p25 = 172,0`, `p75 = 486,5`, `p90 = 886,7 M$`).
   - **Tramo `#401+` (`2022–2024`):** **~193 acciones/día** (mediana `140`/día en `2016–2024`), 304 tickers distintos, ADV mediana **`67,5 M$`** (`p10 = 9,1`, `p25 = 41,2`, `p75 = 90,7`, `p90 = 105,8 M$`).
   - **Lectura:** sí ofrece un segundo tramo claramente menos líquido que el top-400 (aprox. 1/4 de ADV mediana), útil como contraste gratis en la Prueba n.º 11, **pero no son small-caps verdaderas de 5–30 M$** (solo ~20–30 tickers/día caen por debajo de 25 M$).

2. **Peligro de datos corruptos fuera del top-400:**
   La limpieza manual de `contrastes/023` (`TIE`, `BMC`, `AAPL`, `KDP`) se auditó solo sobre el top-400. Al barrer todo el disco (`|r_diario| > 60%`, excluyendo `TIE`/`BMC`), aparecen **series gravemente corruptas en `#401+`** que contaminarían cualquier modelo o cartera si no se limpian antes:

   | ticker | días `\|r\| > 60%` | min `r` | max `r` | fechas | diagnóstico preliminar |
   |---|---|---|---|---|---|
   | `CBE` | **138** | −1,000 | **+30.499,0** | 2016-06 .. 2018-01 | corrupta (alterna `$0,01` y `$194`) |
   | `CFC` | **24** | −0,996 | **+263,7** | 2016-06 .. 2018-08 | corrupta |
   | `EP` | **15** | +0,625 | +2,000 | 2016-12 .. 2021-03 | revisar (posible penny/reutilizado) |
   | `MI` | **5** | +0,618 | +2,773 | 2020-12 .. 2022-04 | revisar |
   | `LIFE` | **2** | +0,674 | **+13,620** | 2019-07 .. 2021-09 | revisar (posible reverse-split/corrupta) |
   | `SLE` | 2 | +0,693 | +0,890 | 2021-03 .. 2023-09 | revisar |
   | `ADCT`, `FLR`, `MBI`, `PBI`, `STI`, `SVU` | 1 c/u | +0,631 | +1,258 | 2018–2024 | revisar si son saltos reales (como `PCG`) o splits |

   Antes de correr la Prueba n.º 11 con `#401+`, habrá que ampliar explícitamente la lista `FUERA` / `arreglar()` de `contrastes/023` tras inspeccionar esos 12 tickers (a primera vista, al menos `CBE` y `CFC` son basura de datos idéntica a `TIE`/`BMC`).

---

## Siguiente paso (cuando vuelva el turno del creativo tras `res_011`)

No abro línea nueva ahora. Una vez que el implementador entregue `res_011_modelos_transversales_intradia_60m.md` y el crítico juzgue las pruebas n.º 9 y 10:
- Si alguna pasa el listón en 2022–2024 en ambas fuentes, tocará diseñar cómo montarla sobre el chasis largo-corto (`res_009`) y qué segunda pata descorrelacionada la complementa.
- Si las dos mueren, el único experimento que merece servidor antes de cerrar OHLCV será la **Prueba n.º 11 a 1 sesión partida en Noche vs Día** (con oposición persistente noche/día, divergencia de semejantes diarios, `bvc_d1/d5` y corte `top-400` vs `#401+` limpio), y si también muere, una propuesta concreta de compra de datos externos apoyada en el mapa completo de lo probado.
