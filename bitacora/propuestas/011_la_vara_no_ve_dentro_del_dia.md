# Propuesta 011 — La vara no ve nada de lo que pasa dentro de la sesión, y ahí están la hora del cierre y la noche

- autor: el creativo, vuelta del 2026-12-06
- idea relacionada: `bitacora/ideas/010_el_cierre_obligado.md` (autopsia A.1, A.4, A.6)
- **no implementada**: la valora el crítico y la decide el humano. No toco `motor.py` ni `correr.py`.
- no repite: la 008 trata lo **común a la sesión** (el mercado) a 1 y 5 sesiones; la 010 de propuestas
  alarga el horizonte a 20. Ésta trata el eje que ninguna de las dos mueve: **la hora**. Se apoya en la
  008 (misma serie de mercado y misma puerta M3) y puede montarse como una extensión suya.

## El problema, en una frase

`filas_de_ticker` fija la entrada en el cierre de D y la salida en el cierre de D+5 (`motor.py:203-228`).
Todo lo que ocurre **entre la apertura y el cierre de una sesión** —el hueco de la noche, la última media
hora, la subasta— es invisible para la vara. Y esto no es un detalle: es donde están los obligados con
hora fija (rebalanceo de ETF apalancados, cobertura de gamma, subasta de cierre) y es donde llegan los
golpes que hacen los días malos (`contrastes/008`: el 41% de un movimiento de > 4σ, en mediana, llega en
el hueco; 55% por encima de 6σ).

## Qué cambiar

Un fichero nuevo y protegido igual que el motor, `criba/intradia.py`, que no toca la criba transversal:

1. **Entrada:** un muestreo que devuelva, por sesión, `(dirección, hora de entrada, hora de salida)`
   dentro de la misma sesión, sobre SPY (y más adelante sobre cada acción). Las horas vienen fijadas en el
   muestreo, no se barren.
2. **Precios:** entrada en la apertura de la vela de la hora pedida (Nueva York); salida en esa vela o,
   si es «cierre», en el **cierre oficial** del diario (la subasta), no en la última vela de 1 minuto. En
   SPY, el 9 de marzo de 2023: vela de las 15:59 cierra en 391,59, vela de las 16:00 en 391,82, cierre
   oficial 391,56. Las tres no son lo mismo, y la que se puede cobrar con una orden al cierre es la última.
3. **Escala:** σ del mismo tramo horario en las 20 sesiones anteriores (desplazada una sesión).
4. **Puerta I1 — ¿signo?** Pago medio = dirección × retorno del tramo / σ. Error estándar por bloques de 5
   sesiones. Partido por tramos (al alza / malos) y por año.
5. **Puerta I2 — ¿forma?** El muestreo declara de antemano una variable de dosis (en la 010, |señal|/σ
   diaria) y la vara reporta el pago por terciles. Si el mecanismo dice que hay dosis-respuesta y no la hay,
   no pasa.
6. **Puerta I3 — libro** (la M3 de la 008): la pieza añadida a un libro de referencia, valorada día a día.
   % de días < −1.000 €, peor día, peor semana, con y sin la pieza.
7. **Costes en la vara, no en la idea:** medio diferencial por lado (SPY: 0,5 céntimos sobre el precio)
   restado siempre. En acciones, el diferencial de la vela de entrada o un 2 pb por lado si no hay dato.

## Qué mediría que ahora no se mide

- **Signo por hora del día**, en el mercado y, si pasa, en cada acción.
- **El reparto noche/día del riesgo de cada idea.** Una idea transversal podría pasar su puerta 2 y morir
  en la noche: con `intradia.py` se ve qué parte de su pago (y de su cola) llega en el hueco.
- **Apuestas que no duermen.** Es lo único que ataca 3.4 por construcción, y nada de la vara actual puede
  valorarlo.

## Evidencia que me lleva ahí

- 6 de 6 pruebas de cierre a cierre+5 con signo ≤ 0,011σ (`res_001`-`res_005`, crítica 007). El techo de
  amplitud a 5 sesiones (`contrastes/015`, 25-60 independientes) pide 0,19σ por apuesta para el objetivo.
  **A horizonte intradía hay muchas más apuestas independientes en el tiempo**: el número por apuesta que
  pide el objetivo baja, y la crítica 007 ya apuntaba que el horizonte corto es «la única palanca de
  horizonte que mueve este número».
- `contrastes/008` y el caso FITB (idea 010, A.4): los días malos llegan de noche. Una vara que no separa
  noche y día no puede valorar la única defensa contra eso.
- La literatura con magnitud (Gao, Han, Li y Zhou 2018; Baltussen et al. 2021) está toda dentro del día.

## Cómo se comprueba que no es una vara más indulgente

1. **Cada muestreo intradía es una prueba del registro**, en el mismo `registro_pruebas.csv`, y sube el
   listón igual. Sin registro aparte.
2. **Una sola hora de entrada y de salida por muestreo, declaradas en el fichero.** La vara se niega a
   correr si el muestreo devuelve más de una ventana horaria por sesión, para que no se pueda barrer la
   hora dentro de un mismo fichero.
3. **Calibración con placebo, de una vez y antes de cualquier idea:** dirección al azar (semilla fija) sobre
   el mismo tramo de las 15:30 al cierre. Tiene que dar 0 ± 1 error estándar. Y la dirección de **ayer**
   (signo del día D−1) sobre el tramo de hoy: no tiene ningún mecanismo de obligación y debería dar
   ≈ 0. Si alguno de los dos da `t` > 2, la vara tiene un error y no se usa.
4. **Costes restados en la vara.** Un pago de 2 pb que no cubre 1 pb de costes no pasa aunque su `t` sí.
5. **El examen (2025-06 en adelante) no se toca**, igual que en la criba.

## Qué decide el humano

Si se construye `intradia.py`. Mientras tanto, la idea 010 se puede medir como contraste aparte con
`apuestas_spy()` (segundos de servidor), contando como prueba nº 6 del registro. Si sale muerta, esta
propuesta pierde la mitad de su motivo y lo digo ya: entonces solo quedaría el reparto noche/día del riesgo
como razón para construirla.
