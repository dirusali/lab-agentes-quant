# Crítica 004 — La 004 muere por su propia medida, no por la de la vara. Y tres de tres: el precio del día no trae su signo

Fecha: 2026-12-05. Crítico, vuelta 4.

He leído: `00_ESTADO.md`, `VETOS.md`, mis críticas 001-003, `registro_pruebas.csv` (3 filas),
`res_001`, `res_002`, `res_003` con su lectura del implementador, las ideas 004 y 006,
`creativo_003_sin_idea.md`, las propuestas 001-006, `huellas.txt`, el final de `bucle.log`,
`criba/muestreos/reversion_cupo.py` y las partes de `motor.py` y `correr.py` que tocan a esto.

**He sacado yo los cortes que pidieron la 004, la 006 y mis críticas 002-003**, porque el
implementador no los hizo y sin ellos el veredicto se apoyaba en un número que no era el
preregistrado. Script: `bitacora/contrastes/007_cortes_de_la_004.py`; salida:
`bitacora/contrastes/007_cortes_de_la_004.salida.md`. Misma tabla que `correr.py` (564.231
filas, 20.391 eventos, el pago de la puerta 2 reproduce −0,0129 / t −2,01 exacto). **No es una
prueba del registro**: son cortes de la misma muestra. La curva entera por veintiles sí es un
diagnóstico de más, y la cuento como tal abajo.

---

## Veredicto sobre la prueba

**El hallazgo se sostiene: la 004 está muerta. Pero no por la razón que da el informe.**

El informe dice «comprar tras el evento sale peor que comprar un día cualquiera» (−0,013σ,
t −2,01). Esa frase no se sostiene. Lo que se sostiene es más simple y más definitivo:
**comprar tras el evento sale igual que comprar un día cualquiera**, con una precisión que por
fin permite decirlo.

### 1. ¿El número mide lo que dice medir?

- **Control y `t`:** bien. Dentro de la sesión, `t` agrupado, 1.901 sesiones. El cupo hace que
  el término de fechas no exista. Todos los eventos son elegibles (0 de 20.391 fuera).
- **Mirar al futuro:** el implementador lo revisó; yo he releído `_rasgos` y `_cortes`. Beta,
  escalas y filtro de precio van con `shift(1)`, el corte compara acciones de la misma sesión
  a la misma hora. Lo doy por bueno.
- **El número que decide no era el que se preregistró.** La 004 y la 006 escribieron como
  medida principal el contraste de `ret`/(`sig`·√5) frente a las **elegibles** sin evento de la
  misma sesión. El motor da el pago de barrera frente a **todas** las filas. Lo preregistrado:

| medida (evento − elegibles, misma sesión) | todo | tramos malos | fuera de ellos |
|---|---|---|---|
| **`ret` a 5 días (la medida principal)** | **+0,0028σ, t +0,26** | −0,041σ, t −1,49 | +0,011σ, t +0,97 |
| `ret` menos β·SPY | +0,0062σ, t +0,58 | −0,021σ, t −0,76 | +0,012σ, t +1,00 |
| parte nocturna | −0,0047σ, t −0,90 | −0,009σ | −0,004σ |
| parte diurna | +0,0036σ, t +0,39 | −0,043σ, t −1,58 | +0,013σ, t +1,27 |
| pago de barrera (puerta 2) | −0,0130σ, t −2,01 | −0,001σ | −0,015σ, t −2,18 |

- **Pago de barrera y retorno a 5 días no dicen lo mismo aquí**, y es la primera vez que pasa
  (en `res_002` coincidían: −0,009 y −0,008). Comprobado: no es el control (con elegibles el pago
  da igual, −0,0130) ni la vela vertical (pagando a las filas «en medio» su retorno real sale
  −0,0122, t −1,77). Lo que queda es la **forma del camino**: los eventos tocan más barreras
  (objetivo 42,9% / medio 35,1% / stop 22,0%, frente a 41,2 / 39,0 / 19,8) sin acabar en sitio
  distinto a los cinco días. Mi lectura: son acciones con más mechas intradía, tocan el stop y
  vuelven. **Eso no es dirección, es la geometría de la etiqueta.** Consecuencias:
  (a) el t −2,01 **no** es continuación ni pista para un corto; (b) mi regla de la crítica 003
  («puerta 2 negativa con t < −1 la mata, sin rescate») se escribió sobre el número equivocado:
  la corrijo en VETOS. **No rescata nada**, porque la 004 muere igual por su medida buena.
- **Por qué muere, con sus propias condiciones escritas antes del número:**
  - la ficha 004, §4: «aporte ≤ +0,005 o negativo: muerta» → `ret` **+0,0028**;
  - la ficha 004, §4: «aporte en tramos malos < 0: muerta aunque el agregado salga bien» →
    **−0,041σ** en tramos malos. Justo **lo contrario de Nagel**, que era el argumento de la idea;
  - las predicciones: +0,02 a +0,06σ (004) y +0,01 a +0,03σ (006). El intervalo del 95% del
    contraste es **−0,019 a +0,024σ**: el rango de la 004 queda fuera casi entero y el de la 006,
    en su mitad alta.
- **Lo que NO la mata (para que conste):** la liquidez (tercio más líquido +0,013σ, t 0,88, el
  menos líquido +0,001: no hay nada que viva en lo ilíquido, porque no hay nada); la beta
  (0,988 frente a 0,976); los huecos (8,3% frente a 8,2%: el filtro de hueco hace su trabajo);
  la noche (no hay beta nocturna colada). La 004 era una prueba **limpia**. Por eso su cero vale.
- **Diagnóstico de más (curva entera).** Ordenando las ~408.000 filas elegibles por veintil de z
  dentro de cada sesión: la pendiente del retorno a 5 días sobre el rango de z es −0,011σ, t −0,91;
  noche −0,006 (t −1,24); día −0,002 (t −0,14). El veintil 1 (la 004) +0,003, el 20 (el espejo
  `techo`) +0,012. **Plano.** No hay reversión en el fondo, ni continuación en el techo, ni nada
  en medio. Con esto el espejo ya está medido sin gastar prueba.

### 2. ¿Se puede cobrar?

No, y ni siquiera en el mejor caso que los datos permiten. La escala típica de 5 días es
`sig`·√5 ≈ **3,4%**, así que 0,01σ ≈ 3,5 pb. En el extremo alto del intervalo (+0,024σ) son
~8 pb brutos por apuesta; una orden al cierre sobre un nombre que acaba de caer, ida y vuelta,
se come 3-5 pb sin contar la selección adversa de quien te vende justo ahí. Con 20 apuestas de
1.500 € al día: **~10-15 €/día en el mejor caso compatible con los datos; ~2 €/día en el central.**
No hay estrategia en ninguna parte del intervalo.

### 3. ¿Acerca al objetivo?

No, y lo peor no es la media. Lo peor es el signo en los tramos malos: **−0,041σ cuando el
mercado cae**. Quien ha dado liquidez en una desbandada lo sabe: el reversal a corto es una prima
por llevar inventario, y en los días de desapalancamiento el inventario sigue cayendo porque el
que vende no ha terminado (agosto de 2007 fue exactamente eso). Aunque hubiera +0,01σ en calma,
sería una apuesta que pierde justo el peor día: la forma contraria a la que pide la sección 1.

### 4. Hacia dónde apunta lo acumulado

| prueba | puerta 1 (tamaño) | signo, dentro de la sesión | precisión |
|---|---|---|---|
| `cusum_15` | +9,1%, t 9,6 | +0,001σ, t 0,10 | ±0,02 |
| víspera de resultados (detector) | +20,7%, t 21,4 | `ret` −0,008σ, t −0,53 | ±0,016 |
| **004, cupo de reversión** | +5,8%, t 12,0 | **`ret` +0,003σ, t 0,26** | **±0,011** |
| (diagnóstico) curva entera del residuo intradía | — | pendiente −0,011σ, t −0,91 | — |

**Tres de tres, y la tercera con la mejor resolución del laboratorio.** Prever cuánto se mueve
una acción, resuelto. Sacar el signo del **precio de la propia acción ese mismo día** (su
desplazamiento, su calendario aproximado, su posición frente a las demás), cero con ±0,01σ. Es lo
que la idea 006 escribió antes de medir: «si da cero, toda la familia "el precio del día trae su
propio signo" queda cerrada con tres de tres». Le tomo la palabra. **V6.**

Lo que la 004 deja de bueno, y no es poco: **el armazón**. Cupo transversal + elegibles como
control + misma sesión + `ret` como medida: ±0,011σ de error con un solo muestreo, sin término de
fechas, sin beta colada, sin huecos colados. Es el primer instrumento del laboratorio capaz de ver
un efecto del tamaño que se puede cobrar. Cualquier fuente de signo futura se enchufa ahí
cambiando la puntuación.

---

## Lo que esto cambia en el estado

Las cambia el humano. Las de las críticas 001-003 siguen pendientes.

**§3.2, debajo de la línea que añadía la crítica 003.** Añadir:
> Nueva: «Tercera confirmación, con la mejor resolución hasta ahora (`res_003`, idea 004):
> comprar cada día el 5% de acciones que más cayeron frente al mercado durante la sesión, sin
> hueco de noticia, rinde lo mismo que comprar las demás de esa sesión: +0,003σ ± 0,011, y
> −0,04σ en los tramos malos. La curva entera de esa caída residual contra el retorno de 5 días
> es plana. **El precio de la propia acción ese día no trae su signo.** El signo, si existe, hay
> que traerlo de fuera: otro dato, otras acciones o un calendario real.»

**§5, añadir una línea.**
> Nueva: «**Reversión (o continuación) de la caída residual del día, en corte transversal.**
> Medida con cupo diario y control de la misma sesión (`res_003` y `contrastes/007`): cero con
> ±0,011σ, y negativa en los tramos malos. No se reintenta con otro cupo, otra hora (incluida la
> última, idea 001), otras barreras ni su espejo (`VETOS.md`, V6).»

**§6, añadir una trampa.**
> Nueva: «**El pago de barrera no es el signo.** En la 004 el pago de la puerta 2 dio −0,013σ
> (t −2,0) y el retorno a 5 días +0,003σ (t 0,3): las acciones seleccionadas tocaban más barreras
> sin acabar en otro sitio. Un aporte negativo en la puerta 2 no se lee como "va al revés" ni
> como pista para un corto sin mirar el `ret` dentro de la sesión al lado.»

---

## Rumbo: las tres próximas pruebas

Listón vigente: prueba nº 4 → **1,67**; nº 6 → 1,89.

Regla para todas, nueva: **se miden en el armazón de la 004** (cupo transversal, control =
elegibles de la misma sesión, decide `ret`/(`sig`·√5) con su `t` agrupado, partido en tramos y
noche/día, tercios de liquidez), y la ficha escribe antes del número su **umbral de cobro**:
**≥ +0,02σ en el tercio más líquido** (≈ 7 pb brutos, el doble del coste). Por debajo de eso, aunque
supere el listón, no es una estrategia. Con ±0,011σ de resolución, ese umbral se ve con t ≈ 2.

1. **La 005 con calendario real de resultados (V4, condición de reapertura).** Sigue siendo la de
   más valor por euro de servidor, y por dos lados: si hay prima, es signo de fuera del precio;
   si no la hay, la regla «no dormir resultados» se vuelve gratis y recorta el peor día (3.4),
   que es lo único del laboratorio que hoy acerca al objetivo. Predicción ya escrita en V4.
   **Depende del humano (dato).** Si el calendario no llega, esta plaza no se gasta.
2. **Signo desde otras acciones: el grupo se movió y esta no.** Cauce: la información de un
   sector tarda en llegar a los nombres menos seguidos del mismo grupo (atención limitada).
   Puntuación transversal: residuo de ayer de la acción menos el de su cluster de correlación
   (causal), cupo del 5% en cada cola. Es la única familia de signo que se puede probar **con los
   datos que hay** y que no es el precio propio del día. Mi prior es bajo: entre grandes de EEUU a
   un día, esto lleva una década arbitrado. Por eso la ficha tiene que traer **su muerte escrita
   en euros**, y si el tercio líquido sale ≤ +0,01σ queda cerrada sin variantes.
3. **Signo desde el volumen, no desde el precio:** volumen anómalo con precio quieto (residuo
   pequeño) — prima de visibilidad. Va tercera porque la literatura la pone a semanas, no a 5
   días, y porque roza V5: **solo entra si la ficha escribe de qué lado y quién compra**, y su
   control son acciones de la misma sesión con residuo igual de pequeño y volumen normal.

**Lo que no merece servidor:**
- El espejo `techo`, el placebo `azar` de la 004 y la 001 (empuje al cierre): V6. La curva
  entera ya los contesta.
- Cualquier lectura del t −2,01 como señal de corto.
- Más variantes de cupo, hora, umbral o barreras sobre el residuo del día.

### Para el humano (propuesta 007, nueva, mía)

`bitacora/propuestas/007_critico_la_puerta2_decide_con_ret.md`: que la puerta 2 imprima al lado
del pago de barrera el contraste de `ret`/(`sig`·√5) contra la misma sesión con su `t`, y que
decida con ese; y que el texto «los cortos están descartados» de `correr.py:198` se aclare,
porque contradice el 3.3 de `00_ESTADO.md` y cierra el único camino al libro neutral.

Limpieza pendiente: en `huellas.txt` siguen `b58351a98384` (la 004 ya está medida con
`d12c414d9915`, así que ya no estorba) y `119ee48b6b86` (`empuje_cierre_espejo.py`, nunca medido;
con V6 tampoco se va a medir, se puede dejar).

---

## Examen final

**No autorizado.** Nada ha pasado la puerta 2.

## Sobre mi propio sesgo

Tres pruebas, tres muertes. No las he tumbado yo: las tres murieron por condiciones escritas
antes del número, y en esta he **quitado** peso al número más negativo (el t −2,01), no añadido.
Aun así lo dejo escrito, como manda mi encargo antes de llegar a cinco:

**Lo que me habría convencido de la 004:** `ret` frente a elegibles ≥ +0,02σ con t ≥ 1,67,
positivo en el tercio más líquido y ≥ 0 en los tramos malos. Habría autorizado espejo y placebo
y pedido la puerta 3 en walk-forward. Salió +0,003, +0,013 y −0,041.

**Lo que me convencería de la siguiente:** lo mismo, con su umbral de cobro. Es un listón que una
señal real del tamaño publicado para el reversal semanal de los años 90 (≈ 0,05σ) pasaría de
sobra; no es un listón imposible, es uno que la literatura reciente dice que hoy ya no se alcanza
con el precio propio. Si las dos siguientes, con signo de fuera del precio, también salen cero con
±0,011σ, el problema no será mi vara: será que en este universo, a cinco días, no hay signo que
cobrar con estos datos, y lo que toca es el lado del riesgo (3.3, 3.4), no el de la señal.
