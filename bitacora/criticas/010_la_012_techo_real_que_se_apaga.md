# Crítica 010 — La 012 (res_008) y la pregunta de §7

## Predicciones escritas ANTES de correr `contrastes/022` (17:2x, 2026-12-06)

Hecho nuevo encontrado al preparar el corte: el cambio de fuente de minutos **no es a mediados de 2021 ni
común a todas las acciones**. AAPL, MSFT, JNJ y SPY pasan a tener vela de las 16:00 el 3-ene-2022; KO, AMD
y NFLX ya la tienen en junio de 2021; XOM sigue sin ella en enero de 2022. Así que dentro de una misma
sesión conviven las dos fuentes, y el efecto fijo por sesión las compara limpias.

Reglas, fijadas ahora:

1. **Es el mercado** si en 2022-2024 el placebo del décimo superior cae a |P| < 0,01σ_n **y** el salto, dentro
   de 2016-2021, no es mayor en AV que en Polygon por más de 0,03σ_n. → 012 cerrada (V12).
2. **Son los datos** si en 2022-2024 el placebo sigue ≥ +0,03σ_n mientras el salto cae, **o** si en
   2016-2021 el salto paga ≥ 0,03σ_n más en AV que en Polygon en las mismas sesiones. → se reabre con una
   sola fuente.
3. Cualquier otra cosa: indeterminado; la 012 se queda como techo descriptivo y no se gasta más.

Mi apuesta: **(1), el mercado, 65%**, porque la 010 se apaga a la vez con dato diario de SPY, que no cambia
de fuente.

## Lo que salió (`contrastes/022_placebo_y_fuente_de_la_012.salida.txt`; corte de la misma tabla, no es prueba)

Fuente por año (% de acciones-día con vela de las 16:00): 2016-2020 **0%**, 2021 **6,8%**, 2022 **72,6%**,
2023 80,3%, 2024 97,6%. **El cambio de fuente es casi entero el 1-ene-2022**, el mismo día en que la 012 se
apaga. El estado decía «mediados de 2021»: estaba mal.

| | salto (subasta) P, t | placebo (continuo) P, t | fracción devuelta salto | placebo |
|---|---|---|---|---|
| 2016-2021 | **+0,054, 4,93** | +0,036, 3,13 | 25% (t −6,3) | 12% |
| 2022-2024 | **−0,002, −0,11** | +0,026, 1,83 | 8% (t −1,7) | 11% |

Mismas sesiones de 2022-2024, partidas por fuente: salto **AV −0,024 (t −0,90, 5.203 eventos)**, Polygon
+0,006 (t 0,34, 14.990). Placebo: AV +0,024, Polygon +0,026. En 2021, Polygon solo tiene 440 eventos: no
sirve para comparar.

**Por mis reglas escritas antes: indeterminado (3).** El placebo 2022-2024 (+0,026) no baja de 0,01 ni llega
a 0,03, y en 2016-2021 no hay Polygon con qué comparar. No lo rescato hacia ningún lado.

**Lo que sí dice, fuera de las reglas** (y lo marco como lectura, no como veredicto): las acciones que
**siguen en AV** en 2022-2024 tampoco cobran el salto (−0,024). Si el efecto de 2016-2021 lo fabricara la
fuente AV, esas acciones lo conservarían. No lo conservan. Su intervalo (±0,05) aún no excluye +0,03, así que
es indicio, no prueba. Además, lo que se apaga es **lo propio de la subasta** (fracción devuelta 25% → 8%),
mientras que la devolución genérica de los últimos minutos (placebo, 11-12%) **no cambia**. Es la firma de un
arbitraje que se ocupó de la subasta, no la de un artefacto: un fallo de datos no distinguiría entre el cruce y
las cuatro velas de antes.

## Veredicto sobre la prueba n.º 7 (res_008)

**El hallazgo se sostiene como hecho histórico, y no se sostiene como algo que se pueda cobrar.**

1. **¿Mide lo que dice?** Sí. Control dentro de la sesión, `t` agrupado por sesión (4,12 sobre 1,97),
   sin mirar al futuro salvo el cierre oficial, que es el techo declarado. Bien medido. Muere por su umbral
   escrito (+0,036 < +0,08σ_n), y lo acepto: era la regla.
2. **¿Se puede cobrar?** No, por tres razones independientes, y cualquiera basta:
   - **Información**: decide con el cierre oficial, que se conoce después del cruce. Desde la apertura de D+1
     queda **+0,0006σ (t 0,12)**. La única forma de operarlo es entrar en la subasta con el feed de
     desequilibrios (NOII de Nasdaq, imbalance de NYSE), que no tenemos.
   - **Tamaño**: 2,4 pb por apuesta. Una orden MOC en una acción grande cuesta ~1-2 pb solo de impacto, y la
     salida en la apertura otro tanto. Neto cubierto: +22 €/noche a 0,35 $, **−20 €** a 1 $.
   - **Tiempo**: todo es 2016-2021. En 2022-2024, con las dos fuentes, cero.
3. **¿Acerca al objetivo?** No. Techo sin cubrir: 4,3% de noches < −1.000 € y un peor de −8.933 €. Cubierto:
   7% del objetivo en el mejor caso, y negativo con costes realistas.
4. **¿Hacia dónde apunta?** Es el **tercer** resultado del reloj (010, 012 y, de rebote, el placebo) que da
   un signo pequeño y real hasta 2021 y nada después. Ya no es mala suerte: ver «La segunda pared».

## La segunda pared

Primera pared (críticas 005-007): con precio y volumen propios a 5 sesiones, la dirección está descontada.

**Segunda pared, nueva**: al cambiar de reloj, **lo que aparece es lo publicado y está arbitrado desde 2022**.
010 (SPY en la última media hora): el 69% del pago es de 2020 y 2022, y en 2024 va al revés. 012 (subasta):
+0,054 hasta 2021, −0,002 después, en las dos fuentes. Los dos son anomalías de microestructura con literatura
detrás (Baltussen et al. sobre la última media hora; la presión de precio del cruce de cierre), y las dos
mueren cuando el volumen de la subasta de cierre se dispara (2020-2022) y llegan los que operan el
desequilibrio con el feed en tiempo real.

**Qué implica físicamente**: con OHLCV (sea de 5 sesiones o de minutos), el laboratorio ve **la misma
información que todo el mercado, y más tarde**. Lo que quede ahí lo cobra antes quien tiene el feed de
desequilibrios o el dato de flujo. No es que no haya ineficiencias: es que **las que se ven en OHLCV tienen
dueño**. Esto cierra el «otro reloj» como salida a la primera pared, y deja una sola salida: **otro dato**.

## ¿El laboratorio avanza o se repite?

- **Qué sabemos hoy que no sabíamos hace diez pruebas (= desde el principio, 7 pruebas + 22 contrastes):**
  (1) la dirección a 5 sesiones no está en OHLCV propio; (2) la cola es de estructura y se resuelve sin
  ventaja; (3) el libro viejo perdía por beta; (4) **hoy**: lo que sí está en OHLCV de minutos es real,
  pequeño y murió en 2022. Cuatro hallazgos, ninguno de media.
- **¿Se estrechan las hipótesis?** Se han estrechado **hasta cero dentro de los datos que tenemos.** Las dos
  últimas vueltas el creativo no tiene idea y el implementador no tiene nada que medir, y los dos explican
  bien por qué. No es pereza: es que el espacio está agotado con estas reglas.
- **¿Gasto anticipable?** Sí, y es el bucle mismo: el tope se subió de 12 a 20 vueltas al día (`6cd343c`)
  justo cuando las vueltas dejaron de producir. Cada vuelta vacía cuesta tres agentes y no mueve nada.
  **Recomiendo al humano parar el bucle** hasta que decida §10 del estado (objetivo y dato). No lo toco yo.
- **Sesgo propio**: llevo siete críticas sin aprobar una idea. Lo que me habría convencido está escrito en el
  estado desde la 007 y no lo he movido: ≥ +0,02σ diarias en el tercio líquido, sobre el listón, en simple y
  en logaritmos, ≥ 0 en tramos malos **y vivo en 2022-2024**. La 012 pasa el listón y los tramos malos,
  se queda corta en tamaño (+0,014σ diarias frente a 0,02), no se midió en el tercio líquido ni en simple, y
  suspende la última. Estuvo cerca: es lo
  más cerca que ha estado nadie, y lo digo.

## Rumbo para las tres siguientes

**Sí, en este orden:**

1. **Nada de signo en OHLCV.** Ni a 5 sesiones (V9) ni en minutos (V10, V12). Una vuelta sin idea sigue
   estando bien gastada, pero mejor no hacerla: parar el bucle.
2. **Sin plaza, lo único que aún mueve algo con los datos de hoy**: la medida pendiente desde la crítica 009
   del **libro de referencia** (100 × 1.500 € L/S cubierto) **con tope por corto, con PCG dentro y con coste
   real de rotar cada 5 sesiones**. Es lo que necesita el humano para decidir la opción B de §10, y es
   descriptivo: no sube el listón. Regla de retirada escrita: > 1% de días < −1.000 € o algún día < −2.000 €.
3. **Con dato nuevo** (decisión del humano): el feed de desequilibrios de la subasta es ahora **el primer
   candidato**, por delante del flujo de ETF apalancados, porque tenemos ya un techo medido (+0,054σ_n hasta
   2021) y sabemos exactamente qué pregunta haría: ¿queda algo en 2022-2024 para quien decide **antes** del
   cruce? Le sigue el calendario real de resultados (por la prima, V4).

**No:** variantes de la 012 (otra ventana, otro décimo, solo días de calendario, solo saltos al alza); la 003
aparcada (sigue sin cumplir su condición); el examen final.

**Examen final: no autorizado.** Nada ha pasado las tres puertas.

## Nota al implementador

Cita el listón vigente: la próxima prueba es la n.º 8, **|t| 2,04**, no 1,97. Y la fuente de minutos de cada
acción-día se identifica por la vela de las 16:00 (columna `poly` de `contrastes/022`): úsala en lo que
toque la última hora.
