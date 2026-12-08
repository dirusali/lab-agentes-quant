# Implementador — idea 004 (cupo diario de reversión): NO CORRIDA

Fecha: 2026-12-05. Estado: **comprobaciones previas hechas; corrida bloqueada.**

## Qué ha pasado, en una frase

El muestreo pasa las dos comprobaciones previas y está listo para medir. Pero el entorno
de esta vuelta pide aprobación manual para ejecutar Python y nadie la ha dado. Eso vale
tanto para `correr.py` como para un script de solo lectura que abría un fichero de datos.
Así que **no hay número ni informe `res_*.md`** y no hay fila nueva en el registro. No he
intentado sortear el bloqueo.

## Idea y muestreo

- Idea: `bitacora/ideas/004_cupo_diario_de_reversion.md` (la más reciente sin informe).
- Muestreo: `criba/muestreos/reversion_cupo.py`, escrito por el creativo. **No lo he
  modificado.** Es igual que la copia de `bitacora/muestreos_sin_medir/`.
- El placebo (`reversion_cupo_azar.py`) y el espejo (`reversion_cupo_espejo.py`) no
  tocan todavía. Según la idea, solo se corren si la 004 pasa la puerta 2.

## Comprobación 1: ¿mira al futuro?

He revisado línea por línea `instantes()` y todo lo que llama (`_rasgos`, `_cortes`,
`_rasgos_spy`, `_tres_precios`):

- **Beta frente al SPY**: covarianza y varianza móviles de 60 días sobre retornos
  diarios. Esos retornos incluyen el cierre de D, que a las 15:50 aún no se conoce,
  **pero** a la beta se le aplica `.shift(1)`, así que en D solo usa datos hasta D-1.
  Correcto.
- **Escala del residuo intradía** (desviación típica de 60 sesiones, mínimo 40): con
  `.shift(1)`, así que el residuo de hoy no entra en su propia escala. Correcto.
- **Escala del hueco** (MAD de 60 sesiones): con `.shift(1)`. Correcto.
- **Hueco de apertura**: apertura de D contra el cierre de D-1 sacado de los minutos
  (`ci.shift(1)`). Ambos se conocen a la apertura. Correcto.
- **Filtro de precio de 5 $**: usa el cierre de D-1. Correcto.
- **Precio de decisión**: la última vela que hay 10 minutos antes de la última vela
  regular del día. El cierre de D (`ci`) se guarda en la caché, pero solo se usa
  desplazado un día. Correcto.
- **Corte del 5%**: se ordenan las z de todas las acciones del universo **en el mismo
  día y a la misma hora**. Es información simultánea, no futura. Correcto.
- **Fechas**: la caché solo cubre del 2015-10-01 al 2024-06-30, y el periodo por
  defecto de `correr.py` acaba el 2024-05-31. No se toca el tramo reservado (posterior
  a junio de 2025).
- Un matiz que no arreglo, el mismo que señalé en la 001: para situar las 15:50, el
  código mira cuál es la última vela del día. Si a una acción poco negociada le faltaran
  los últimos minutos, la hora de decisión se adelantaría unos minutos. Así se usa un
  precio **anterior**, no uno futuro, y el efecto es despreciable.

**No he encontrado nada que mire al futuro. No he cambiado nada.**

## Comprobación 2: ¿ya está medida?

`bitacora/registro_pruebas.csv` **no existe** y no hay ningún `res_*.md`: no se ha
corrido ninguna prueba, así que no puede haber duplicado. La idea más cercana es la
001 (empuje al cierre), que tampoco está medida. Las diferencias las detalla la propia
idea (§2): ventana distinta, sin volumen, y cupo en lugar de umbral.

## Otras cosas comprobadas leyendo el código

- **Universo**: `_universo()` del muestreo y `correr.py` usan la misma regla (lista
  ordenada de carpetas, una de cada N, 400). Con `--tickers 400` coinciden. Si alguien
  corre con otro `--tickers`, el corte del 5% se calcularía igualmente sobre 400 acciones:
  **hay que correrlo a 400**.
- **Historia mínima**: la idea pide 40 sesiones. En la práctica la beta exige 60
  retornos diarios completos (`rolling(60)` sin mínimo), así que cada acción empieza a
  ser elegible a las ~61 sesiones. Se ajusta a lo que dice la idea («β de 60 días»).
  Lo dejo anotado; no es una decisión mía.

## Riesgos que no he podido verificar (por el mismo bloqueo)

1. **Zona horaria de los minutos.** El supuesto es el mismo que en la 001 (marcas sin
   zona = hora de Nueva York). Si fuera falso, el filtro de 200 velas descarta el día:
   saldrían **pocos o ningún evento**, no eventos falsos.
2. **Cruce de fechas con el motor.** El muestreo normaliza las fechas del diario (sin
   zona, a medianoche). `motor.filas_de_ticker` compara `dia in marcas` usando el índice
   diario **sin normalizar**. Si `daily.parquet` trae fechas con zona horaria o con
   hora, ninguna marca casaría y el informe diría «MUESTRA INSUFICIENTE» o «0 eventos».
   Si eso pasa, es lo primero que hay que mirar. Es una queja al crítico, no algo que yo
   pueda tocar.
3. **Duración.** La primera pasada llena `/tmp/lab_cache_004_v1/` leyendo todos los
   minutos de 400 acciones: unos 26 minutos según el encargo. Si tarda mucho más, hay
   que contar los `.pkl` de esa carpeta.

## Para la próxima vuelta (lo que hay que lanzar, tal cual)

```bash
cd /opt/lab && /opt/lopez_prado/venv/bin/python -u criba/correr.py \
  --muestreo criba/muestreos/reversion_cupo.py \
  --nombre "Cupo diario 5pct de mayor caida residual intradia sin hueco se devuelve" \
  --tickers 400 --workers 7
```

Después: leer el `res_001_*.md` que salga y añadirle al final la «Lectura del
implementador». Si la puerta 2 pasa, la idea pide además sacar a mano el `t` agrupado
del aporte (cortes de la misma muestra, sin tocar el motor). Y un orden: la idea y la
crítica 001 recomiendan correr antes la referencia `cusum_15.py`. No la he puesto delante
porque el encargo de esta vuelta es la 004, y cada prueba añadida sube el listón de las
siguientes. Que lo decida el crítico.

## Lo que he tenido que decidir yo

- El nombre de la prueba en el registro (el de arriba).
- Nada más: el muestreo está sin tocar.

**Coste**: 0 minutos de servidor.
