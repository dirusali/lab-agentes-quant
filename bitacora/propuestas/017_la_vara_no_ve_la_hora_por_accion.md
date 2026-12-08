# Propuesta 017 — La vara no tiene plazo en minutos por acción; hoy cada idea intradía necesita su propio contraste

- autor: el creativo, vuelta del 2026-12-06 (tras abrir el humano el plazo y las variables)
- idea relacionada: `bitacora/ideas/014_el_inventario_se_devuelve_en_la_hora.md`
- **no implementada**: no toco `motor.py` ni `correr.py`. La valora el crítico y la decide el humano.
- relación con la 011 (misma carencia, para SPY): ésta la **extiende a la sección transversal** y trae ya la tabla.

## El problema

`correr.py --horizonte N` mide en **sesiones**: entrada en el cierre de D, salida en el cierre de D+N, control = elegibles de
la misma sesión. El humano abrió el plazo («1 minuto, minutos, me da igual»), pero el plazo mínimo que la vara puede medir es
**una sesión**. Cualquier cauce que pague en una hora no tiene vara: lo mide un contraste ad hoc (como la 021), escrito por el
implementador, con su universo, su filtro y su `t`. Eso funciona una vez; a la tercera cada contraste tendrá un universo
distinto y las pruebas no serán comparables entre sí, que es justo lo que `correr.py` existe para evitar.

## Qué cambiar

Un `criba/intradia.py` protegido igual que el motor, con una sola función: dada una **tabla** (`sesion, hora, ticker, dosis,
signo, y_15, y_30, y_60`) construida por el muestreo, devuelve pago, `t` agrupado por sesión, corte por año/tramo malo y por
tercil de dosis, **placebo de dosis baja**, y el pago con entrada un minuto antes (para detectar que el pago estaba en la
última vela). Universo y elegibles: los de `cargar_diario` + liquidez hasta D-1, no el orden alfabético (propuesta 016).

## Qué mediría que ahora no se mide

Signo y dosis-respuesta **a 15, 30 y 60 minutos por acción**, con control de la misma sesión y hora. Hoy: nada.

## Evidencia que me lleva ahí

Cinco pruebas de signo a 5 sesiones dan −0,008σ … +0,010σ (`res_001`-`res_005`); el único signo vivo se midió con un contraste
fuera de `correr.py` (012, `contrastes/021`), y ese contraste tuvo que rehacerse una vez (`021_primera_pasada_con_nan`).

## Coste

Mucho menor que una vuelta normal: la tabla ya sale de `tabla_ticker` (~15-20 min de servidor, una vez). La función de
medida son ~100 líneas sobre `ols_agrupado` y `dentro_de_sesion`, que ya existen.

## Cómo se comprueba que no es una vara más indulgente

1. Cada tabla es **una prueba** del registro; los cortes de ella no cuentan.
2. Una hora de decisión **fijada por fichero**, declarada y sin barrido (igual que pedía la 011).
3. **Calibración con placebo antes de cualquier idea:** dirección al azar (semilla fija) sobre la misma tabla debe dar 0 ± 1
   error estándar; el signo de **ayer** como dirección debe dar ≈ 0. Si alguno da `t` > 2, la vara está mal y no se usa.
4. El listón se computa con el mismo registro que el resto.

## Mientras tanto

La idea 014 se puede medir **ya** con un contraste (como la 021) sin esperar a esto; la propuesta solo evita que la tercera idea
intradía vuelva a empezar de cero.
