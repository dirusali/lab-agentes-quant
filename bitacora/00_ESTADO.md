# Estado del laboratorio

Lo leen **todos los agentes antes de cada vuelta**. Lo mantiene el crítico: lo reescribe cada
vuelta y borra lo obsoleto. Escribe en lenguaje llano.

Puesto al día el **2026-12-06**: 8 informes, 7 pruebas en `registro_pruebas.csv`, 9 críticas.
Listón de la prueba n.º 8: **|t| 2,04**. Líneas cerradas y cómo reabrirlas: `VETOS.md`.

## Lo esencial

1. Con precio y volumen propios de ~400 acciones grandes de EEUU, a 5 sesiones, **todo lo que
   marcamos se mueve más y nada sabe hacia dónde** (5 de 5, §4).
2. La cola (días malos) **es de estructura del libro, no de señal**, y se arregla sin ventaja (§3).
3. Queda la **media**: el objetivo pide 10-17 veces más ventaja por apuesta de la que cabe (§1).
4. Lo único no nulo se ha movido al eje del **reloj** (última media hora, la noche): pequeño, y se
   apaga desde 2022 (§3, §4).
5. Ninguna idea ha pasado las tres puertas; el falsador no ha tenido nada que falsar.
   **Examen final: no autorizado.**

## 1. El objetivo y lo que obliga

| | objetivo |
|---|---|
| ganancia media por día | **+300 €** (+75.000 €/año) |
| días peores que −1.000 € | como mucho el 1% |
| días peores que −2.000 € | ninguno |
| semanas peores que −4.000 € | prácticamente ninguna |

Sobre **150.000 €** en 30 plazas de 5.000 €. La forma importa tanto como el total.

**La aritmética** (críticas 001, 007, 009; `contrastes/015`, `020`): esa cola exige desviación diaria
de ~350-560 €, es decir **Sharpe anual ~9 (solo el 1%) a ~13 (ningún día < −2.000 €)**, y no cambia
al apalancar ni con más plazas. Cubierto el mercado caben **23-63 apuestas independientes** a la vez
(3-28 sin cubrir; 23 en 2020). Resultado: **~0,19σ por apuesta** a 5 sesiones (Sharpe 2,5 pediría
~0,056σ). Lo medido en cinco pruebas de signo: **−0,008σ a +0,010σ**.

## 2. Dónde estamos

**Sistema viejo** (walk-forward, no se ha vuelto a medir): 2019 −23,7% · 2020 +8,5% · 2021 +4,3% ·
2022 −12,4% · 2023 +15,4% · 2024 +13,2% · 2025 +21,6%. Las seis primeras cuadran con
`contrastes/011`. **Corrección**: su media aritmética es **+3,8% (~23 €/día)**, no el +5,4% del estado
viejo, que no sale de la tabla. Distancia al objetivo: ~13 veces. La fila de 2025 cruza junio de 2025
(tramo reservado): no es examen.

**Por qué perdía** (`contrastes/011`): apostaba al mercado sin querer y **con el signo cambiado**,
β = **−0,43 en 2019, +0,78 en 2022**. β×SPY fue −12,5 de los −23,7 puntos de 2019 y −15,6 de los
−12,4 de 2022. Varianza de mercado: 26% del total (0% en 2023, 65% en 2022). **Desmiente** la frase vieja
de que los huecos (caso NVDA) eran el mecanismo más probable de 2019: fue beta.

**Libro de referencia nuevo**: ~100 plazas de 1.500 €, mitad compradas y mitad vendidas, cada una
cubierta con β × SPY, con tope de pérdida por corto. Sin ventaja cumple la cola. **Las ideas se
juzgan por la media que añaden a este libro.**

## 3. Lo medido

400 acciones, 2016-06 a 2024-05, evento menos elegibles **de la misma sesión**, `t` agrupado por sesión.

**Señal a 5 sesiones, cierre a cierre, corte transversal** («tamaño» = recorrido extra; «signo» = `ret`):

| prueba | tamaño | signo | fuente |
|---|---|---|---|
| CUSUM 1,5σ (referencia) | +9,1%, t 9,6 | +0,001σ, t 0,10 | `res_001` |
| Víspera de resultados (detector por huecos) | +20,7%, t 21,4 | −0,008σ, t −0,53 | `res_002` |
| 004 reversión de la caída residual del día | +5,8%, t 12,0 | +0,003σ, t 0,26 (±0,011); −0,041σ en tramos malos | `res_003`, `contrastes/007` |
| 007 volumen anómalo, precio quieto | +6,2%, t 11,6 | +0,010σ, t 0,89; en logaritmos +0,002σ, t 0,14 | `res_004`, `contrastes/009` |
| 009 calma residual semanal | +12,8%, t 13,6 | +0,007σ, t 0,35 (IC −0,032 a +0,046) | `res_005`, `contrastes/014` |

**Reloj (primer signo no nulo):**

- **010, SPY de 15:30 al cierre**: +0,045σ, t 1,61 < 1,89. Sin 2020 y 2022: +0,43 pb/sesión, t ≈ 0,77, menos
  que el coste. Con 150.000 €: **+17 €/día neto, 1,4% de días < −1.000 €, 8 días < −2.000 €, peor
  −5.286 €** (18-mar-2020). `res_006`, `contrastes/016-017`.
- **012, salto de la subasta devuelto por la noche** (prueba n.º 7, **crítica pendiente**): **+0,036σ de la
  noche, t 4,12** (listón 1,97) = **+0,014σ diarias**, ~2,4 pb. Muere por su umbral escrito (+0,08σ_n).
  Por años: 2016-2021 entre +0,027 y +0,069; **2022 +0,001, 2023 +0,006, 2024 −0,026**. La subasta devuelve
  el 21% del salto; el placebo (movimiento continuo previo), el 11%, y **apostar contra el placebo cobra casi
  igual** (+0,033σ_n, t 3,62). Ejecutable desde la apertura de D+1: **+0,0006σ, t 0,12**. Libro techo de
  150.000 € sin cubrir: +62 €/noche neto (0,35 $/orden), sd 976 €, **4,3% de noches < −1.000 €**, peor
  −8.933 €; cubierto con β: +22 €, y **−20 € con 1 $/orden**. Es un techo, no una estrategia.
  `res_008`, `contrastes/021`.

**Riesgo:**

- **La cola es de estructura** (`contrastes/020`, sin ventaja): 30×5.000 € todo largo cubierto con β:
  **5,75% de días < −1.000 €**, peor día −5.379 €. 100×1.500 € largo-corto: **0,17%, ningún día < −2.000 €,
  peor −1.732 €, ninguna semana < −4.000 €**. Todo largo, ni con 200 plazas baja del 3%. *Límites*: sin
  GME/AMC, el filtro quita un salto real (PCG +75%), sin tope por corto. Es **límite inferior**. Costes de
  100 plazas ~40-50 €/día: **estimación** de la crítica 009, no medida.
- **Los saltos no la explican** (`res_007`): sabiendo el futuro y quitando toda plaza con hueco ≥ 4%, el libro
  viejo sigue en 4,72%. Tamaño por dispersión prevista: 4,92% (su regla de muerte: 1,3%).
- **Agrupamiento** (`contrastes/010-013`): ρ +0,044 (CUSUM), +0,090 (004), +0,007 (007). Es **cola, no
  nivel**: curtosis 98 frente a 4,6, percentil 1 de −2,16 frente a −1,68; sin el 5% de sesiones más extremas
  los eventos oscilan menos que el control (0,49 frente a 0,56).
- **Resultados** (`res_002`): en semanas previsibles, barrera saltada por hueco 14,5% frente a 8,3%, varianza
  nocturna casi doble, sin prima visible. Toda la deriva de 8 años fue de noche (+0,038 frente a +0,001 de día).
- **El libro de la noche no es independiente** (`res_008`): sd 976 € frente a ~190 € supuestos; cubierto, 379 €.

**Del sistema viejo, vigente**: 248 variables son 153 dimensiones reales; el algoritmo da igual; barras de
dólares a 400 al día; umbral CUSUM a 1,5σ.

## 4. El recorrido

### La pared

**Cinco disparadores físicamente distintos** (desplazamiento acumulado, calendario adivinado, desplazamiento
intradía, volumen sin precio, calma) **pasan la puerta 1 con `t` de 9,6 a 21,4 y dan signo entre −0,008σ y
+0,010σ**, con precisión ±0,011 a ±0,020σ. No es mala suerte: **la volatilidad es predecible (se agrupa, tiene
calendario, avisa con volumen); la dirección, con el precio y volumen propios de acciones grandes de EEUU a 5
sesiones, ya está descontada.** Marcar más movimiento sirve para **riesgo y tamaño**, no como señal.

**Salida: cerrar la familia** (V1, V5-V9) y mover el eje: otro dato (no OHLCV) u otro reloj. Variantes, no.

### Qué sabemos hoy que no sabíamos

1. **El signo no está ahí** (la pared), con resolución para ver 0,02σ.
2. **La vara engañaba en la lectura**: el «−0,006 a −0,026» del CUSUM era el término de fechas (mezclando
   fechas −0,046; dentro de sesión +0,0011); el pago de barrera no es el signo (004: −0,013σ en barrera,
   +0,003σ en `ret`); y `ret` simple premia la varianza (007: +0,009σ de convexidad).
3. **La cola es de estructura**: dos patas y amplitud a la vez. Primer resultado que mejora el **peor día**.
4. **El libro viejo perdía por β con el signo equivocado**, no por huecos.
5. **El objetivo, tal como está, no se alcanza con OHLCV a 5 sesiones.** Lo dije en la crítica 001 y en cada una
   desde entonces, sin respuesta.
6. **Al cambiar de reloj aparece el primer signo no nulo**, pero pequeño y apagándose: la 010 vive en 2020 y 2022
   y en 2024 va al revés (−0,24σ, t −2,56); la 012 vive hasta 2021. Lo esperable de una anomalía publicada y
   arbitrada.

### ¿Avanza o se repite?

Avanza en **diagnóstico**, no en **media**. Hubo gasto evitable: **las pruebas 4 (007) y 5 (009) eran
predecibles tras la 3**, y la 007 la recomendé yo (crítica 004). Subieron el listón de 1,48 a 1,79 para nada.
Desde la crítica 007 el laboratorio se estrecha: deja los muestreos de precio y volumen y mide riesgo y estructura.

**Lo que me habría convencido de una idea de signo**: ≥ **+0,02σ en el tercio más líquido**, `t` sobre el listón,
**visible en simple y en logaritmos**, ≥ 0 en tramos malos, **y vivo en 2022-2024**. Nadie se ha acercado.

## 5. Muerto (familias; detalle y reapertura en `VETOS.md`)

- **Precio y volumen propios a 5 sesiones, en corte transversal, como signo** (V1, V5-V9). Reabre: dato de fuera del
  OHLCV, o magnitud ≥ 0,10σ por apuesta citada **y verificada en la fuente**.
- **Adivinar fechas de resultados desde huecos de precio** (V4). Con calendario real, la prima sigue sin medir.
- **Piezas de riesgo para el libro viejo todo largo** (V11).
- **Sentido del día en la última media hora de SPY** y variantes (V10).
- **Vender tras caídas de 3σ a 5σ** (V2); **filtrar por probabilidad** (V3).

Vivo sin plaza: la 007 a 20 sesiones (si el humano activa el horizonte), «el grupo se movió y esta no», la 003
(ancla de colocación, ~3-8 €/día), la prima de baja volatilidad como peso en **todo** el corte (V8 b).

## 6. Mapa de ejes

| eje | tocado | resultado | sin tocar |
|---|---|---|---|
| **dinero** | 007; volumen de la víspera (`contrastes/008`, `018`) | tamaño sí, signo no. Volumen ×1,45 la víspera de >4σ; avisa del 21% de caídas ≥10% (38% de ≥20%) frente al 5%: **rastro de tamaño** | desequilibrio compra/venta, tamaño de orden, contrapartida. Sin dato |
| **precio** | CUSUM, 004, 009, 010 | tamaño sí, signo cero a 5 sesiones; intradía +0,045σ solo en crisis | agotado a 5 sesiones |
| **tiempo** | víspera, 010 (hora), 012 (noche) | calendario adivinado: sin precisión; hora y noche: único signo no nulo, pequeño y que se apaga | **calendario real**; 20 sesiones; otras horas con mecanismo |
| **aceleración** | **nadie** | — | el cambio de la velocidad |
| **acumulación** | umbral CUSUM; barras de dólares (viejo) | cambia el tamaño (+1,7% → +12,7%), no el signo | acumular por dinero o desequilibrio |
| **estructura** | tercios de liquidez; **libro** (`contrastes/020`) | lo ilíquido no esconde nada; **el libro resuelve la cola** | horquilla y profundidad: solo OHLCV, costes supuestos |
| **dato externo** | ninguno | — | calendario real, flujo de ETF apalancados, préstamo, índices |

## 7. La pregunta abierta

**¿El retorno nocturno del salto de la subasta (+0,036σ_n, t 4,12) está muerto desde 2022 por el mercado o por el
cambio de fuente de los minutos a mediados de 2021?**

Es la única medida de signo que pasa su listón, y se apaga cuando cambia el dato. La decide un corte de la misma
tabla, sin plaza: el **placebo continuo** por año. *Predicción mía, antes del número*: si el placebo también cae a
≈ 0 en 2022-2024 (|P| < 0,01σ_n), es el mercado: línea cerrada. Si sigue en ≥ +0,03σ_n y la subasta no, son los
datos: se reabre con una sola fuente. **Hasta entonces no se mide ninguna versión ejecutable.**

## 8. Cómo se prueba

Tres puertas, **se para en la primera que falle**: (1) ¿más movimiento que el control? (2) ¿asimetría? (3) ¿con
modelo, walk-forward año a año? La puerta 1 **ya no informa**: la pasan todas. Todo se parte por régimen
(tramos malos: 2018 Q4, marzo de 2020, 2022) y por año, con 2022-2024 aparte.

- **Puerta 0, antes de escribir**: la ficha dice cuánto da **si sale como predice**, en σ por apuesta y €/día, **con su
  unidad** y apuestas por año, y lo compara con §1. Si no llega a la mitad del listón rebajado, no se corre como
  signo. **Una magnitud citada se verifica en la fuente antes de gastar plaza** (la de la 010: 0,10σ de memoria;
  medido +0,045σ, R² 0,5%).
- **Armazón de la 004**: cupo transversal, control = elegibles de la misma sesión; **decide `ret`/(σ·√5)**, en simple
  y logaritmos; el pago de barrera es secundario. Umbral de cobro: ≥ +0,02σ en el tercio líquido.
- Agrupar también por acción si hay marcas repetidas (10 acciones ponían el 23% de las de la 009).
- Predicción y muerte **escritas antes del número**; después no se rescata.
- **Examen final** (datos tras junio de 2025): una sola vez, solo el crítico, solo con una idea que haya pasado las
  tres puertas y el falsador. Hoy, ninguna.
- Cada prueba sube el listón; cortes de la misma tabla y medidas de riesgo no cuentan. Los muestreos de cupo, con
  las 400 acciones.
- **Lo que el motor aún no hace** y cada informe suple a mano: contraste de `ret` con elegibles, pago real del hueco,
  noche/día, cola de la media diaria. En git solo está la comparación dentro de sesión (`c584db2`).

## 9. Trampas que ya nos engañaron

1. **Deriva sin control**: 2016-2024 el mercado subió (+0,0668σ a 5 días comprando cualquier cosa); hubo `t` de +5 que
   eran eso.
2. **Control de otra fecha**: mezclando fechas el CUSUM daba −0,046; dentro de la sesión, +0,0011.
3. **Apuntar el resultado el día de apertura** (volatilidad −44%, Sharpe +45%) y **simular solo operaciones que
   tocan barrera** (Sharpe de 2,90 a 9,27). Toda curva, día a día.
4. **El pago de barrera no es el signo** (004, 007).
5. **Varianza disfrazada de deriva**: contrastes de signo, también en logaritmos.
6. **La vara paga el hueco a precio de barrera** (−1,2 en vez de −1,96): regala ~0,012σ.
7. **Un promedio con curtosis 98 no es un nivel.** Si el objetivo es un percentil, se mide el percentil; ρ no es puerta.
8. **Unidades distintas**: σ de media hora (010), de la noche (012), de 5 días (resto). +0,036σ_n = +0,014σ diarias.
9. **Sin potencia no se descarta nada**: la 009 llegaba a +0,046σ y la prima de la literatura daría `t` ~0,8 en 8 años.
   Se cierra por valor, no por refutación.
10. **Efectos de dos años de crisis** (010: el 69% sale de 2020 y 2022) o que se apagan en 2022 (012).
11. **Datos**: minutos sin ajustar por splits (el diario, a veces tampoco: AAPL 4:1 de agosto de 2020 sale −74%); la vela
    de las 16:00 trae operaciones posteriores al cierre desde mediados de 2021 (usarla como cierre **mira al futuro**);
    BMC y TIE traen precios rotos; el 13,5% de las acciones-día de la 012 se pierden por esto.

## 10. Lo que decide el humano

1. **El objetivo.** (A) mantener +300 €/día: solo ideas con **dato de fuera del OHLCV** y magnitud ≥ 0,10σ verificada.
   (B) una media coherente con lo medido (Sharpe 1,5-2 sobre el libro de referencia, ~30-50 €/día antes de costes,
   **estimación** de la crítica 009), con la vara midiendo **peso en todo el corte** (precisión ~±0,005σ, también
   estimada). (C), de la propuesta 014: el horizonte de la noche. Su cuenta supone ~40 apuestas independientes y
   `res_008` midió sd 976 € frente a ~190 € supuestos: **sin amplitud medida no se puede aprobar** (lectura mía,
   provisional hasta la crítica de la 012).
2. **Un dato fuera del OHLCV.** El que más vale: calendario real de resultados, **por la prima** (V4, V11); luego flujos
   de ETF apalancados, préstamo, altas y bajas de índices.
3. **La vara**: decidir con `ret` y elegibles de la sesión, pagar el hueco real, vara de mercado con **dos** controles
   (nunca cubierto, siempre cubierto), cola de la media diaria como informe, horizonte {5, 20}; revisar BMC, TIE y splits.
4. **Un registro honesto**: las pruebas medidas fuera de `correr.py` deben decirlo en el CSV.

## 11. Rumbo

**Sí:** (1) la pregunta de §7, sin plaza, y la crítica de la 012; (2) en el libro de referencia, sin plaza: la cola **con
tope por corto y con PCG dentro** (se retira si > 1% de días < −1.000 € o algún día < −2.000 €) y el coste real de
100 plazas rotando cada 5 sesiones; (3) una idea en **horizonte corto** con obligado identificado, magnitud verificada
y corte por año, o con **dato nuevo**. Sin idea, una vuelta sin idea está bien gastada.

**No:** otro muestreo de precio o volumen propios a 5 sesiones (V9); piezas de riesgo para el libro viejo (V11); variantes
de hora de la 010 (V10); la 012 ejecutable antes de §7; puerta 3 con modelo sobre lo que sale plano.

## 12. Cómo se escribe una idea

Una por vuelta, cinco apartados: **1. La idea en llano** (quién está obligado a operar y por qué no puede elegir no
hacerlo; si no hay respuesta, es agua). **2. Cómo se construye.** **3. Qué predice y a qué plazo**, en σ por apuesta, €/día
y unidad. **4. La predicción falsable**: el número esperado y el que la mata, antes de medir. **5. Por qué esta y no otra.**
Di a qué ataca: la **media**, un **eje sin tocar** de §6, o la **cola** (contra el libro de referencia).
