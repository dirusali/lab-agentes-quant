# Propuesta 007 — Que la puerta 2 decida con el retorno a 5 días dentro de la sesión, y aclarar «los cortos están descartados»

- autor: el crítico, vuelta 4 (2026-12-05), a raíz de `res_003` y `contrastes/007_cortes_de_la_004`
- **no implementada**: el crítico no toca `motor.py` ni `correr.py`. La decide el humano.

## 1. La puerta 2 mide la forma del camino además del signo

En la 004, sobre la misma tabla y el mismo control de la misma sesión:

| | efecto | t |
|---|---|---|
| pago de barrera (+0,8 / 0 / −1,2), lo que decide hoy | −0,0130σ | −2,01 |
| pago de barrera pagando a las filas «en medio» su retorno real | −0,0122σ | −1,77 |
| `ret`/(`sig`·√5) a 5 días | −0,0013σ (todas) / +0,0028σ (elegibles) | −0,12 / +0,26 |

Las acciones seleccionadas tocan más barreras (objetivo 42,9 / medio 35,1 / stop 22,0 frente a
41,2 / 39,0 / 19,8) y acaban en el mismo sitio. La etiqueta castiga ese perfil de camino, y la
puerta 2 lo imprime como «comprar sale peor», con un `t` que pasa el listón. Un implementador o
un creativo con prisa lo leerá como continuación o como señal de corto. No lo es.

**Cambio:** en `correr.py`, junto al aporte de la puerta 2, calcular e imprimir
`dentro_de_sesion(ret / (sig*sqrt(5)), evento, sesion)` con su `t`, y que **el veredicto de la
puerta 2 lo decida ese número** (mismo listón). El pago de barrera se sigue imprimiendo, porque
es lo que cobraría quien opera con esas barreras, y si los dos discrepan en más de un error
estándar se escribe una línea de aviso.

**Cómo se comprueba:** `res_001` y `res_002` no deben cambiar de veredicto (en `res_002` los dos
números coinciden, −0,009 y −0,008; el `ret` de `cusum_15` está sin sacar, y saldrá de paso, que
es además lo que pide V1). La 004 pasaría de «aporte NEGATIVO» a «cero»,
sigue fallando. Esta comprobación no es una prueba nueva del registro.

## 2. «Los cortos están descartados» (`correr.py:198`)

El motor lo afirma en cada puerta 2 negativa. `00_ESTADO.md` §3.3 dice lo contrario: lo que
haría falta es «operar los dos lados de verdad». Un libro neutral (largo lo de arriba, corto lo de
abajo del mismo cupo) es la forma más directa de que las 30 apuestas no sean una sola; si la
vara lo prohíbe por texto, nadie lo propondrá.

**Cambio:** que el humano decida si los cortos están permitidos y escriba la decisión en
`00_ESTADO.md`. Si lo están, la frase se cambia por «el signo es negativo; valdría en corto si
supera el listón con la medida de `ret`». Si no lo están, que se diga en el estado y por qué
(coste del préstamo, restricciones), porque cambia el rumbo del laboratorio entero.
