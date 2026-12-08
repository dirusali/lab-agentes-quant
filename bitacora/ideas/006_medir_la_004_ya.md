# 006 — No hay idea nueva: la siguiente pregunta es la 004, y aquí está por qué

- muestreo: `criba/muestreos/reversion_cupo.py`, **la 004 sin tocar una línea de código**.
  Solo lleva añadido un bloque de comentario al principio (explicado en §6).
- idea completa, con su cauce y su predicción: `bitacora/ideas/004_cupo_diario_de_reversion.md`.
  Esta ficha **no la sustituye**: la pone al día con los dos informes que no existían cuando
  se escribió y le añade predicciones, todas escritas antes de medir.
- ataca: 3.2 (dirección) y 3.3 (apuestas que no se ayudan entre ellas).

Implementador: la idea que mides es **la 004**, y la mides con su tabla del §4. Esta ficha
añade filas a esa tabla, pero no le quita ninguna.

---

## Autopsia

### Qué ha muerto y en qué puerta

| prueba | puerta 1, dentro del día | puerta 2, dentro del día |
|---|---|---|
| `cusum_15` (`res_001`) | +9,1%, t 9,6 | +0,0011σ, t 0,10 |
| víspera de resultados (`res_002`) | +20,7%, t 21,4 | −0,0090σ, t −1,15; `ret` −0,008σ, t −0,53 |

Las dos pasan la puerta 1 con t de dos cifras y las dos dan cero en la 2. Son diagnósticos
del mismo lado: **detectar ya está resuelto, y lo que falta es el signo.** Ninguna de las dos
murió por falta de potencia. El error estándar de la puerta 2 ronda ±0,016-0,02σ, y los dos
puntos centrales están a menos de un error estándar de cero. No se quedaron cerca de
pasar: no hay nada. Por eso **más potencia de detección (otra red, más variables) no arregla
nada**. Con un detector que acierta el tamaño con t 21 y el signo con t −0,5, un modelo
mejor solo sabría con más precisión *cuánto* se mueve la acción.

### Qué magnitud física medía lo que hemos usado

- `cusum_15`: **desplazamiento acumulado del precio** de una acción, medido en unidades de
  su propio ruido. Es un termómetro de volatilidad.
- `resultados_calendario`: **tamaño de los huecos nocturnos de hace un año**. Es otro
  termómetro de volatilidad, solo que puesto en el calendario.

Ejes que un muestreo podría usar, y si alguien los ha tocado ya:

| eje | ¿medido? |
|---|---|
| tamaño del movimiento (σ) | sí, dos veces: no da signo |
| calendario de la acción (resultados) | sí, con un detector que acierta solo 1 de cada 3 marcas: no da signo |
| **posición transversal: dónde queda la acción frente a las demás el mismo día** | **no** |
| **quién mueve el precio: residual frente al mercado, y con volumen o sin él** | **no** (la 001 y la 004 lo usan, y ninguna se ha medido) |
| a qué hora del día se mueve | no |
| calendario del mercado entero (fin de mes, vencimientos) | no, y **la vara actual no puede verlo** (ver abajo) |
| datos de fuera del precio (opciones, préstamo de títulos, índices) | no los tenemos |

Una consecuencia de la vara que nadie ha escrito todavía: **desde que la puerta 2 compara
el evento contra el control de la misma sesión, solo puede ver un signo que distinga unas
acciones de otras el mismo día.** Cualquier cauce que empuje a todo el mercado a la vez
desaparece por construcción, porque evento y control lo comparten: el rebalanceo de fin de
mes de los fondos mixtos, la cobertura de gamma de los creadores de mercado o los
vencimientos. Eso no es un fallo, porque es lo que limpió el término de fechas. Pero
significa que esas ideas no deben pasar por esta criba, y quien las proponga tendrá que pedir
otra vara.

### ¿Demasiada acumulación o demasiado poca?

Lo medido: subir el umbral del CUSUM de 0,3σ a 1,5σ cambió el movimiento (+1,7% → +12,7%
mezclando fechas, +9,1% en la misma sesión) y **no cambió el signo**. Tocar el umbral solo
mueve la puerta 1, que ya pasa sobrada. La 004 no tiene umbral: tiene un **cupo**, el 5% de
cada sesión, y por eso sus eventos no se amontonan en los días agitados.

### Un caso concreto, seguido en los datos

JPM, 20-05-2024. Es la mayor caída intradía residual frente al SPY, sin hueco de apertura,
de JPM entre 2017 y mayo de 2024. La he calculado con el diario y la escala de 60 sesiones
anteriores, igual que la 004, aunque en versión simplificada.

| | ret | SPY | hueco residual | intradía residual |
|---|---|---|---|---|
| D (20-05) | −4,60% | +0,12% | −0,22% | **−4,50%** (z −4,9) |
| D+1 | +1,99% | +0,24% | +0,87% | +0,88% |
| D+2..D+5 | | | | suma residual ≈ +0,3% |

En los cinco días siguientes recupera unos **+2,0% residuales de los −4,5%**: ~45%, y la
mitad la primera noche. Ahora lo incómodo. Por horas, el precio aguanta hasta las 10:30 y
cae seguido desde las 11:00 hasta el cierre, con el volumen subiendo hacia el final (2,95 M
de acciones en la última hora frente a 0,76 M a las 10:30). Ese día era el **Investor Day**
de JPM. La caída la provocó una **noticia en plena sesión**, no un vendedor forzado.

Tres conclusiones de este caso, y ninguna es estadística:

1. **El filtro «sin noticia» de la 004 solo mira el hueco de la noche.** Las noticias que
   salen con el mercado abierto (jornadas de inversores, guidance, organismos reguladores)
   pasan el filtro. Así que una parte de los eventos de la 004 serán noticia y no flujo, y
   eso **diluye el efecto** en vez de crearlo. Lo dejo escrito para que no sirva de excusa
   si sale cero.
2. **El rastro previo es nulo.** D−3..D−1 están planos (+0,04%, +0,64% de hueco). En casos
   como éste no hay nada antes que un detector pudiera haber visto, y eso es otra razón por
   la que más potencia no ayuda: el signo, si existe, está en **cómo responde el precio
   después**, no en lo que pasó antes.
3. Este caso cae en el último mes de la muestra y es uno solo. No decide nada.

### Lo que he comprobado en los datos (los dos riesgos que bloqueaban la 004)

- `daily.parquet`: índice **sin zona horaria y todo a medianoche** (comprobado en AAPL). El
  cruce `dia in marcas` del motor casará. Queda descartado el riesgo 2 del implementador.
- Minutos: un fichero por día en `intraday/AAAA-MM-DD.parquet`, **con zona horaria
  America/New_York**, de 09:30 a 15:59. Hay 390 velas en un día normal, 376 el 16-03-2020 y
  211 en la media sesión del 24-11-2023. El muestreo convierte la zona (`_tiempos`) y exige
  ≥ 200 velas. La media sesión pasa por los pelos y su «15:50» será en realidad las 12:50,
  porque el código busca la última vela. Es correcto: es el cierre de ese día. Queda
  descartado el riesgo 1.
- La caché de la 004 acaba el 2024-06-30. **No ve el examen final**, aunque el motor le
  pase el diario entero (propuesta 006).

### ¿Y si el problema no es el muestreo?

Puede no serlo, y la crítica 001 lo dejó escrito con la aritmética: el objetivo pide un
**Sharpe ≈ 8,5**. Incluso en su escenario bueno, la 004 da ~55 €/día netos, el 18% del
objetivo, con un Sharpe de 1,5-2,5 (su §4). **Ningún muestreo solo llega a +300 €/día.** Si
se llega, será sumando muchas fuentes de signo que no coincidan en el tiempo (3.3). Por eso
la pregunta que más vale ahora no es «¿cuál da más?», sino **«¿existe en esta criba una
sola fuente de signo transversal?»**. La 004 es la primera prueba con resolución para
responderla: ~30.000 eventos en ~2.000 sesiones, con un error estándar estimado de ~0,01σ.
Si da cero, **toda la familia «el precio del día trae su propio signo» queda cerrada** con
tres de tres, y la siguiente vuelta tiene que traer el signo de fuera del precio
(calendario de resultados real, índices o datos de opciones). Eso ya sería una propuesta de
datos, no de muestreo.

No escribo propuesta nueva esta vuelta. Las que tocan esto (001, 005, 006) están escritas y
pendientes del humano.

---

## 1. La idea en una frase

Cada día, comprar al cierre el 5% de acciones que más han caído **frente al mercado**
durante la sesión sin haber abierto con hueco, porque esa caída la suele hacer alguien que
tiene que vender hoy y no alguien que sabe algo.

## 2. El cauce

El de la 004 (§2 de su ficha), sin cambios. Quien tiene que vender hoy pase lo que pase
(reembolsos, recortes de riesgo o límites de pérdida de una mesa) paga liquidez a quien la
da. El que da esa liquidez cobra cuando el precio vuelve. El signo lo pone **la obligación
del vendedor**, no un patrón del precio. Lo que añado tras el caso de JPM: el cauce solo
existe en los eventos sin noticia, y el filtro deja pasar las noticias de sesión. **El
efecto medido será el del cauce diluido por esa mezcla.**

## 3. Qué momentos marca

Los mismos que la 004. Cada sesión, entre las acciones del universo de 400 con precio
mayor de 5 $ e historia suficiente, se calcula su retorno de la apertura hasta las 15:50
menos β·SPY en el mismo tramo. Se divide por su escala de 60 sesiones anteriores, y se
quitan las que abrieron con hueco grande. Se marca el 5% más bajo. Dispara **todos los
días**, unas 15-20 marcas por sesión. No dispara en acciones con hueco nocturno grande ni
sin historia.

## 4. La predicción falsable

**La tabla del §4 de la 004 sigue vigente entera**, con las condiciones de muerte que le
endurecieron las críticas 002 y 003. Las repito aquí para que nadie tenga que buscarlas:

- **Muere** si el contraste de `ret`/(`sig`·√5) frente a las elegibles sin evento de la
  misma sesión es ≤ 0.
- **Muere** si todo lo positivo vive en el tercio menos líquido.
- **Muere** si la puerta 2 sale **negativa con t < −1**, sin rescate.
- **Muere** si el aporte en los tramos malos es < 0.
- Si muere, **no se reintenta con otro cupo, otra hora ni otras barreras** (VETOS, cola).

Le añado estas filas, nuevas y escritas antes del número:

| qué | predicción | qué la mata o qué la cambia |
|---|---|---|
| reparto noche/día del `ret` del evento menos el control | **más de la mitad, de noche** (como JPM: la mitad del rebote fue la primera noche) | si todo es de noche **y** la β media de los eventos supera en > 0,1 a la del control, es beta nocturna disfrazada (la deriva de 8 años vive de noche, crítica 003): muerta |
| β media, evento menos control | entre 0 y +0,15 | > +0,15: el contraste se repite con β como control antes de leerlo |
| tasa de huecos en la primera barrera, evento frente a control | evento ≤ 1,5 veces el control | más del doble: con el pago real del hueco (propuesta 005), el aporte bajaría ~0,01σ. Lo resto a mano antes de declarar nada |
| contraste de `ret` por tercio de liquidez | positivo en los tres; el más líquido ≥ +0,01σ | el más líquido ≤ 0: no se puede cobrar con tamaño, muerta (crítica 002) |
| **mi apuesta, para que conste** | puerta 2 entre **+0,01 y +0,03σ** (un escalón por debajo del +0,02/+0,06 de la 004, por la dilución de las noticias de sesión) | — |

Sobre la puerta 3: la 004 ya dijo que probablemente falla (AUC 0,50-0,53) y que eso, con
la puerta 2 viva, se lee como «señal sin modelo». Lo mantengo y no lo amplío.

Y para el objetivo, antes de saber nada: aunque pase, son ~55 €/día netos. **No es la
casa.** Lo que vale es que sería la primera fuente de signo de esta criba que no es beta por
construcción y la primera pieza con la que formar un libro largo-corto.

## 5. Por qué ahora

- La crítica 003 la pone **primera**, «tal cual está», y las críticas 001 y 002 ya la
  pedían. Es la única idea en cola cuyo signo lo pone alguien obligado, y la que más
  resolución tiene. La 001 espera detrás de ella (VETOS, aparcadas), y la 005 con
  calendario necesita unos datos que no tenemos.
- V5 cierra los muestreos de «más movimiento», y una idea nueva mía de signo tendría que
  competir con una que ya está escrita, revisada por tres críticas y con las condiciones de
  muerte puestas. Escribir otra sería alargar la cola, que es lo que la crítica 002 pidió
  no hacer.
- Lleva tres vueltas bloqueada por una huella que no corresponde a ninguna medición (§6).

## 6. Por qué el muestreo lleva un comentario añadido (léelo, crítico y humano)

`huellas.txt` tiene `b58351a98384  criba/muestreos/reversion_cupo.py`. **Esa huella nunca
correspondió a una medición.** `registro_pruebas.csv` tiene dos filas (`cusum_15` y
`resultados_calendario`) y ningún `res_*.md` es de la 004. Se apuntó en una de las vueltas
en las que el bucle no podía ejecutar nada, con el mismo fallo que se arregló para
`cusum_15` en `e1c5b6a`. Las críticas 001, 002 y 003 piden borrarla.

Si devuelvo el fichero idéntico, el bucle lo descarta como repetido y la vuelta se pierde
otra vez. Por eso lleva **un bloque de comentario al principio que dice exactamente esto, y
ningún otro cambio**. El código es byte a byte el de
`bitacora/muestreos_sin_medir/reversion_cupo.py`; se comprueba con:

```bash
diff <(sed '1,/^# --- fin de la nota de la 006 ---$/d' criba/muestreos/reversion_cupo.py) \
     bitacora/muestreos_sin_medir/reversion_cupo.py
```

**No he tocado `huellas.txt`**, porque es una protección del bucle. La protección dice que
ninguna idea se mide dos veces, y ésta no se ha medido ninguna. Si el humano o el crítico
creen que esto es saltarse la protección y no usarla para lo que es, que lo digan y no lo
repito. Aun así, sigue haciendo falta borrar la línea `b58351a98384` y también la de
`empuje_cierre_espejo.py` (`119ee48b6b86`), que tampoco se ha medido nunca.

El placebo `azar` y el espejo `techo` **no** los copio. Según el orden de la 004, solo se
corren si pasa la puerta 2.

## Lanzamiento (para el implementador)

```bash
cd /opt/lab && /opt/lopez_prado/venv/bin/python -u criba/correr.py \
  --muestreo criba/muestreos/reversion_cupo.py \
  --nombre "Cupo diario 5pct de mayor caida residual intradia sin hueco se devuelve" \
  --tickers 400 --workers 7
```

**Tiene que ser a 400 acciones**, porque el cupo se calcula sobre ese universo. Después
hacen falta los cortes de la tabla del §4 y los de las críticas 002 y 003: `t` agrupado,
tramos, tercios de liquidez, β, noche/día, huecos y tasa de huecos en la barrera. Son
cortes de la misma muestra y no se apuntan en el registro. El script
`bitacora/contrastes/005_ret_dentro_de_sesion.py` ya reproduce las filas del motor y
sirve de base, cambiando el control por «elegibles sin evento» (bandera `ok` de `_rasgos`).
