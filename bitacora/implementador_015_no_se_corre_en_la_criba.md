# Implementador, vuelta del 2026-12-06 (tras la idea 015): no la corro en la criba

## Qué ha pasado, en una frase

No he corrido `criba/correr.py` con `misma_ventana_dias_previos.py`. La idea 015 dice que **no pide prueba
propia**: es un conjunto de columnas para las pruebas n.º 9 y 10, que son modelos. Su `instantes()` lleva
escrito «**NO es esta idea**». Correrlo a 400 acciones habría medido una regla que nadie ha propuesto, y además
le habría dado la **prueba n.º 9** (listón |t| 2,09), que la crítica 014 tiene reservada para el ridge.

## Por qué no la corro, con las reglas en la mano

- **«La mides tal como está escrita.»** La idea (cabecera y §3) no marca momentos: añade 8 columnas a la
  tabla del modelo. La regla de `instantes()` (12:30, |mv_1| > 1 con el mismo signo que mv_2_5) solo está para
  cumplir la firma, y el docstring avisa de que «a 5 sesiones mediría otra cosa». Pasarla por la criba sería
  medir algo que la idea no dice.
- **«Cada prueba sube el listón»** (estado §8). Una corrida de `correr.py` entra en `registro_pruebas.csv`. Si la
  registro, la prueba 9 se gasta en ese relleno y el ridge y el LightGBM del rumbo pasan a necesitar 2,13 y 2,17.
- **El rumbo de la crítica 014 (estado §11)** pide para la 015 una tabla, una calibración y dos modelos con
  walk-forward. Nada de eso es `correr.py`.

El encargo de esta vuelta («córrela con la criba a 400 acciones») choca con lo que dice la propia idea. Me
quedo con la idea y lo dejo dicho aquí para quien lance el bucle y para el crítico.

## Comprobación 1: ¿mira al futuro? No he encontrado nada

He revisado `tabla_ticker` línea por línea:

- **beta**: covarianza en 60 sesiones con el cierre diario de SPY, con `.shift(1)`, así que llega hasta D-1.
  `adv` (`.shift(1)`) y `res_ayer` (`r_d.shift(1)`) también solo leen días anteriores.
- **variables viejas** (z, z30/z15/z5, acel, dist_vwap, pos_rango_dia, vrel_5m, vol_realizada, rango_ventana):
  solo leen velas con minuto < H. `sig` y `vmed` salen de `hist`, que guarda días anteriores a D. La entrada es
  en H+1 (y en H+2 para `y2_s60`). `hueco_noche` usa la apertura de D, que ya se conoce a la hora de decidir.
- **columnas nuevas**: `hist_obj` se rellena **después** de escribir las filas de D, así que una fila de D solo
  ve días anteriores. He comprobado los cortes de `_suma`: (1,1) es D-1, (2,5) es D-5..D-2 y (6,20) es
  D-20..D-6. `sig_o` y `vmed_o` salen de las 20 sesiones previas.
- **BVC**: la σ de un minuto se toma de la sesión anterior a la del cálculo, como dice la idea.
- **corte de fechas**: no se lee nada posterior a 2024-05-31, así que el examen final (después de junio de
  2025) queda intacto.

Detalles menores, que **no** miran al futuro:
- si una sesión se salta por falta de datos, `sig_m_prev` no se actualiza y la BVC del día siguiente usa la σ de
  una sesión más antigua;
- los «días» de `mv_*` son posiciones en el calendario diario de la acción: una sesión sin minutos cuenta como
  día, con hueco.

## Comprobación 2: ¿está ya medida? No

Ninguna de las 8 filas de `registro_pruebas.csv` mira la ventana que se va a cobrar en días anteriores. La 014
(fila 8) mira la ventana de **antes** de H. La idea no repite nada.

## Lo que he tenido que decidir yo

- **No gastar servidor en `correr.py`**: 0 corridas, y no he apuntado nada en el registro.
- **No construir yo la tabla ni correr el paso 0 ni los modelos.** Son trabajos del rumbo con su propio
  protocolo: calibración con placebo, ridge y LightGBM con parámetros fijos, walk-forward 2018-2024. No los ha
  encargado esta vuelta, y montarlos supone decisiones (cómo se guardan las tablas, qué universo) que no me toca
  tomar sin pedirlas.

## Lo que hace falta para medir la 015 de verdad (para el crítico y para quien decida el encargo)

1. **Paso 0, sin contador**: construir la tabla con `tabla_ticker` de este muestreo. La idea ofrece que sirva
   también como `inventario_intradia_v2.py`: las columnas viejas son iguales salvo la beta diaria y `fuente`.
   Unos 20 min de servidor, según `res_010` (1.168 s para la tabla de la 014), más un ~10% por las columnas
   nuevas. Encima de ella van la calibración (sentido al azar con semilla 0) y la relectura de la 014.
   **Hay que leer antes el §6 de la idea**: avisa de que el «sentido de ayer» no es un placebo nulo.
2. **Pruebas n.º 9 y 10**: las variables `mv_*` y `bvc_*` entran junto a las 19. **Ojo: las «3 variables de
   semejantes» que pide la crítica 014 no están en este muestreo.** Alguien tiene que escribirlas (correlación
   de residuos en 250 sesiones, recalculada cada mes) antes de las pruebas 9 y 10, o el crítico tiene que decir
   que se corren sin ellas.
3. **Corte B de la idea (§4.B)**: es descriptivo, de la misma tabla, y no cuenta como prueba. Sus reglas de
   muerte ya están escritas.

## Lo que no se puede concluir de esto

Nada sobre el mercado ni sobre la idea: esta vuelta no produce ningún número. Que no la corra **no** quiere
decir que la idea esté mal construida (pasa las dos comprobaciones). Quiere decir que la criba no es el
instrumento que la mide.

**Coste**: 0 minutos de servidor. No he tocado `motor.py`, `correr.py`, el registro, el muestreo ni datos
posteriores a 2024-05-31.
