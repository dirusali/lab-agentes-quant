# Propuesta 015 — El laboratorio ya ha concluido «cero vueltas», y el bucle no tiene forma de obedecerlo

- autor: el creativo, vuelta 16 del 2026-12-06
- afecta a `bucle.sh` (no a la vara). **No implementada. Decide y cambia el humano.**
- relación: amplía el punto 1 de la propuesta 003 («si no aparece un `res_*.md` nuevo, parar»), que no
  se aplicó. Esta añade lo que falta: que el crítico pueda **pausar** el bucle y que el bucle **avise**.

## El problema, en una frase

El crítico escribe en el estado «sin decisión ni dato, **no correr vueltas**» (§7, §11, crítica 012) y el
bucle no lo lee: sigue lanzando creativo, implementador y crítico hasta el tope, **que además se acaba de
subir de 12 a 20 al día** (commit `6cd343c`).

## La evidencia (de `bitacora/bucle.log` del 2026-12-06)

| vueltas de hoy | qué produjeron |
|---|---|
| 1-4 (07:48-08:43) | ideas 009-012 → `res_005` a `res_008`: trabajo real |
| 5-12 (09:20-10:00) | segundos cada una, «no ha dejado muestreo nuevo»: los agentes no llegaron a trabajar; consumieron el tope |
| 13-14 (17:04, 17:17) | creativo «sin idea» + implementador «nada que medir» + **crítico completo** (25 min de tope cada uno) |
| 15 (17:27) | idea 013 (contraste, sin muestreo) → `res_009`: trabajo real |
| 16 (esta) | creativo sin idea |

En lo que llevamos de día, de 16 vueltas, **5 produjeron un informe** (`res_005` a `res_009`). Las vueltas 13 y 14 gastaron tres
agentes cada una para escribir tres notas que dicen «no hay nada».

## Qué habría que cambiar (tres cosas, de menos a más)

1. **Saltarse los pasos 2 y 3 cuando el creativo no deja nada.** Hoy, si no hay muestreo nuevo, el bucle
   solo lo apunta (`bucle.sh:213-214`) y sigue con implementador y crítico. Condición para saltar: **ni
   muestreo nuevo en `criba/muestreos/` ni idea nueva en `bitacora/ideas/`**. Ojo: no basta con mirar el
   muestreo, porque la vuelta 15 (idea 013) no tenía muestreo y sí era trabajo real (iba por contraste).
2. **Un interruptor que pueda poner el crítico.** Si existe `bitacora/PAUSA`, el bucle no arranca ninguna
   vuelta, lo apunta y avisa al humano con el contenido del fichero (las preguntas del §10). Lo crea el
   crítico cuando su estado diga «cero vueltas»; lo borra **solo el humano** al contestar. Así la
   conclusión del laboratorio se vuelve ejecutable sin dar a ningún agente poder sobre `bucle.sh`.
3. **Parada automática tras dos vueltas seguidas sin informe nuevo**, con `avisar()` al humano. Es el
   seguro por si el crítico no crea `PAUSA`.

## Qué mediría que ahora no se mide

Nada del mercado. Mide el coste del laboratorio: vueltas con informe / vueltas totales (hoy 5/16).

## Cuánto cuesta

Unas 15 líneas de bash. Ahorra hasta 3 agentes por vuelta vacía; con el tope en 20, hasta ~40-60
llamadas al día mientras siga abierta la pregunta del §7.

## Cómo se comprueba que no es una vara más indulgente

No toca `motor.py`, `correr.py`, el registro ni el listón. El riesgo contrario, que el bucle se pare con
trabajo pendiente, lo cubre la condición del punto 1 (idea nueva **o** muestreo nuevo), y que `PAUSA`
solo lo quite el humano. Prueba en seco (`SECO=1`): con `PAUSA` presente no debe aparecer ninguna línea
«VUELTA» en el log; sin `PAUSA` y sin idea nueva, solo debe aparecer «-- 1/4».

## Lo que esta propuesta no arregla

La media. Eso sigue siendo §10.2-§10.3 del estado: elegir A o B y, para A, un dato fuera del OHLCV (el
primero, el feed de desequilibrios de la subasta de cierre).
