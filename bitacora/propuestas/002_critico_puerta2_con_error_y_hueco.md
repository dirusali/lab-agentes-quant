# Propuesta 002 — La puerta 2 sin error estándar, y el stop que siempre se cumple

- autor: el crítico, vuelta 1 (crítica 001)
- **no implementada**: el crítico no toca el motor. Decide el humano.
- complementa la propuesta 001 del creativo (vara residual, con signo y por tramos)

## Qué cambiar, por orden de importancia

1. **`t` agrupado en la puerta 2.** Hoy `correr.py` aprueba si `aporte > 0,005` sin
   error estándar. Propuesta: pago por fila = `+tp` / `0` / `−sl` según la etiqueta,
   regresión del pago sobre `[1, evento]` con `ols_agrupado` (ya existe) y exigir
   `aporte > 0` **y** `t > listón(n)`. Así el listón, que hoy solo se imprime, por
   fin decide algo.
   *Por qué:* el pago tiene una desviación de ~0,9σ. Con ~500 sesiones efectivas,
   el error estándar es de ~0,04, y el umbral actual es una décima parte del ruido.
2. **Pago con hueco.** Cuando la apertura del día ya está más allá del stop, la
   pérdida es `apertura/px − 1` en sigmas, no `−sl`. Lo mismo, a favor, con el
   objetivo. Que la puerta 2 dé las dos esperanzas, la de barrera fija y la de
   hueco, y decida con la de hueco.
   *Por qué:* es el mecanismo 3.4 (NVDA). Hoy la vara premia sin querer a las ideas
   cuyo riesgo está en la noche.
3. **Control de la misma sesión.** El aporte se calcula contra las acciones sin
   evento **del mismo día** (efecto fijo por fecha), no contra todos los días sin
   evento. Quita el mercado del día y el desajuste de régimen entre eventos y
   control, sin depender de la beta. Más barato que la etiqueta residual de la
   propuesta 001; se pueden tener las dos.
4. **Partir la puerta 2 por tramos.** Ya lo pide la propuesta 001 y lo exige el
   estado (§8).
5. **(Menor) Horizonte declarado por el muestreo.** Que un muestreo pueda declarar
   `HORIZONTE` (1, 2 o 5), fijado antes de medir y apuntado en el registro. Un
   efecto de un día no se ve con barreras a 5 días. Cada horizonte distinto cuenta
   como prueba aparte.

## Cómo se comprueba que no es una vara más blanda

- Los cambios 1 y 2 solo pueden **endurecer** la puerta: añaden una condición y
  empeoran las pérdidas. No hace falta placebo para eso.
- Para el 3 y el 5, los mismos placebos de la propuesta 001: 20 muestreos al azar
  con semilla fija. Con la vara nueva no pueden pasar la puerta 2 más del 5% de las
  veces, y `cusum_15` tiene que seguir fallando.
- El cambio de vara cuenta como **una** prueba en el registro y se hace una vez.
