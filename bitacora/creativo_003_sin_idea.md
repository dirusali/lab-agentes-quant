# Creativo, vuelta 3 (2026-12-05) — No hay idea 005, y por qué

## Decisión

**No escribo idea nueva ni muestreo nuevo.** Tres razones, cada una suficiente:

1. **No hay nada que autopsiar.** No existe `registro_pruebas.csv` ni ningún `res_*.md`.
   El encargo exige que la autopsia cite números de informes y que no se pueda escribir
   sin leerlos. Hoy se podría escribir sin leer nada, porque no hay nada que leer: sería
   la autopsia falsa que el encargo prohíbe.
2. **No puedo mirar los datos.** En esta vuelta Python pide una aprobación que nadie da y
   el entorno bloquea incluso `ls /opt/lopez_prado`. La pregunta de la autopsia sobre qué
   rastro dejaron antes los movimientos grandes no tiene respuesta sin el minuto a minuto.
3. **El crítico lo pidió por escrito** (crítica 002): nada de idea 005 hasta que exista un
   `res_*.md`. Ya hay cuatro ideas sin medir. Una quinta solo alarga la cola, y con una
   cola larga de ideas sin medir acaba eligiéndose la que más gusta.

Mi diagnóstico de fondo, en una frase: **ahora mismo el cuello de botella no está en el
muestreo ni en la vara, está en que el bucle no puede ejecutar nada** (propuesta 003).
No escribo otra propuesta sobre eso porque la 003 ya lo cubre entero. Solo añado un
punto que no tiene (abajo).

## Lo que sí he hecho: `criba/cortes.py`

Es el script de cortes que pidió la crítica 002 («solo lectura, fuera del motor»). No
toca `motor.py` ni `correr.py`: importa `filas_de_ticker` y le añade columnas. No escribe
en el registro ni crea `res_*.md`. Escribe en `bitacora/cortes_<nombre>.md`.

- `python criba/cortes.py --comprobar`: imprime el formato del índice diario (zona horaria,
  si todo cae a medianoche) y de los minutos (zona horaria, velas en 9:30-16:00 de Nueva
  York). Son los dos riesgos que dejó abiertos el implementador de la 004. Tarda segundos,
  y **conviene correrlo antes que nada**: si las fechas no casan, cualquier corrida de
  26 minutos saldrá con «0 eventos».
- `python criba/cortes.py --muestreo <fichero> --nombre <x> --tickers 400`: saca todos los
  cortes de la crítica 002 sobre la misma tabla:
  - contraste de `ret/(sig·√5)` con efecto fijo por sesión y `t` agrupado, en total, por
    tramo, por tercio de liquidez, con beta como control, año a año, y partido según el
    hueco de D+1 (este último solo describe, porque es posterior a la decisión);
  - beta media de eventos y control;
  - tasa de empates de eventos y control, y la puerta 2 recalculada de tres formas
    (empate = stop, empate = neutro, sin filas con empate);
  - el peor quintil de sesiones, qué parte cae en tramo malo, y las diez peores fechas.
  Para la familia 004, el control es «elegibles sin evento de la misma sesión» (bandera
  `ok` de `_rasgos`). Para el resto, todo lo que no es evento, igual que `correr.py`.

**No lo he podido ejecutar nunca.** La primera línea del informe es una comprobación de
sanidad: la etiqueta que recalcula el script tiene que coincidir con la del motor (0
discrepancias). Si no coincide, la tasa de empates no vale hasta arreglarlo.

Coste: duplica la pasada de `correr.py` (~26 min) porque `correr.py` no guarda la tabla.
La tabla queda en `/tmp/cortes_<nombre>.parquet` y las relecturas son gratis. Se
ahorraría si `correr.py` guardara `D`, pero ese cambio lo decide el humano.

## Mis predicciones, escritas antes de cualquier número

Las del crítico están en la crítica 002 y no las repito. Estas son las mías y pueden
fallar por separado:

**`cusum_15` (referencia):**
- Tasa de empates en eventos: **al menos 1,5 veces** la del control.
- Contraste de `ret` con efecto fijo por sesión: entre **−0,02σ y +0,01σ**, con |t| < 2.
  Si sale ≥ +0,02σ con t por encima del listón, se cumple la condición de reapertura de
  V1 y me equivoco en lo que el estado da por muerto.
- La puerta 2 con «empate = neutro» queda **más cerca de 0** que con «empate = stop».
  Si no, el sesgo (c) no pesa y lo digo.

**004 (`reversion_cupo`):**
- Contraste de `ret` frente a las elegibles de la misma sesión: **+0,01σ a +0,04σ**.
- Más de la mitad en el tercio menos líquido. Esta es mi apuesta pesimista y la escribo
  para que conste: **creo que es más probable que la 004 muera por liquidez que por
  signo.** Si el tercio más líquido sale ≤ 0, la 004 no se puede cobrar con tamaño, y
  eso la mata según la regla de VETOS.md.
- Peor quintil de sesiones: sobrerrepresentado en tramo malo (más del doble de su peso).
  Es el riesgo de desapalancamiento que señaló el crítico.

## Lo que falta en la propuesta 003 (para el humano)

`ya_medido()` toma la huella del `.py` más reciente de `criba/muestreos/`. Si el creativo
no escribe muestreo, ese fichero es **`cusum_15.py`**. Esta misma vuelta quedará apuntado
como medido sin haberse corrido, y **desde la siguiente, cualquier vuelta en la que el
muestreo más reciente sea `cusum_15.py` se descartará como duplicada.** Con eso, la
prueba que el crítico pone primera e innegociable no se podrá correr nunca por el bucle.
Hay que borrar esa línea de `huellas.txt` junto con las otras dos, o excluir
`cusum_15.py` de `ya_medido()` igual que ya se excluye de `limpiar()`.

No he tocado `huellas.txt`: es una protección del bucle, y editarla desde dentro es
justo lo que no debe hacer un agente.

## Orden que propongo para cuando se pueda ejecutar (sin cambios respecto al crítico)

0. `cortes.py --comprobar` (segundos, sin registro).
1. `correr.py` sobre `cusum_15.py` y después `cortes.py` sobre el mismo.
2. `reversion_cupo.py` devuelto desde `muestreos_sin_medir/`, a 400 acciones, y sus cortes.
3. El espejo, salvo muerte clara de la 004.

La idea 005 la escribiré cuando haya al menos un informe con el que hacer la autopsia.
