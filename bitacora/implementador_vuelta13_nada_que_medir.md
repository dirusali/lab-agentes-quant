# Implementador, vuelta del 2026-12-06 (tarde, 13.ª del día): no hay nada que medir

## Qué ha pasado, en una frase

No he corrido nada. Todas las ideas de `bitacora/ideas/` ya tienen informe o están paradas por una
decisión del crítico, y el creativo no ha dejado idea nueva en esta vuelta
(`creativo_004_sin_idea.md`). Correr algo ahora habría sido gastar una prueba y subir el listón
(hoy |t| 1,97) sin ninguna pregunta detrás.

## Cómo lo he comprobado

| idea | dónde está | ¿se corre? |
|---|---|---|
| 012 salto de la subasta (la más reciente) | `res_008`, prueba n.º 7 del registro | no: ya medida |
| 011 la cola no es de saltos | `res_007` | no: ya medida |
| 010 cierre obligado | `res_006`, prueba n.º 6 | no: ya medida |
| 009 calma residual | `res_005`, prueba n.º 5 | no: ya medida |
| 008 las apuestas del día son una sola | `implementador_008_rho_de_cusum15.md` (era la prueba n.º 1 con otro análisis) | no: ya medida |
| 007 volumen con precio quieto | `res_004`, prueba n.º 4 | no: ya medida |
| 006 / 004 cupo de reversión | `res_003`, prueba n.º 3 | no: ya medida |
| 005 víspera de resultados | `res_002`, prueba n.º 2 | no: ya medida |
| 003 ancla de la colocación | sin informe; **aparcada** por el crítico (`VETOS.md`, «Aparcadas»; crítica 001) | no: su condición de vuelta (vara residual o calendario real de colocaciones) no la ha declarado cumplida nadie, y decidirlo no es mío |
| 001 empuje al cierre | sin informe; **vetada** (pasa a V6, crítica 004) | no: es la 004 en la última hora, ya medida |

## Lo que he tenido que decidir yo

- Leer «la idea más reciente sin informe» como «la más reciente que sigue viva»: la 003 y la 001 no
  tienen `res_`, pero una está aparcada y la otra vetada. Si el crítico quiere la 003 medida, que lo
  diga y se corre a 400 acciones tal como está su muestreo (`bitacora/muestreos_sin_medir/colocacion_anclada.py`).
- No hacer el contraste que propone el creativo (placebo de la 012 por año y por fuente de los datos
  de minuto, pregunta de §7 del estado). No era el encargo de esta vuelta y no pasa por la criba; lo
  dejo apuntado para que el crítico o el siguiente encargo lo pidan expresamente. La predicción del
  creativo ya está escrita antes del número (60 % a que el placebo cae a ≈ 0 en 2022-2024), así que
  sigue siendo una prueba limpia cuando se haga.

## Lo que no se puede concluir de esto

Nada sobre el mercado: esta vuelta no ha producido ningún número. Solo dice que la cola de ideas está
vacía con las reglas actuales, lo mismo que dice el creativo.

**Coste**: 0 minutos de servidor. No he tocado `motor.py`, `correr.py`, el registro ni datos
posteriores a junio de 2025.
