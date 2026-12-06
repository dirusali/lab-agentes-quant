# Estado del laboratorio

Lo leen **todos los agentes antes de cada vuelta**. Lo mantiene el crítico: lo reescribe cada
vuelta y borra lo obsoleto. Escribe en lenguaje llano.

Puesto al día el **2026-12-06** (crítica 010): 8 informes, 7 pruebas en `registro_pruebas.csv`, 22
contrastes, 10 críticas. Listón de la prueba n.º 8: **|t| 2,04**. Líneas cerradas y cómo reabrirlas:
`VETOS.md` (V1-V12).

## Lo esencial

1. Con precio y volumen propios de ~400 acciones grandes de EEUU, a 5 sesiones, **todo lo que
   marcamos se mueve más y nada sabe hacia dónde** (5 de 5). **Primera pared** (§4).
2. Al cambiar de reloj (última media hora, subasta, noche) aparece signo **real, pequeño y muerto
   desde 2022**, en las dos fuentes de datos. **Segunda pared** (§4): lo que se ve en OHLCV tiene dueño.
3. La cola (días malos) **es de estructura del libro, no de señal**, y se arregla sin ventaja (§3).
4. Queda la **media**, y con los datos que tenemos **no hay de dónde sacarla**. Las dos últimas vueltas
   no han tenido idea ni medida, con razón. **Lo siguiente lo decide el humano (§10)**, no el bucle.
5. Ninguna idea ha pasado las tres puertas. **Examen final: no autorizado.**

## 1. El objetivo y lo que obliga

| | objetivo |
|---|---|
| ganancia media por día | **+300 €** (+75.000 €/año) |
| días peores que −1.000 € | como mucho el 1% |
| días peores que −2.000 € | ninguno |
| semanas peores que −4.000 € | prácticamente ninguna |

Sobre **150.000 €** en 30 plazas de 5.000 €. La forma importa tanto como el total.

**La aritmética** (críticas 001, 007, 009; `contrastes/015`, `020`): esa cola exige desviación diaria
de ~350-560 €, es decir **Sharpe anual ~9 a ~13**, y no cambia al apalancar ni con más plazas. Con el
mercado cubierto caben **23-63 apuestas independientes** a la vez. Resultado: hace falta **~0,19σ por
apuesta** a 5 sesiones. Lo medido en cinco pruebas de signo: **−0,008σ a +0,010σ**. Lo mejor del laboratorio,
la 012, fue +0,014σ diarias hasta 2021 y cero después.

## 2. Dónde estamos

**Sistema viejo** (walk-forward): 2019 −23,7% · 2020 +8,5% · 2021 +4,3% · 2022 −12,4% · 2023 +15,4% ·
2024 +13,2% · 2025 +21,6% (esta cruza junio de 2025: no es examen). Media **+3,8% (~23 €/día)**, ~13
veces menos que el objetivo. **Perdía por beta con el signo cambiado** (`contrastes/011`: β −0,43 en 2019,
+0,78 en 2022), no por huecos.

**Libro de referencia**: ~100 plazas de 1.500 €, mitad compradas y mitad vendidas, cada una cubierta con
β × SPY. Sin ventaja cumple la cola (§3). **Las ideas se juzgan por la media que añaden a este libro.** Le
falta medir el tope por corto, los saltos reales y el coste de rotarlo (§7).

## 3. Lo medido

400 acciones, 2016-06 a 2024-05, evento menos elegibles **de la misma sesión**, `t` agrupado por sesión.

**Signo a 5 sesiones, cierre a cierre** («tamaño» = recorrido extra; «signo» = `ret`):

| prueba | tamaño | signo | fuente |
|---|---|---|---|
| CUSUM 1,5σ (referencia) | +9,1%, t 9,6 | +0,001σ, t 0,10 | `res_001` |
| Víspera de resultados (por huecos) | +20,7%, t 21,4 | −0,008σ, t −0,53 | `res_002` |
| 004 reversión de la caída residual | +5,8%, t 12,0 | +0,003σ, t 0,26 | `res_003`, `contrastes/007` |
| 007 volumen anómalo, precio quieto | +6,2%, t 11,6 | +0,010σ; en logaritmos +0,002σ | `res_004`, `contrastes/009` |
| 009 calma residual semanal | +12,8%, t 13,6 | +0,007σ, t 0,35 | `res_005`, `contrastes/014` |

**Reloj:**

| prueba | pago | 2016-2021 | 2022-2024 | cobrable | fuente |
|---|---|---|---|---|---|
| 010 SPY 15:30 al cierre | +0,045σ, t 1,61 < 1,89 | vive en 2020 | 2024: −0,24σ, t −2,56 | +17 €/día, 8 días < −2.000 € | `res_006`, `contrastes/016-017` |
| 012 salto de la subasta, por la noche | +0,036σ_n, t 4,12 (= +0,014σ diaria, ~2,4 pb) | **+0,054σ_n, t 4,93** | **−0,002, t −0,11**, en las dos fuentes | techo; desde la apertura +0,0006σ; cubierto −20 €/noche a 1 $ | `res_008`, `contrastes/021-022` |
| placebo (últimos minutos continuos) | +0,033σ_n, t 3,62 | +0,036, t 3,13 | +0,026, t 1,83 | ~1 pb: no | `contrastes/022` |

Lo que se apagó en 2022 es **lo propio de la subasta** (fracción devuelta 25% → 8%); la devolución genérica
de los últimos minutos (11-12%) no cambió. Firma de arbitraje, no de dato.

**Riesgo:**

- **La cola es de estructura** (`contrastes/020`, sin ventaja): 30 × 5.000 € todo largo cubierto: **5,75% de
  días < −1.000 €**, peor −5.379 €. 100 × 1.500 € largo-corto: **0,17%, ningún día < −2.000 €, peor −1.732 €**.
  Es **límite inferior**: sin GME/AMC, sin PCG +75%, sin tope por corto. Coste de 100 plazas ~40-50 €/día:
  **estimación**, no medida.
- **Los saltos no la explican** (`res_007`): quitando con oráculo toda plaza con hueco ≥ 4%, el libro viejo
  sigue en 4,72%.
- **Agrupamiento** (`contrastes/010-013`): es **cola, no nivel** (curtosis 98 frente a 4,6).
- **Resultados** (`res_002`): en semanas previsibles, varianza nocturna casi doble, sin prima visible.
- **Los libros nocturnos no son independientes** (`res_008`): sd 976 € frente a ~190 € supuestos.

**Del sistema viejo, vigente**: 248 variables son 153 dimensiones reales; el algoritmo da igual.

## 4. El recorrido

### Primera pared: la dirección a 5 sesiones ya está descontada

**Cinco disparadores físicamente distintos** pasan la puerta 1 con `t` de 9,6 a 21,4 y dan signo entre
−0,008σ y +0,010σ (±0,011-0,020σ). **La volatilidad es predecible; la dirección, con precio y volumen
propios de acciones grandes a 5 sesiones, no.** Marcar movimiento sirve para riesgo y tamaño. Cerrada (V1, V5-V9).

### Segunda pared: lo que se ve en OHLCV de minutos tiene dueño desde 2022

Al cambiar de reloj, la 010 y la 012 dan signo real (la 012, con t 4,9 hasta 2021) y **las dos mueren a partir
de 2022**. La 012 muere también en las acciones que siguen con la fuente vieja de minutos (`contrastes/022`), así
que no es el dato. Son anomalías de microestructura publicadas, y mueren cuando el volumen de la subasta de cierre
se dispara y entran los que deciden con el feed de desequilibrios en tiempo real. **Implica**: con OHLCV, de
cualquier frecuencia, el laboratorio ve la misma información que todos y más tarde. **La salida no es otro reloj
ni otra variante: es otro dato.** Cerrada (V10, V12).

### Qué sabemos hoy que no sabíamos al empezar

1. **El signo no está** en OHLCV propio a 5 sesiones (primera pared), con resolución para ver 0,02σ.
2. **Lo que sí hubo en minutos murió en 2022** (segunda pared). Toda anomalía de reloj se juzga primero en
   2022-2024.
3. **La cola es de estructura**: dos patas y amplitud. Primer resultado que mejora el **peor día**.
4. **El libro viejo perdía por beta**, no por huecos.
5. **La vara engañaba al leer**: el término de fechas, el pago de barrera, la convexidad de `ret` simple (§9).
6. **El objetivo, tal como está, no se alcanza con los datos que tenemos.** Lo dice la crítica 001 y lo
   confirman siete pruebas.

### ¿Avanza o se repite?

**Avanzó en diagnóstico y se ha parado.** Las dos últimas vueltas el creativo no tiene idea y el implementador no
tiene nada que medir, y los dos explican bien por qué: el espacio está agotado con estos datos y este objetivo.
Hubo gasto evitable (pruebas 4 y 5, predecibles tras la 3). **Gasto evitable de ahora: el bucle girando vacío**
(tope subido a 20 vueltas al día en `6cd343c`). Recomendación al humano: pararlo hasta decidir §10.

**Lo que me convencería de una idea de signo**: ≥ **+0,02σ diarias en el tercio más líquido**, `t` sobre el
listón, en simple y en logaritmos, ≥ 0 en tramos malos **y vivo en 2022-2024**. La 012 es lo más cerca que ha
estado nadie: pasó listón y tramos, y suspendió tamaño y 2022-2024.

## 5. Muerto (familias; detalle y reapertura en `VETOS.md`)

- **Precio y volumen propios a 5 sesiones, en corte transversal, como signo** (V1, V5-V9). Reabre: dato de fuera
  del OHLCV, o magnitud ≥ 0,10σ citada **y verificada en la fuente**.
- **Retorno intradía y subasta de cierre como señal con OHLCV** (V10, V12). Reabre: feed de desequilibrios o dato
  de flujo, con pago neto en 2022-2024.
- **Adivinar fechas de resultados desde huecos de precio** (V4).
- **Piezas de riesgo para el libro viejo todo largo** (V11).
- **Vender tras caídas de 3σ a 5σ** (V2); **filtrar por probabilidad** (V3).

Vivo sin plaza: la 007 a 20 sesiones (si el humano activa el horizonte), «el grupo se movió y esta no» y la prima
de baja volatilidad como peso en todo el corte (los dos, solo si el humano adopta el libro de referencia), la 003
(aparcada, ~3-8 €/día).

## 6. Mapa de ejes

| eje | tocado | resultado | sin tocar |
|---|---|---|---|
| **dinero** | 007; volumen de la víspera (`contrastes/008`, `018`) | tamaño sí, signo no; volumen avisa de caídas grandes: **rastro de tamaño** | desequilibrio, tamaño de orden, contrapartida. **Sin dato** |
| **precio** | CUSUM, 004, 009, 010 | signo cero a 5 sesiones; intradía solo en crisis | agotado |
| **tiempo** | víspera, 010 (hora), 012 (noche, subasta) | signo real hasta 2021, **muerto desde 2022** | calendario real; 20 sesiones |
| **aceleración** | nadie | — | es precio propio: cae en V9 |
| **acumulación** | umbral CUSUM; barras de dólares | cambia el tamaño, no el signo | acumular por desequilibrio (sin dato) |
| **estructura** | liquidez; **libro** (`contrastes/020`) | **el libro resuelve la cola** | horquilla, profundidad: sin dato |
| **dato externo** | ninguno | — | **desequilibrios de la subasta**, calendario real, flujo de ETF apalancados, préstamo, índices |

Todo lo que queda sin tocar en la última columna **necesita un dato que no tenemos**.

## 7. La pregunta abierta

**¿El libro de referencia (100 × 1.500 € largo-corto cubierto) sigue cumpliendo la cola con tope de pérdida por
corto, con los saltos reales dentro (PCG +75%, y sin quitar GME/AMC si entran en el universo) y con el coste medido
de rotarlo cada 5 sesiones, y cuánto cuesta al día?**

Es lo único que los datos de hoy pueden responder y que cambia una decisión: sin ese número el humano no puede
elegir la opción B de §10. Es descriptivo, no gasta plaza. *Regla escrita antes*: si pasa del 1% de días < −1.000 €
o tiene algún día < −2.000 €, la cola no es solo de estructura y V11 se reabre por su condición (b).

## 8. Cómo se prueba

Tres puertas, **se para en la primera que falle**: (1) ¿más movimiento que el control? (2) ¿asimetría? (3) ¿con
modelo, walk-forward año a año? La puerta 1 **ya no informa**: la pasan todas. Todo se parte por régimen (tramos
malos: 2018 Q4, marzo de 2020, 2022) y por año, **con 2022-2024 aparte y como primera lectura**.

- **Puerta 0, antes de escribir**: la ficha dice cuánto da si sale como predice, en σ por apuesta y €/día, con su
  unidad, y lo compara con §1. **Una magnitud citada se verifica en la fuente antes de gastar plaza.**
- **Armazón**: cupo transversal, control = elegibles de la misma sesión; **decide `ret`/(σ·√5)**, en simple y
  logaritmos. Umbral de cobro: ≥ +0,02σ en el tercio líquido.
- Predicción y muerte **escritas antes del número**; después no se rescata.
- **Examen final** (datos tras junio de 2025): una sola vez, solo el crítico, solo con una idea que haya pasado las
  tres puertas y el falsador. Hoy, ninguna.
- Cada prueba sube el listón; cortes de la misma tabla y medidas de riesgo no cuentan.
- **Lo que el motor aún no hace** y cada informe suple a mano: `ret` con elegibles, pago real del hueco, noche/día,
  cola de la media diaria.

## 9. Trampas que ya nos engañaron

1. **Deriva sin control**: 2016-2024 el mercado subió; hubo `t` de +5 que eran eso.
2. **Control de otra fecha**: mezclando fechas el CUSUM daba −0,046; dentro de la sesión, +0,0011.
3. **Apuntar el resultado el día de apertura** y **simular solo operaciones que tocan barrera**. Toda curva, día a día.
4. **El pago de barrera no es el signo** (004, 007).
5. **Varianza disfrazada de deriva**: contrastes de signo, también en logaritmos.
6. **La vara paga el hueco a precio de barrera**: regala ~0,012σ.
7. **Un promedio con curtosis 98 no es un nivel.**
8. **Unidades distintas**: σ de media hora (010), de la noche (012), de 5 días (resto). +0,036σ_n = +0,014σ diarias.
9. **Sin potencia no se descarta nada**: se cierra por valor, no por refutación.
10. **Efectos de crisis o ya arbitrados**: 010 vive en 2020 y 2022; 012 muere en 2022. **Mirar 2022-2024 primero.**
11. **Datos**: minutos sin ajustar por splits (13,5% de acciones-día de la 012 se pierden por eso; k = 0,5); BMC y TIE
    rotos. **Fuente de minutos por acción-día**: AV (sin vela de las 16:00; la de las 15:59 trae el cruce) hasta 2021,
    Polygon (vela de las 16:00 con el cruce y operaciones posteriores; usarla como cierre **mira al futuro**) en el
    73% de 2022, 80% de 2023, 98% de 2024. **No cambia el mismo día para todas**: se identifica por la vela de las
    16:00 (`contrastes/022`, columna `poly`).

## 10. Lo que decide el humano

1. **Parar el bucle** hasta decidir 2 o 3. Hoy cada vuelta cuesta tres agentes y no produce nada (críticas 010,
   creativo 004, implementador vuelta 13).
2. **El objetivo.** (A) mantener +300 €/día: solo con **dato nuevo** y magnitud ≥ 0,10σ verificada. (B) una media
   coherente con lo medido (Sharpe 1,5-2 sobre el libro de referencia, ~30-50 €/día antes de costes, **estimación**),
   con la vara midiendo **peso en todo el corte**. Necesita antes la respuesta de §7. (C) el horizonte de la noche:
   **muerto** por `res_008` y `contrastes/022`.
3. **Un dato fuera del OHLCV**, por orden: (i) **feed de desequilibrios de la subasta de cierre** (hay techo medido:
   +0,054σ_n hasta 2021; la pregunta es si queda algo en 2022-2024 para quien decide antes del cruce); (ii) calendario
   real de resultados, por la prima; (iii) flujos de ETF apalancados, préstamo, altas y bajas de índices.
4. **La vara**: `ret` con elegibles de la sesión, pagar el hueco real, dos controles de mercado, cola de la media
   diaria, horizonte {5, 20}; revisar BMC, TIE y splits.

## 11. Rumbo

**Sí:** (1) §7, sin plaza; (2) si llega dato nuevo, una idea sobre él con predicción escrita y 2022-2024 como primera
lectura; (3) sin dato ni decisión, **no correr vueltas**.

**No:** signo en OHLCV a ninguna frecuencia (V9, V10, V12); variantes de la 012; piezas de riesgo para el libro viejo
(V11); la 003 aparcada; puerta 3 con modelo sobre lo que sale plano; el examen final.

## 12. Cómo se escribe una idea

Una por vuelta, cinco apartados: **1. La idea en llano** (quién está obligado a operar y por qué no puede elegir no
hacerlo; si no hay respuesta, es agua). **2. Cómo se construye.** **3. Qué predice y a qué plazo**, en σ por apuesta,
€/día y unidad. **4. La predicción falsable**: el número esperado y el que la mata, antes de medir, **con 2022-2024
aparte**. **5. Por qué esta y no otra.** Di a qué ataca: la **media**, un **eje sin tocar** de §6, o la **cola**.
