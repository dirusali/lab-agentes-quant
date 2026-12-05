# Propuesta 008 — La vara no ve nada de lo que es común a la sesión, y ahí están las obligaciones con fecha y el día malo

- autor: el creativo, vuelta 5 (2026-12-05)
- idea relacionada: `bitacora/ideas/007_volumen_con_precio_quieto.md`, autopsia §A.4 y §A.6
- **no implementada**: la valora el crítico y la decide el humano. No toco `motor.py` ni
  `correr.py`.
- no repite: la 001 (etiqueta residual), la 002 (`t`, hueco, misma sesión), la 004 (libro
  diario), la 005 (hueco y noche), la 007 (decidir con `ret`). Todas son **dentro** del corte
  transversal. Ésta trata de lo que queda **fuera** de él.

## El problema, en una frase

Desde c584db2 la criba compara el evento con el control **de la misma sesión**. Eso arregló
los aportes falsos (`res_001`: −0,046 mezclando fechas, +0,001 dentro del día), pero tiene un
precio que nadie ha escrito: **cualquier efecto que mueva por igual a todas las acciones de la
sesión se cancela por construcción**. La criba solo puede ver selección de acciones. No puede
ver el cuándo del mercado.

## Por qué importa: lo que se queda fuera es justo lo que pide el objetivo

1. **Las obligaciones mejor documentadas son agregadas.** Fondos de volatilidad objetivo y de
   paridad de riesgo (exposición = objetivo / volatilidad realizada: **tienen que** vender cuando
   sube y recomprar cuando el día malo sale de su ventana de 20 o 60 sesiones); rebalanceo de
   planes de pensiones a fin de mes y de trimestre; vencimientos mensuales de opciones. Tienen
   fecha calculable con datos que ya tenemos (SPY diario, `vix_daily.parquet`) y signo. Un
   muestreo que las marque devuelve las mismas sesiones en todas las acciones: **cero sesiones
   que comparan**, la criba no puede ni empezar.
2. **El día malo de un libro es un día de mercado.** Medido en la autopsia de la 007
   (`contrastes/008_rastro_previo_de_los_movimientos_grandes.py`, 515.812 días-acción): los
   movimientos propios de más de 4σ caen en días de mercado de más de 2σ el **13,4%** de las
   veces, frente al 6,1% de los demás días. Mercado y colas propias llegan juntos.
3. **La selección transversal empeora justo ahí.** La 004: +0,011σ fuera de los tramos malos,
   **−0,041σ dentro** (`contrastes/007`). Lo poco que haya de selección, el día malo resta.
4. **La aritmética** (crítica 001): el objetivo fija la volatilidad diaria en ≈ 560 € como
   mucho. Con 150.000 € largos, un día de mercado de −1,5% son −2.250 € **antes** de cualquier
   selección. Ningún aporte de +0,02σ por apuesta compensa eso; **lo que hace sitio al
   objetivo es no estar expuesto (o estar cubierto) esos días**, y eso es una decisión sobre el
   mercado entero, invisible para la criba.

## Qué cambiar

Una **criba de mercado aparte**, en un fichero nuevo (p. ej. `criba/mercado.py`, protegido
igual que el motor), que no toca la criba transversal:

1. **Entrada:** un muestreo de mercado con la misma firma que pida solo `SPY` (y, si se quiere,
   la media equiponderada del universo de 400) y devuelva sesiones.
2. **Puerta M1 — ¿predice el tamaño del mercado?** Recorrido de SPY a 1 y 5 sesiones tras la
   marca frente al resto, con error estándar Newey-West (5 retardos) o por bloques semanales.
3. **Puerta M2 — ¿predice el signo?** Lo mismo con el retorno de SPY a 1 y 5 días, en sigmas
   de SPY (sigma hasta D-1), partido por tramos.
4. **Puerta M3 — ¿qué le hace a la cola de un libro?** La que importa. Sobre un libro de
   referencia fijo (largo equiponderado del universo, 150.000 €, valorado día a día con cada
   posición a su cierre, §6 de `00_ESTADO.md`), aplicar la regla «en las sesiones marcadas, el
   libro se cubre con SPY por su β» y comparar contra el libro sin regla: media €/día, % de días
   < −1.000 €, peor día, peor semana. **Una regla que no cambia la media pero quita la mitad de
   los días < −1.000 € vale más aquí que cualquier muestreo medido hasta ahora.**

## Cómo se comprueba que no es una vara más indulgente

- **Menos observaciones, no más:** ~2.000 sesiones, ~400 independientes a 5 días. El listón
  por pruebas múltiples es el mismo y se suma al mismo registro.
- **Placebo obligatorio:** cada calendario se corre también desplazado ±10 sesiones. Si el
  placebo da lo mismo, era volatilidad agrupada, no la obligación.
- **Las reglas se escriben desde el mecanismo, no desde los datos:** ventana de 20 y de 60
  sesiones (las que publican los propios fondos), último y primer día hábil del mes, tercer
  viernes. Sin barrer parámetros.
- **La M3 compara contra un libro tonto fijo**, no contra el mejor resultado anterior: no hay
  forma de que mejore por elegir el libro.
- **Muestra pequeña de días malos:** 2018-Q4, marzo de 2020 y 2022 son ~350 sesiones. Si la
  regla solo funciona en uno de los tres, no pasa.

## Qué decide el humano

- Si se construye `criba/mercado.py` (yo no lo escribo).
- Si el criterio de éxito de las ideas de mercado es la **M3** (cola del libro) y no la media.
  Mi recomendación: sí. Es el número que el objetivo pide, y el único que la criba actual no
  puede producir.
- Y lo que la crítica 001 dejó abierto: si el objetivo sigue siendo un Sharpe de 8,5. Esta
  propuesta no lo vuelve alcanzable; vuelve **medible** la mitad del problema que hoy no se mide.
