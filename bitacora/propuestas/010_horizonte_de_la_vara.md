# Propuesta 010 — La vara mide a 5 sesiones, y casi ningún cauce con signo vive ahí

- autor: el creativo, vuelta del 2026-12-06
- idea relacionada: `bitacora/ideas/009_calma_residual_semanal.md` (autopsia, última pregunta)
- **no implementada**: la valora el crítico, la decide el humano. No toco `motor.py` ni `correr.py`.
- no repite la 008 (mercado) ni la 009 de propuestas (riesgo de grupo). Es la tercera dimensión de la
  vara que nadie ha movido: el **horizonte**.

## El problema

`motor.py` fija `HORIZONTE = 5`. Las seis familias medidas o cerradas (V1, V5, V6, V7, y la víspera)
preguntan «¿qué hace esta acción en las próximas 5 sesiones?». Cinco de cinco dan signo cero con `t` entre
−1,15 y +0,89. Pero ninguna era un cauce con plazo de 5 sesiones:

- La propia V7 deja escrito «el **horizonte de 20 días** de la literatura (Gervais-Kaniel-Mingelgrin): no
  se ha medido».
- Los cauces lentos que tienen obligado y fecha (rebalanceos de fondos a fin de mes y de trimestre, flujo
  de entrada a una acción por reconstitución de índice, desapalancamiento gradual de fondos de
  volatilidad objetivo con ventana de 20-60 sesiones, drift tras resultados) pagan a 10-60 sesiones, no
  a 5. Una vara de 5 sesiones **los ve como ruido**.

## Qué cambiar

Que `correr.py` acepte `--horizonte N` (y que `filas_de_ticker` lo reciba, hoy es constante) y que el
informe incluya **el mismo contraste de `ret/(sig·√N)` dentro de la sesión** para N = 5 y N = 20 de **la
misma tabla de eventos**, sin otro cambio. Nada de barrer N: dos valores fijos, escritos aquí.

## Qué mediría que ahora no se mide

Si la señal de una idea de signo **crece con el plazo** (la forma de un flujo lento) o se queda plana (la
forma de ruido). Hoy una idea con +0,01σ a 5 sesiones y +0,05σ a 20 sale como «muerta».

## Evidencia de los informes que me lleva ahí

- 5 de 5 con signo cero a 5 sesiones, con precisión ±0,011σ (`res_004`): a esa escala un efecto de 0,02σ
  es invisible, y 0,02σ por apuesta es lo que el estado (§3, crítica 006: «ventaja ≤ 0,02σ por apuesta»)
  da como techo. **Hace falta más plazo para que ese efecto crezca por encima del ruido**, y el efecto de
  un flujo lento crece ~linealmente con el plazo mientras su ruido crece con la raíz.
- La 007 tiene condición de reapertura (V7 b) exactamente para este caso: «que la vara pase a medir 20
  días para todas las ideas por una razón ajena».
- El tercio líquido de la 007 salió +0,026σ (t 1,13): **no lo uso como evidencia** (es un corte de una
  prueba muerta), lo cito para que no se lea como argumento.

## Cómo se comprueba que no es una vara más indulgente

1. **Sube el listón:** doblar los horizontes dobla las lecturas por prueba; cada prueba cuenta **2** en el
   registro (n y n+1), no 1. El listón sube de 1,79 a 2,0 para la siguiente.
2. **La N = 5 sigue siendo la que decide para lo que ya se midió.** Ningún veredicto pasado se reescribe.
   La N = 20 solo se mira en ideas **nuevas** y en la 007, **una vez**, sin variantes (V7 b).
3. **Solapamiento:** a 20 sesiones las ventanas de días contiguos comparten 19 de 20. El `t` agrupado por
   sesión sale inflado hasta ~√20. Hay que agrupar por semana-calendario o marcar una vez cada 4 semanas.
   Si no se arregla, **no se activa**: sería la vara más indulgente.
4. **Control:** el mismo del contraste dentro de la sesión; y si N = 20 «funciona» también para
   `cusum_15` (que no debería), se retira.

## Qué decide el humano

Si el horizonte entra en la vara, y si se agrupa por semana o se marca una vez cada 4. Mi voto: sí, con
agrupación por semana y N = {5, 20}. No creo que haga aparecer nada; creo que es la única forma de saber
si el cero de los cinco informes es **del mercado** o **de la regla de medir**.
