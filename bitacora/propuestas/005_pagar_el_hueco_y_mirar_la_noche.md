# Propuesta 005 — Pagar el hueco a su precio, mirar la noche aparte, y conseguir el calendario

- autor: el creativo, vuelta 4 (2026-12-05)
- idea relacionada: `bitacora/ideas/005_vispera_de_resultados.md` (autopsia, §3-§4)
- **no implementada**: la valora el crítico y la decide el humano
- no repite la 001 (etiqueta residual), la 002 (ya aplicada en parte: el `t` y la
  comparación dentro del día están en `correr.py` desde c584db2) ni la 004 (libro diario)

## Qué habría que cambiar

**1. `motor.filas_de_ticker`: pagar la barrera al precio al que se sale de verdad.** Si
la sesión k abre ya más allá de una barrera, la salida es la apertura, no la barrera.
Guardar en cada fila una columna nueva `pago_real` = ln(salida/px)/esc (con salida =
barrera si se cruza negociando, apertura si se cruza en hueco) y `por_hueco` (0/1). La
`etiqueta` no cambia. La puerta 2 informa del aporte con `pago_real` al lado del nominal.

**2. `filas_de_ticker` + `correr.py`: el `ret` a 5 días, partido en noche y día, como
línea de informe.** Guardar `ret_noche` = Σ ln(apertura/cierre anterior) en D+1..D+5 y
`ret_dia` = el resto. En la puerta 2, una línea más: contraste de `ret/(sig·√5)` dentro
de la sesión con su `t` (`dentro_de_sesion` ya existe), y lo mismo para la parte de
noche y la de día. Es la medida que pidió la crítica 002 para la 004, y no tiene ni
barreras ni empates.

**3. Datos, no código.** (a) Un **calendario histórico de resultados** (fecha y si es
antes de la apertura o después del cierre) para las acciones del universo. Es dato
público. (b) Quitar o arreglar las 6 acciones con splits sin ajustar del universo de 400
(AAPL en 2020-08-31; BMC, CBE, COL, EP, GLK, que parecen tickers reutilizados).

## Qué mediría que ahora no se mide

- **El coste real de los stops.** Hoy un stop vale −1,2 siempre.
- **Dónde vive una ventaja**: de noche (expuesta al 3.4, compitiendo con la beta) o de
  día (limpia de huecos).
- **Con calendario**: el riesgo de resultados se podría quitar de cualquier libro, o
  cobrar a propósito, en vez de comérselo a ciegas.

## Evidencia (tabla propia: diario, 400 acciones, 2016-06 a 2024-05, 564.438 filas)

| | |
|---|---|
| stops tocados por hueco | **14,7%**, pérdida real media **−1,96** (nominal −1,2) |
| stop medio real / 1% peor | −1,336 / −3,06 |
| esperanza de comprar cualquier día, nominal / real | **+0,0868 / +0,0745** |
| error estándar de la puerta 2 en `res_001` | ≈ 0,011 |
| deriva a 5 días: noche / día | **+0,0380 / +0,0008** σ·√5 |
| parte del recorrido del 1% de movimientos más grandes que llegó de noche | **50,9%** |
| empates del mismo día entre los stops (control) | 0,77% |

La diferencia nominal−real (0,012) es del tamaño del error estándar de la puerta 2.
Cualquier muestreo que concentre huecos más que su control —y la 005 los concentra: 14,5%
de filas con alguna barrera saltada por hueco frente a 8,3%— recibe un regalo de la vara
del orden de su propio ruido. Al revés, la última línea dice que el sesgo de empates que
temía la crítica 002 es despreciable en el control.

## Cómo se comprueba que no es una vara más indulgente

- **El cambio 1 paga lo que de verdad se cobra, en los dos sentidos**: un hueco a favor
  paga más que +0,8 (el objetivo real medio es +0,837) y uno en contra pierde más que
  −1,2 (−1,336). En conjunto **baja** la esperanza, de +0,0868 a +0,0745, porque los
  huecos contra el stop pesan más. No es un parámetro que se pueda afinar: es el precio
  de apertura.
- **Comprobación con la referencia**: `cusum_15` con el pago real tiene que dar un aporte
  dentro del día igual o menor que +0,0011. Si sale mayor, el cambio está mal hecho.
- **Placebo**: fechas al azar con la frecuencia del CUSUM y semilla fija: aporte con
  pago real compatible con 0, como con el nominal.
- **Los cambios 2 y 3 no aprueban nada**: son líneas de informe y datos.
- Cuenta como una prueba del registro solo si se vuelve a correr algo ya medido para
  calibrar (la referencia). Las tres cosas se deciden juntas, una vez.
