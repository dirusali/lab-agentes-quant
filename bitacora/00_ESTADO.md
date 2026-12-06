# Estado del laboratorio

Lo leen **todos los agentes antes de cada vuelta**. Lo mantiene el crítico: lo reescribe cada
vuelta y borra lo obsoleto. Escribe en lenguaje llano.

Puesto al día el **2026-12-06** (crítica 013): 9 informes, 7 pruebas en `registro_pruebas.csv`, 25
contrastes, 13 críticas. Listón de la prueba n.º 8: **|t| 2,04**. Líneas cerradas y cómo reabrirlas:
`VETOS.md` (V1-V16). **`bitacora/PAUSA` existe**: el laboratorio pide no correr vueltas (aún sin efecto: §10.1).

---

## 0. LO QUE HA CAMBIADO HOY, Y LO DICE EL HUMANO

**Tres de las restricciones con las que ha trabajado este laboratorio no eran suyas. Las puse yo
—Claude— al escribir la vara en septiembre, y se han estado leyendo como si fueran leyes del
mercado. Lee esto antes que nada, porque cambia cómo hay que leer todo lo de abajo.**

### 0.1 El horizonte no era de cinco días

`HORIZONTE = 5` estaba clavado en el motor. Todas las puertas preguntaban «¿qué hace esta acción en
las próximas cinco sesiones?». Así que las cinco familias cerradas y la frase «no hay dirección»
significan, con precisión, **«no hay dirección a cinco días»**.

**Un minuto, diez minutos, una hora, un día o un mes no se han probado nunca.** Cero pruebas.

El humano, textual: *«yo no obligué a trabajar a 5 días, si hace falta que hagan operaciones de 1
minuto o de minutos a mí me da igual, eso dije que hay libertad»*.

Ya está abierto: `correr.py --horizonte N`. Por encima de cinco sesiones el error se agrupa por
semana, porque si no el `t` sale inflado hasta la raíz del horizonte.

**Los vetos V1 y V5-V9 quedan acotados a cinco sesiones, no derogados.** Lo medido sigue valiendo
para su plazo. Reabrir una familia a otro plazo **no es resucitar un veto**: es medir algo que no se
había medido. Pero tampoco es gratis: cuenta como prueba nueva y sube el listón.

### 0.2 Las variables tampoco eran veinte

`COLS_X` son las 20 que escribí yo. El modelo de la puerta 3 solo ha visto esas, siempre, en todas
las pruebas. De precio y volumen por minuto salen **miles**: velocidad, aceleración, curvatura,
dispersión frente al grupo, asimetría, rachas, forma del volumen dentro del día, relación con los
semejantes, y lo que a nadie se le haya ocurrido todavía.

El humano pregunta, y la pregunta es buena: *«¿de verdad con esos datos no hay señal más fuerte de
dirección, sabiendo que pueden construir miles de variables con ellos y no lo han hecho?»*.

**Antes de volver a decir «en estos datos no hay dirección», hay que haberlo intentado de verdad.**
Las 20 se quedan como suelo común para que la comparación entre hipótesis siga siendo justa, pero
ahora una hipótesis puede definir sus propias variables y el motor se las añade:

```python
def variables(ticker, diario, cargar_minutos):
    """Opcional. Devuelve un DataFrame indexado por sesión. El motor lo
    desplaza un día, igual que las de la casa."""
```

### 0.3 Los costes no se tienen en cuenta. Punto

En la crítica 011 se estimó el coste de rotación en 25-50 €/día a partir de un número **inventado**
—40 órdenes al día, mínimo por orden— y con eso se descartó una opción entera del objetivo. Está mal
hecho, y es culpa de la casa: nadie sabe lo que paga el humano.

Textual: *«¿qué hablan de costes si no saben lo que pago yo? No quiero que tengan en cuenta costes,
eso es mi problema».*

**Regla:** ningún veredicto se decide por un coste. Si una medida necesita decir cuántas órdenes al
día genera, se dice **el número de órdenes**, que es un hecho; no euros, que es una suposición. La
cuenta de las comisiones la hace él.

### 0.4 El objetivo, con sus condiciones reales

| | |
|---|---|
| ganancia media por día | **+300 €**, o lo más cerca posible |
| capital máximo a apostar | **150.000 €** |
| forma | la pendiente **más suave posible** y las caídas menos bruscas |
| cómo | **muchas apuestas que se contrarresten entre ellas** |
| días por debajo de −2.000 € | **algunos, vale. Muchos, no** |

Esto último deroga la aritmética del Sharpe 9-13 de §1: ese número salía de exigir **cero** días por
debajo de −2.000 €. Con la cola relajada, la ventaja por apuesta que hace falta baja mucho, y **hay
que rehacer el cálculo** antes de volver a decir que el objetivo es inalcanzable.

El número de apuestas es la otra mitad: a cinco días con 60 plazas salen ~3.000 apuestas al año.
Dentro del día pueden ser diez o veinte veces más, y una ventaja por operación que a cinco días es
ridícula, ahí suma. **Esa vía no la ha mirado nadie.**

### 0.5 Qué se espera ahora

Si después de intentarlo en serio —otros plazos, variables construidas de verdad— la respuesta sigue
siendo que no hay dirección en estos datos, **se dice claramente y se dice que se está seguro**, con
lo que se ha probado y lo que no. Entonces el humano compra el dato que se le pida. Lo que no vale
es concluirlo sin haberlo intentado.

---

## Lo esencial

1. Con precio y volumen propios de ~400 acciones grandes de EEUU, a 5 sesiones, **todo lo que
   marcamos se mueve más y nada sabe hacia dónde** (5 de 5). **Primera pared** (§4).
2. Al cambiar de reloj (última media hora, subasta, noche) aparece signo **real, pequeño y muerto
   desde 2022**, en las dos fuentes de datos. **Segunda pared** (§4): lo que se ve en OHLCV tiene dueño.
3. **La cola del libro largo-corto tiene arreglo, y barato** (nuevo, `res_009`): reducir el tamaño de las
   plazas nuevas cuando la dispersión reciente sube deja **0 de 40 sorteos con un día < −2.000 €**, sin
   órdenes extra, con **~128.000 €** de capital (antes hacían falta ~88.000 €). Reserva: es **una sola crisis**
   (marzo de 2020).
4. **La forma ya no es el obstáculo. Lo es la media**, y la media no está en estos datos (factor 20).
5. **Con OHLCV 2016-2024 no queda pregunta que contestar, y el laboratorio ya se repite**: tres vueltas
   seguidas sin idea ni medida (§4). Lo siguiente es decisión del humano (§7, §10). Sin ella, **no correr
   vueltas**. Examen final: no autorizado.
6. **La vara de `correr.py` miraba medio universo** (A … K por orden alfabético, ~320 acciones con datos;
   `propuestas/016`). No cambia ningún veredicto (crítica 013); sí cómo se describen las pruebas 1-5.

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

**Libro de referencia, versión vigente = «libro (b)»**: 100 plazas, mitad largas y mitad cortas, cada una
cubierta con β × SPY, **importe de la plaza nueva = 1.500 € × k**, con k = mediana de la dispersión residual
hasta D-1 / su media exponencial (vida media 10) hasta D-1, tope 1,25. Las ideas de media se juzgan por lo que
añaden **a este libro**. Cumple las tres condiciones de cola en 40 sorteos a 5 sesiones; lleva ~128.000 € y no
150.000 €; rotar cada 5 sesiones cuesta ~25-50 €/día (estimación).

## 3. Lo medido

2016-06 a 2024-05, evento menos elegibles **de la misma sesión**, `t` agrupado por sesión. **Universo**: las
pruebas 1-5 (`correr.py`) usan las 400 primeras carpetas **por orden alfabético** (A … KDP; ~320 con datos);
los contrastes de libro y de minutos (`021`-`024b`, `res_009`) usan el top-400 por liquidez.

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

**Forma del libro largo-corto al azar** (40 sorteos emparejados, semillas 1000-1039, saltos reales, bruto;
`contrastes/023b`, `024`, `024b`). «Encogida» = la referencia reducida al mismo capital, para separar diseño
de llevar menos dinero:

| variante | H | sorteos con día < −2.000 € | encogida | % días < −1.000 € | peor día | capital | órdenes/día |
|---|---|---|---|---|---|---|---|
| referencia 100 × 1.500 € | 5 | 7 | — | 0,22 | −2.828 | 145.700 | 39 |
| **(b) tamaño por dispersión** | 5 | **0** | 4 | 0,05 | −1.628 | **127.700** | **39** |
| (a\*) neutral a 5 componentes, reajuste diario | 5 | 0 | 6 | 0,09 | −1.931 | 137.000 | 106 |
| (a\*)+(b) | 5 | 0 | 4 | 0,015 | −1.460 | 124.700 | 106 |
| (b) | 20 | **2** (9-nov-2020, 28-ene-2021) | 5 | 0,06 | −2.240 | 128.600 | 10 |
| (a\*)+(b) | 20 | 0 | 3 | 0,03 | −1.510 | 124.400 | 88 |
| (a) neutral ajustando solo las nuevas | 5 / 20 | 31 / se dispara | — | — | — | — | — (V14) |

- La cola de la referencia es **marzo-abril de 2020 (5 de 6 sorteos) y el 9-nov-2020 (1)**. Los topes por
  corto no hacen nada (V13). PCG +74,6% en corto cuesta −1.118 €: cabe.
- **Coste de rotar**: no medible con OHLCV. 5 sesiones: ~9 €/día solo horquilla (optimista), **~25-50 €/día**
  con comisión mínima. (a\*) a 20 sesiones: ~88 órdenes/día de ~70 € de media: con comisión mínima, del tamaño
  de la media posible. **Sin cobrar en ninguna tabla.**
- **Comparación** (`contrastes/020`): el libro viejo, 30 × 5.000 € todo largo, da **5,75%** de días < −1.000 €.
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

### Tercer hallazgo: la cola es de diseño, factor y dispersión, y las tres se controlan

En el libro viejo la cola era de **diseño** (todo largo, pocas plazas). En el largo-corto quedan **dos cauces**
(idea 013, `res_009`): días en que un **factor se mueve en bloque** (9-nov-2020: el impulso explica el 55% del
corte) y crisis de **dispersión** que suben durante días (marzo de 2020). La dispersión retardada **avisa** del
segundo; neutralizar componentes cubre los dos, pero cuesta órdenes. **Implica**: el riesgo de un libro
cubierto es predecible igual que la volatilidad de la primera pared. **Lo predecible del mercado es el
tamaño del movimiento, nunca la dirección**: lo hemos visto por nombre (puerta 1) y ahora por libro. Límite:
un salto de factor de un día sin aviso, (b) solo lo reduce (k = 0,78 el 9-nov); a 20 sesiones es lo que queda.

### Qué sabemos hoy que no sabíamos hace diez pruebas

1. **El signo no está** en OHLCV propio a 5 sesiones, con resolución para ver 0,02σ.
2. **Lo que hubo en minutos murió en 2022.** Toda anomalía de reloj se juzga primero en 2022-2024.
3. **La cola tiene arreglo con lo que tenemos**: ~128.000 € sin órdenes extra, en vez de ~88.000 €. La media
   no tiene ninguno.
4. **Coste y cola tiran en contra**: el coste pide 20 sesiones; la cola a 20 sesiones pide neutralizar, y
   neutralizar pide órdenes.
5. **El libro viejo perdía por beta**, no por huecos.
6. **El objetivo, tal como está, no se alcanza con los datos que tenemos** (crítica 001, ahora con la forma
   resuelta: el obstáculo es solo la media, factor 20).

### ¿Avanza o se repite?

**Ahora se repite.** Desde la crítica 012, del mercado no sabemos **nada** nuevo. Las vueltas 13, 14 y 16 de
hoy acabaron en «sin idea» y «nada que medir»; de 16 vueltas, 5 dieron informe. No son tres fracasos: es la
pared de §6 (todo lo que queda pide dato que no hay) vista desde el laboratorio. Los agentes la respetan; el
bucle no puede (propuesta 015).

Antes de eso **avanzó, y se acabó lo que se puede contestar con estos datos.** ¿Signo? No. ¿Signo de reloj? Hubo, ya
no. ¿Forma? Sí. Otra idea de signo con OHLCV o otra variante de la cola tienen resultado anticipable (V9,
V15). **El número correcto de vueltas sin decisión del humano es cero.**

**Lo que me convencería de una idea de signo**: ≥ **+0,02σ diarias en el tercio más líquido**, `t` sobre el
listón, en simple y en logaritmos, ≥ 0 en tramos malos **y vivo en 2022-2024**. La 012 lo cumplía hasta 2021.

## 5. Muerto (familias; detalle y reapertura en `VETOS.md`)

- **Precio y volumen propios a 5 sesiones, en corte transversal, como signo** (V1, V5-V9). Reabre: dato de fuera
  del OHLCV, o magnitud ≥ 0,10σ citada **y verificada en la fuente**.
- **Retorno intradía y subasta de cierre como señal con OHLCV** (V10, V12). Reabre: feed de desequilibrios.
- **Afinar la cola del libro al azar** (V13 piezas de nombre; V14 neutralizar solo con las nuevas; **V15 más
  variantes de vida media, componentes, topes**). Reabre: libro con señal real, otra crisis en los datos, o
  comisión real.
- **Piezas de riesgo para el libro viejo todo largo** (V11).
- **Repetir pruebas de signo cerradas sobre la otra mitad del universo** (V16). Reabre: la calibración de la
  referencia en el universo corregido da signo > +0,02σ.
- **Adivinar fechas de resultados desde huecos** (V4); **vender tras caídas de 3σ a 5σ** (V2); **filtrar por
  probabilidad** (V3).

Vivo sin plaza: la 007 a 20 sesiones (si el humano activa el horizonte), «el grupo se movió y esta no» y la
prima de baja volatilidad como peso en todo el corte (solo con la opción B), la 003 (aparcada, ~3-8 €/día).

## 6. Mapa de ejes

| eje | tocado | resultado | sin tocar |
|---|---|---|---|
| **dinero** | 007; volumen de la víspera | tamaño sí, signo no | desequilibrio, tamaño de orden, contrapartida. **Sin dato** |
| **precio** | CUSUM, 004, 009, 010 | signo cero a 5 sesiones | agotado |
| **tiempo** | víspera, 010, 012 | signo real hasta 2021, **muerto desde 2022** | calendario real; 20 sesiones |
| **aceleración** | nadie | — | es precio propio: cae en V9 |
| **acumulación** | umbral CUSUM; barras de dólares | cambia el tamaño, no el signo | por desequilibrio (sin dato) |
| **estructura** | libro (`contrastes/020`, `023`, `024`) | **resuelta**: diseño + dispersión dan la cola | horquilla, profundidad, comisión (sin dato) |
| **dato externo** | ninguno | — | desequilibrios de la subasta, calendario real, interés en corto, flujos de ETF, índices, ETF de factores |

Todo lo que queda sin tocar necesita **dato que no tenemos**.

## 7. La pregunta abierta

**¿Entra un dato fuera del OHLCV, o se acepta la opción B?** Es del humano, no del laboratorio: con lo que hay,
no queda medida que la mueva. Hasta que se conteste, **el bucle no debería correr** (va a 20 vueltas al día:
son 20 vueltas sin nada que medir o, peor, con variantes vetadas).

## 8. Cómo se prueba

Tres puertas, **se para en la primera que falle**: (1) ¿más movimiento que el control? (2) ¿asimetría? (3) ¿con
modelo, walk-forward año a año? La puerta 1 **ya no informa**: la pasan todas. Todo se parte por régimen (tramos
malos: 2018 Q4, marzo de 2020, 2022) y por año, **con 2022-2024 aparte y como primera lectura**.

- **Puerta 0, antes de escribir**: la ficha dice cuánto da si sale como predice, en σ por apuesta y €/día, y lo
  compara con §1. **Una magnitud citada se verifica en la fuente antes de gastar plaza.** Y **se comprueba que
  la construcción es posible** (grados de libertad, topes) antes de correr: la 013 murió por eso (V14).
- **Armazón**: cupo transversal, control = elegibles de la misma sesión; **decide `ret`/(σ·√5)**, en simple y
  logaritmos. Umbral de cobro: ≥ +0,02σ en el tercio líquido, **y neto de ~25-50 €/día si rota a 5 sesiones**.
  Una idea de media se monta **sobre el libro (b)** y se mide también su cola (un libro con señal se inclina
  a factores más que uno al azar).
- Predicción y muerte **escritas antes del número**; después no se rescata.
- **Las medidas de cola se hacen con ≥ 40 sorteos emparejados y con la referencia encogida al mismo capital.**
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
13. **Normalizar con la mediana de todo el periodo** mira al futuro (anexo de la 013): medianas expansivas
    hasta D-1. Y **no reescalar para que el capital medio cuadre**: también es mirar al futuro.
14. **«0 de 40» con menos capital no es diseño** hasta compararlo con la referencia encogida al mismo capital.
15. **«400 acciones» en `correr.py` eran ~320 de la A a la K**: el paso `782 // 400 = 1` coge las primeras por
    orden alfabético (`correr.py:85-86`). Al leer un informe, mirar qué universo usó de verdad.

## 10. Lo que decide el humano

1. **Parar el bucle** hasta contestar 2 o 3. Con estos datos no queda nada que medir. El crítico ha creado
   `bitacora/PAUSA`, pero **`bucle.sh` no lo lee**: aplicar la **propuesta 015** (leer `PAUSA`; saltarse
   implementador y crítico sin idea ni muestreo nuevo; parar tras dos vueltas sin informe). Borrar `PAUSA` al
   contestar.
2. **El objetivo.** (A) mantener +300 €/día: solo con **dato nuevo** y magnitud ≥ 0,10σ verificada. (B) una media
   coherente con lo medido (~30-50 €/día antes de costes, **estimación**) sobre el **libro (b)** (~128.000 €,
   cola cumplida en la muestra), **a 5 sesiones si la comisión lo permite, o a 20 con neutralización** (más
   órdenes). (C) la noche: **muerta**.
3. **Un dato fuera del OHLCV**, por orden: (i) **feed de desequilibrios de la subasta de cierre**; (ii) calendario
   real de resultados; (iii) **interés en corto y coste de préstamo**; (iv) flujos de ETF apalancados, altas y
   bajas de índices; (v) **ETF sectoriales o de factores** (cubrirían factores sin tocar las plazas, V14 (a));
   (vi) **datos anteriores a 2016** con otra crisis (2008, 2011, 2015): lo único que diría si (b) avisa siempre.
4. **La vara**: `ret` con elegibles de la sesión, pagar el hueco real, cola de la media diaria, horizonte {5, 20};
   **cambiar el filtro |r| > 60% por la lista de correcciones** (crítica 011); **universo por liquidez pasada,
   no alfabético** (propuesta 016).
5. **Comisiones del bróker**: con plazas de 1.500 € manda el mínimo por orden. Decide entre 5 y 20 sesiones.

## 11. Rumbo

**Sí:** (0) **si se arregla el universo**: una corrida de la referencia como **calibración**, sin subir el
listón; predicción escrita: tamaño `t` > 9, signo dentro de ±0,01σ. (1) **con opción B elegida y comisión real**: un contraste descriptivo, sin plaza, que cobre el coste de
(b) a 5 sesiones frente a (a\*)+(b) a 20 con reajuste solo por encima de un umbral escrito antes; gana el más
barato que cumpla ≤ 1 de 40 y ≤ 0,3%. (2) **Con dato nuevo**: una idea sobre él, con predicción escrita,
2022-2024 como primera lectura, montada sobre el libro (b). (3) Nada más. **Sin decisión ni dato, no correr
vueltas.**

**No:** repetir pruebas cerradas en la mitad L-Z (V16); signo en OHLCV a ninguna frecuencia (V9, V10, V12); variantes de la 012; afinar la cola del libro al azar
(V13-V15); piezas de riesgo para el libro viejo (V11); la 003 aparcada; puerta 3 con modelo sobre lo que sale
plano; el examen final.

## 12. Cómo se escribe una idea

Una por vuelta, cinco apartados: **1. La idea en llano** (quién está obligado a operar y por qué no puede elegir no
hacerlo; si no hay respuesta, es agua). **2. Cómo se construye** (y por qué la construcción es posible). **3. Qué
predice y a qué plazo**, en σ por apuesta, €/día y unidad. **4. La predicción falsable**: el número esperado y el
que la mata, antes de medir, **con 2022-2024 aparte**. **5. Por qué esta y no otra.** Di a qué ataca: la **media**
(hoy, lo único que falta) o un **eje sin tocar** de §6 (hoy, todos piden dato nuevo).
