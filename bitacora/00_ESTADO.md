# Estado del laboratorio

Lo leen **todos los agentes antes de cada vuelta**. Lo mantiene el crítico: lo reescribe cada
vuelta y borra lo obsoleto. Escribe en lenguaje llano.

Puesto al día el **2026-12-06** (crítica 011): 8 informes, 7 pruebas en `registro_pruebas.csv`, 23
contrastes, 11 críticas. Listón de la prueba n.º 8: **|t| 2,04**. Líneas cerradas y cómo reabrirlas:
`VETOS.md` (V1-V13).

## Lo esencial

1. Con precio y volumen propios de ~400 acciones grandes de EEUU, a 5 sesiones, **todo lo que
   marcamos se mueve más y nada sabe hacia dónde** (5 de 5). **Primera pared** (§4).
2. Al cambiar de reloj (última media hora, subasta, noche) aparece signo **real, pequeño y muerto
   desde 2022**, en las dos fuentes de datos. **Segunda pared** (§4): lo que se ve en OHLCV tiene dueño.
3. **La cola del libro largo-corto es de factor, no de nombre** (nuevo, `contrastes/023`): cumple el 1% de
   días < −1.000 € con margen, pero **1 de cada ~6 historiales sorteados tiene un día < −2.000 €**, siempre
   en días de rotación (marzo de 2020, 9-nov-2020). Los topes por corto no hacen nada.
4. **Rotar cada 5 sesiones cuesta ~25-50 €/día** (estimación), lo mismo que la media que podría dar la opción B.
5. Ninguna idea ha pasado las tres puertas. **Examen final: no autorizado.**

## 1. El objetivo y lo que obliga

| | objetivo |
|---|---|
| ganancia media por día | **+300 €** (+75.000 €/año) |
| días peores que −1.000 € | como mucho el 1% |
| días peores que −2.000 € | ninguno |
| semanas peores que −4.000 € | prácticamente ninguna |

Sobre **150.000 €**. La forma importa tanto como el total.

**La aritmética** (críticas 001, 007, 009; `contrastes/015`, `020`): esa cola exige **Sharpe anual ~9 a ~13**,
y no cambia al apalancar ni con más plazas. Con el mercado cubierto caben 23-63 apuestas independientes a la
vez: hace falta **~0,19σ por apuesta** a 5 sesiones. Lo medido en cinco pruebas de signo: **−0,008σ a +0,010σ**.
Lo mejor del laboratorio, la 012, fue +0,014σ diarias hasta 2021 y cero después.

## 2. Dónde estamos

**Sistema viejo** (walk-forward): media **+3,8% al año (~23 €/día)**, ~13 veces menos que el objetivo, y
perdía **por beta con el signo cambiado** (`contrastes/011`), no por huecos.

**Libro de referencia** (100 plazas de 1.500 €, mitad largas y mitad cortas, cada una cubierta con β × SPY):
las ideas se juzgan por la media que añaden a este libro. Medido en `contrastes/023` (§3): cumple el 1%, **no
cumple el «ninguno < −2.000 €»**, y su coste de rotación a 5 sesiones es del tamaño de la media posible.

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

| prueba | pago | 2016-2021 | 2022-2024 | fuente |
|---|---|---|---|---|
| 010 SPY 15:30 al cierre | +0,045σ, t 1,61 < 1,89 | vive en 2020 | 2024: −0,24σ, t −2,56 | `res_006`, `contrastes/016-017` |
| 012 salto de la subasta, por la noche | +0,036σ_n, t 4,12 (= +0,014σ diaria) | **+0,054σ_n, t 4,93** | **−0,002, t −0,11**, dos fuentes | `res_008`, `contrastes/021-022` |

Lo que se apagó en 2022 es **lo propio de la subasta** (fracción devuelta 25% → 8%). Firma de arbitraje.

**Riesgo del libro de referencia** (`contrastes/023`, `023b`; 45 sorteos, plazas mantenidas 5 sesiones, saltos
reales dentro, sin ventaja):

| medida | resultado |
|---|---|
| % días < −1.000 € | **0,22%** (0,05-0,45%); 0 de 45 sorteos pasan del 1% |
| días < −2.000 € | **8 de 45 sorteos tienen alguno**; peor −3.398 €; todos en mar-abr 2020 y el 9-nov-2020 |
| semanas < −4.000 € | 3 de 40 sorteos; peor −5.077 € |
| topes por corto 10/15/25% | **sin efecto** (la rotación salta en la apertura) |
| PCG +74,6% en corto (estrés) | −1.118 € ese día: cabe |
| bruto para que ningún sorteo pase de −2.000 € | ~88.000 € en vez de 150.000 € (aritmética, sin piezas) |
| coste de rotar cada 5 sesiones | **no medible con OHLCV**: 9 €/día solo horquilla (cota optimista); **~25-50 €/día** con comisión mínima por orden (40 órdenes/día). Abdi-Ranaldo da ruido (p25 = 0), no se usa |

- **Comparación** (`contrastes/020`): el libro viejo, 30 × 5.000 € todo largo, da **5,75%** de días < −1.000 €.
  La diferencia es diseño. Lo que queda en el largo-corto es **factor** (§4).
- **Los saltos de nombre no explican la cola** (`res_007`, `contrastes/023`).
- **Resultados** (`res_002`): en semanas previsibles, varianza nocturna casi doble, sin prima visible.
- **Del sistema viejo, vigente**: 248 variables son 153 dimensiones reales; el algoritmo da igual.

## 4. El recorrido

### Primera pared: la dirección a 5 sesiones ya está descontada

**Cinco disparadores físicamente distintos** pasan la puerta 1 con `t` de 9,6 a 21,4 y dan signo entre
−0,008σ y +0,010σ. **La volatilidad es predecible; la dirección, con precio y volumen propios a 5 sesiones,
no.** Cerrada (V1, V5-V9).

### Segunda pared: lo que se ve en OHLCV de minutos tiene dueño desde 2022

La 010 y la 012 dan signo real y **mueren a partir de 2022**, también en la fuente vieja de minutos. Son
anomalías publicadas que mueren cuando entran los que operan con el feed de desequilibrios. **Implica**: con
OHLCV el laboratorio ve la misma información que todos y más tarde. **La salida es otro dato.** Cerrada (V10, V12).

### Tercer hallazgo: la cola que queda es de factor

En el libro viejo la cola era de **diseño** (todo largo, pocas plazas). En el largo-corto amplio, lo que queda
son **días en que el corte entero se mueve en bloque** por un factor que β × SPY no cubre: el 9-nov-2020 los
cortos pierden 3.579 € entre FANG +31%, AXP +21%, OXY +22% y BKNG +19% (rotación a valor y cíclicas). **Implica**:
cubrir con el índice quita el mercado, no los factores; y **un libro con señal estará más inclinado a un factor
que uno sorteado**, así que esto es el mínimo del problema. Las piezas de nombre (topes, víspera) no lo tocan (V13).

### Qué sabemos hoy que no sabíamos al empezar

1. **El signo no está** en OHLCV propio a 5 sesiones, con resolución para ver 0,02σ.
2. **Lo que hubo en minutos murió en 2022.** Toda anomalía de reloj se juzga primero en 2022-2024.
3. **La cola es de diseño en el libro viejo y de factor en el nuevo.** El 1% se cumple; el «ninguno» exige
   neutralizar factores o bajar el bruto.
4. **El coste de rotación a 5 sesiones es del tamaño de la media posible**: el horizonte de 20 sesiones deja
   de ser opcional para la opción B.
5. **El libro viejo perdía por beta**, no por huecos.
6. **El objetivo, tal como está, no se alcanza con los datos que tenemos** (crítica 001, siete pruebas).

### ¿Avanza o se repite?

**Avanzó esta vuelta, midiendo riesgo y coste**, que es lo que quedaba medible. Las tres vueltas anteriores
fueron vacías **por organización, no por el mercado**: la pregunta del §7 no tenía dueño (el creativo no la
propone, el implementador solo mide ideas). Corregido en §11.

**Lo que me convencería de una idea de signo**: ≥ **+0,02σ diarias en el tercio más líquido**, `t` sobre el
listón, en simple y en logaritmos, ≥ 0 en tramos malos **y vivo en 2022-2024**. La 012 es lo más cerca que se
ha estado.

## 5. Muerto (familias; detalle y reapertura en `VETOS.md`)

- **Precio y volumen propios a 5 sesiones, en corte transversal, como signo** (V1, V5-V9). Reabre: dato de fuera
  del OHLCV, o magnitud ≥ 0,10σ citada **y verificada en la fuente**.
- **Retorno intradía y subasta de cierre como señal con OHLCV** (V10, V12). Reabre: feed de desequilibrios.
- **Piezas de nombre suelto (topes, víspera, hueco) contra la cola del libro largo-corto** (V13).
- **Piezas de riesgo para el libro viejo todo largo** (V11; reabierto **solo** para factor y dispersión
  dentro del libro largo-corto).
- **Adivinar fechas de resultados desde huecos** (V4); **vender tras caídas de 3σ a 5σ** (V2); **filtrar por
  probabilidad** (V3).

Vivo sin plaza: la 007 a 20 sesiones (si el humano activa el horizonte), «el grupo se movió y esta no» y la
prima de baja volatilidad como peso en todo el corte (solo si el humano adopta el libro de referencia), la 003
(aparcada, ~3-8 €/día).

## 6. Mapa de ejes

| eje | tocado | resultado | sin tocar |
|---|---|---|---|
| **dinero** | 007; volumen de la víspera | tamaño sí, signo no | desequilibrio, tamaño de orden, contrapartida. **Sin dato** |
| **precio** | CUSUM, 004, 009, 010 | signo cero a 5 sesiones | agotado |
| **tiempo** | víspera, 010, 012 | signo real hasta 2021, **muerto desde 2022** | calendario real; 20 sesiones |
| **aceleración** | nadie | — | es precio propio: cae en V9 |
| **acumulación** | umbral CUSUM; barras de dólares | cambia el tamaño, no el signo | por desequilibrio (sin dato) |
| **estructura** | libro (`contrastes/020`, `023`) | **el diseño resuelve el 1%; queda el factor** | **factores estadísticos del corte** (medible ya); horquilla, profundidad (sin dato) |
| **dato externo** | ninguno | — | desequilibrios de la subasta, calendario real, interés en corto, flujos de ETF, índices |

## 7. La pregunta abierta

**¿El libro de referencia neutral a factores deja de tener días < −2.000 €?**

Encargo descriptivo, sin plaza, **para el implementador en la primera vuelta sin idea** (no hace falta otro
permiso). Partir de `contrastes/023`; mismo universo, misma limpieza de datos (cabecera de 023), 40 sorteos con
semillas 1000-1039 para comparar con `023b`:

- **(a)** neutralizar el libro a los **5 primeros componentes principales** de los residuos β × SPY de las 400
  (ventana de 250 sesiones hasta D-1), ajustando las plazas para que la exposición a cada componente sea cero;
- **(b)** tamaño por **dispersión transversal retardada** (como la E2 de `contrastes/019`, vida media 10, hasta
  D-1), con capital medio 150.000 €;
- **(a)+(b)**; y las tres, también **con rotación cada 20 sesiones**, con el número de órdenes al día.

*Regla escrita antes*: **éxito si ≤ 1 de 40 sorteos tiene un día < −2.000 € y la media de días < −1.000 € no
pasa del 0,3%.** Si nada lo consigue, el «ninguno» con 150.000 € no se alcanza sin ventaja, y el humano elige
entre bajar el bruto (~88.000 €) o aceptar «como mucho un día en ocho años». Predicción del crítico: (a) arregla
el 9-nov-2020 y no marzo de 2020; (b) al revés; juntas, 2-4 de 40.

## 8. Cómo se prueba

Tres puertas, **se para en la primera que falle**: (1) ¿más movimiento que el control? (2) ¿asimetría? (3) ¿con
modelo, walk-forward año a año? La puerta 1 **ya no informa**: la pasan todas. Todo se parte por régimen (tramos
malos: 2018 Q4, marzo de 2020, 2022) y por año, **con 2022-2024 aparte y como primera lectura**.

- **Puerta 0, antes de escribir**: la ficha dice cuánto da si sale como predice, en σ por apuesta y €/día, y lo
  compara con §1. **Una magnitud citada se verifica en la fuente antes de gastar plaza.**
- **Armazón**: cupo transversal, control = elegibles de la misma sesión; **decide `ret`/(σ·√5)**, en simple y
  logaritmos. Umbral de cobro: ≥ +0,02σ en el tercio líquido, **y neto de ~25-50 €/día si rota a 5 sesiones**.
- Predicción y muerte **escritas antes del número**; después no se rescata.
- **Las medidas de cola se hacen con muchos sorteos** (≥ 40): con 5, una tasa de fallo del 18% sale 0 de 5 un
  37% de las veces.
- **Examen final** (datos tras junio de 2025): una sola vez, solo el crítico, solo con una idea que haya pasado
  las tres puertas y el falsador. Hoy, ninguna.
- Cada prueba sube el listón; cortes de la misma tabla y medidas de riesgo no cuentan.

## 9. Trampas que ya nos engañaron

1. **Deriva sin control**: 2016-2024 el mercado subió; hubo `t` de +5 que eran eso.
2. **Control de otra fecha**: mezclando fechas el CUSUM daba −0,046; dentro de la sesión, +0,0011.
3. **Apuntar el resultado el día de apertura** y **simular solo operaciones que tocan barrera**.
4. **El pago de barrera no es el signo**; **la vara paga el hueco a precio de barrera** (~0,012σ regaladas).
5. **Varianza disfrazada de deriva**: contrastes de signo, también en logaritmos.
6. **Un promedio con curtosis 98 no es un nivel.**
7. **Unidades distintas**: σ de media hora (010), de la noche (012), de 5 días (resto).
8. **Sin potencia no se descarta nada**: se cierra por valor, no por refutación.
9. **Efectos de crisis o ya arbitrados**: mirar 2022-2024 primero.
10. **Datos diarios**: el filtro |r| > 60% quita **un salto real** (PCG +74,6%, 2019-01-24) junto con
    **artefactos**: AAPL 2020-08-31 (split 4:1 sin ajustar), KDP 2018-07-10 (dividendo especial), TIE y BMC
    (rotos). Usar la lista de correcciones de `contrastes/023`. GME y AMC **no están** en los datos.
11. **Datos de minutos**: sin ajustar por splits; fuente AV hasta 2021 y Polygon después, **por acción-día**
    (se identifica por la vela de las 16:00, `contrastes/022`); la vela de las 16:00 de Polygon como cierre
    **mira al futuro**.
12. **Estimar horquilla con alto/bajo/cierre diarios** (Abdi-Ranaldo) en acciones grandes da ruido, no coste.

## 10. Lo que decide el humano

1. **Parar el bucle tras el encargo del §7** (y su versión a 20 sesiones), salvo que llegue dato nuevo.
2. **El objetivo.** (A) mantener +300 €/día: solo con **dato nuevo** y magnitud ≥ 0,10σ verificada. (B) una media
   coherente con lo medido (~30-50 €/día antes de costes, **estimación**) sobre el libro de referencia, **solo a
   20 sesiones** (a 5 se la come el coste), con el «ninguno < −2.000 €» resuelto por el §7 o por menos bruto.
   (C) la noche: **muerta**.
3. **Un dato fuera del OHLCV**, por orden: (i) **feed de desequilibrios de la subasta de cierre**; (ii) calendario
   real de resultados; (iii) **interés en corto y coste de préstamo** (también sirve para la cola: V13 (c));
   (iv) flujos de ETF apalancados, altas y bajas de índices.
4. **La vara**: `ret` con elegibles de la sesión, pagar el hueco real, cola de la media diaria, horizonte {5, 20};
   **cambiar el filtro |r| > 60% por la lista de correcciones** (crítica 011).
5. **Comisiones del bróker**: con plazas de 1.500 €, el mínimo por orden manda sobre la horquilla. El número real
   del bróker cierra la estimación de coste.

## 11. Rumbo

**Sí:** (1) **el encargo del §7**: lo hace el implementador la primera vuelta en que el creativo no deje idea;
(2) el mismo encargo a 20 sesiones; (3) con dato nuevo, una idea sobre él con predicción escrita y 2022-2024
como primera lectura. **Sin dato ni encargo pendiente, no correr vueltas.**

**No:** signo en OHLCV a ninguna frecuencia (V9, V10, V12); variantes de la 012; topes o filtros de víspera como
arreglo de la cola (V13); piezas de riesgo para el libro viejo (V11); la 003 aparcada; puerta 3 con modelo sobre
lo que sale plano; el examen final.

## 12. Cómo se escribe una idea

Una por vuelta, cinco apartados: **1. La idea en llano** (quién está obligado a operar y por qué no puede elegir no
hacerlo; si no hay respuesta, es agua). **2. Cómo se construye.** **3. Qué predice y a qué plazo**, en σ por apuesta,
€/día y unidad. **4. La predicción falsable**: el número esperado y el que la mata, antes de medir, **con 2022-2024
aparte**. **5. Por qué esta y no otra.** Di a qué ataca: la **media**, un **eje sin tocar** de §6, o la **cola**.
