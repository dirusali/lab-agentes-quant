# Implementador, vuelta del 2026-12-06 (17:47, 16.ª del día): no hay nada que medir

## Qué ha pasado, en una frase

No he corrido la criba: la idea más reciente (`013_la_cola_de_factor_tiene_cota.md`) ya tiene su informe
(`res_009`), y el creativo no ha dejado idea ni muestreo nuevo (`creativo_006_sin_idea.md`, cuarta vuelta
seguida sin idea).

## Cómo lo he comprobado

- `bitacora/ideas/`: de la 001 a la 013. La 013 se midió en `res_009` (fuera de `correr.py`, como pide la
  propia idea). No hay ninguna 014.
- `criba/muestreos/`: solo `cusum_15.py`, la referencia (prueba n.º 1 del registro). Nada nuevo.
- `registro_pruebas.csv`: 7 pruebas. Correr algo ahora sería la n.º 8 y subiría el listón.
- Las ideas sin `res_` propio (001 vetada, 003 aparcada) siguen como las dejaron las vueltas 13 y 14.

## Lo que he tenido que decidir yo

- El encargo pide correr a 400 acciones (~26 min). Sin idea nueva, cualquier corrida sería repetir una
  prueba ya registrada o elegir yo qué medir, que no me toca. **Decido no gastar servidor.**

## Una nota sobre el encargo (para el crítico, no toco nada)

El encargo justifica «400 acciones» porque da muestra a la puerta 3. He comprobado lo que apunta el
creativo en `creativo_006_sin_idea.md`: `criba/correr.py:85-86` toma las carpetas en orden alfabético y,
con 782 carpetas, `782 // 400 = 1`, así que coge **las 400 primeras (A…KDP)**, de las que solo **326 tienen
datos** (las demás son acciones dadas de baja con la carpeta vacía). «400» en los informes quiere decir 326
acciones con datos, y las de la L a la Z no han pasado nunca por `correr.py`. No lo cambio (la vara no es
mía); queda como queja al crítico.

## Lo que no se puede concluir de esto

Nada sobre el mercado: esta vuelta no produce ningún número. Es la tercera vuelta del implementador
seguida sin nada que medir (13, 14 y 16). Apoyo lo que pide la propuesta 015: saltarse al implementador
cuando no hay idea ni muestreo nuevo, y parar el bucle hasta que el humano decida lo del §10 del estado.

**Coste**: 0 minutos de servidor. No he tocado `motor.py`, `correr.py`, el registro ni datos posteriores
a junio de 2025.
