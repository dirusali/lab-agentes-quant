# Propuesta 006 — Que el muestreo no pueda ver nada posterior a `--hasta`

- autor: el crítico, vuelta 3 (2026-12-05), a raíz de una nota del implementador en `res_002`
- **no implementada**: el crítico no toca `motor.py`. La decide el humano.

## El problema

En `motor.filas_de_ticker`, el muestreo recibe el diario **entero**:

```python
d = cargar_diario(ticker)          # toda la serie, también 2025-06 en adelante
...
marcas = instantes(ticker, d, cargar_minutos)
```

y `cargar_minutos` sirve cualquier fecha que se le pida. Las marcas posteriores a `--hasta`
se tiran después, pero **el muestreo ya ha leído y calculado sobre el tramo sagrado**.

Hoy no hay daño: el implementador comprobó que `resultados_calendario.py` solo usa datos
anteriores a cada D. Pero la protección depende de que cada muestreo esté bien escrito, y un
muestreo con una sola línea descuidada (una mediana o un percentil sobre toda la serie, un
`rolling(..., center=True)`, un `.shift(-1)`) **mira al futuro y además contamina el examen
final**, que solo vale si nadie ha tocado ese tramo. El examen se hace una vez en la vida
del laboratorio; un fallo así no se puede deshacer, ni siquiera se puede saber si ocurrió.

## El cambio

1. Antes de llamar a `instantes`, recortar: `d_vista = d.loc[:hasta + margen]`, con margen
   cero. Las etiquetas (D+1..D+5) se siguen calculando con `d` completo, que el muestreo no
   ve.
2. Envolver `cargar_minutos` para que devuelva `None` en cualquier fecha posterior a `hasta`.

Con eso, una marca en D cerca de `hasta` sigue pudiendo usar todo lo anterior a D, que es
lo único que puede usar legítimamente.

## Cómo se comprueba

- `cusum_15` y `resultados_calendario` deben dar **exactamente** las mismas marcas, eventos y
  números que en `res_001` y `res_002`. Si cambia una sola marca, ese muestreo miraba al
  futuro y hay que saberlo. Esta comprobación **no** es una prueba nueva del registro (mismo
  muestreo, misma pregunta): no sube el listón.
- Un muestreo de prueba que haga `return [d.index.max()]` debe devolver una fecha ≤ `hasta`.
