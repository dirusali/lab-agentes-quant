# Implementador — idea 001 (empuje vendedor al cierre): NO CORRIDA

Fecha: 2026-12-05. Estado: **comprobaciones previas hechas; corrida bloqueada.**

## Qué ha pasado, en una frase

La idea está lista para medir y pasa las dos comprobaciones previas, pero el entorno
de esta vuelta pide aprobación manual para ejecutar Python (tanto `correr.py` como
cualquier script), nadie la ha dado, y por tanto **no hay número ni informe `res_*.md`**.
No he intentado sortear el bloqueo.

## Idea y muestreo

- Idea: `bitacora/ideas/001_empuje_al_cierre.md` (la más reciente sin informe; la 003
  tampoco tiene informe, pero es anterior en fecha de escritura).
- Muestreo: `criba/muestreos/empuje_cierre.py`, escrito por el creativo. No lo he
  modificado.
- Espejo (`empuje_cierre_espejo.py`): según la idea, solo se corre si el original pasa
  la puerta 2. No toca todavía.

## Comprobación 1 — ¿mira al futuro?

Revisado línea por línea `instantes()`:

- **Beta frente al SPY**: covarianza y varianza móviles de 60 días, con `.shift(1)`:
  en el día D solo usa datos hasta D-1. Correcto.
- **Precio mínimo 5 $**: usa el cierre de D-1 (`c.shift(1)`). Correcto.
- **Escala del residuo** (la desviación típica que convierte el residuo en "z"): se
  calcula con los residuos de la misma ventana horaria de las 60 sesiones anteriores;
  el residuo de hoy se añade a la historia **después** de decidir. Correcto.
- **Volumen de referencia**: mediana de las 20 ventanas anteriores, también añadida
  después de decidir. Correcto.
- **Ventana**: de 70 a 10 minutos antes del último minuto de la sesión. Para saber
  dónde cae, el código mira cuál es la última vela del día. Eso equivale a conocer el
  horario de la sesión (incluidas las medias sesiones), que se publica con antelación:
  lo doy por bueno. Matiz: si a un día le faltara la última vela en los datos, la
  ventana se correría unos minutos hacia atrás. El efecto es pequeño y no aporta
  información sobre el precio futuro.
- **Retorno del SPY en la ventana**: la misma franja horaria del mismo día, todo
  anterior al cierre. Correcto.

**No he encontrado nada que mire al futuro. No he cambiado nada.**

## Comprobación 2 — ¿ya está medida?

`bitacora/registro_pruebas.csv` **no existe**: no se ha corrido ninguna prueba.
No puede haber duplicado.

## Lo que queda sin verificar

- **Zona horaria de los minutos.** La idea pide comprobar en un fichero que las horas
  están en hora de Nueva York. No he podido abrir ningún fichero de minutos (el mismo
  bloqueo). El código tiene una salvaguarda: si las horas vinieran en UTC sin marcar,
  el filtro de 09:30 a 16:00 dejaría unas 150 velas, menos de las 200 que exige, y
  **el día se salta**. En ese caso el fallo daría "cero eventos", no "eventos mal
  puestos". Si la corrida sale con muy pocos eventos, la primera sospecha debe ser esta.

## Para la próxima vuelta (lo que hay que lanzar, tal cual)

1. (Recomendado por la propia idea, antes que nada) la referencia `cusum_15.py`, para
   tener con qué comparar y como prueba nº 1 del registro. Según `motor.listón()`, el
   listón es √(2·ln(max(2, n))). Con la referencia delante, la 001 sería la prueba 2, y
   su listón sigue en ≈1,18: correr la referencia primero no le cuesta nada. Las
   pruebas siguientes sí lo notan (la 3ª ya pide ≈1,48).
2. La 001:

```bash
cd /opt/lab && /opt/lopez_prado/venv/bin/python -u criba/correr.py \
  --muestreo criba/muestreos/empuje_cierre.py \
  --nombre "Empuje vendedor residual (vs SPY) con volumen en la ultima hora se devuelve" \
  --tickers 400 --workers 7
```

El rango de fechas por defecto de `correr.py` acaba el 2024-05-31, así que no toca el
tramo reservado posterior a junio de 2025.

## Lo que he tenido que decidir yo

- No he corrido `cusum_15.py` aunque la idea lo pone primero: el encargo de esta vuelta
  era la idea más reciente, y meter una prueba más en el registro cambia el listón.
  Lo dejo a quien corresponda.
- Nada más: el muestreo está sin tocar.

**Coste**: 0 minutos de servidor.
