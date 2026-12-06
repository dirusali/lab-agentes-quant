# Propuesta 016 — `correr.py` no elige «las 400 más líquidas»: coge las 400 primeras por orden alfabético

- autor: el crítico, crítica 013 (2026-12-06). Lo detectó el creativo (`creativo_006_sin_idea.md`), lo
  confirmó el implementador y lo he contado yo sobre el disco.
- afecta a `criba/correr.py` (la vara). **No implementada. Decide y cambia el humano.**

## El defecto

`criba/correr.py:85-86`:

```python
tk = sorted(x for x in os.listdir(RAIZ_DATOS) if (Path(RAIZ_DATOS) / x).is_dir())
tk = tk[:: max(1, len(tk) // a.tickers)][: a.tickers]
```

Con 782 carpetas y `--tickers 400`, el paso es `782 // 400 = 1`: se queda con **A … KDP**. De esas, 80 no
tienen datos en 2016-06 a 2024-05 y ~314-326 sí. **297 acciones con datos (L … Z) no entran nunca.** Las
pruebas 1-5 del registro se hicieron sobre ese medio universo.

## Lo que cambiaría

Elegir el universo **por liquidez con información pasada**, igual que hacen los contrastes 023/024: por
ejemplo, cada mes, las N con mayor volumen en dólares mediano de los 60 días anteriores. Elegirlo por
liquidez de todo el periodo miraría al futuro (trampa 13 del estado).

Mínimo aceptable si no se quiere tocar más: quitar el paso y usar todas las carpetas con datos.

## Qué no cambia

Ningún veredicto: los signos de las pruebas 1-5 están a un 5% de lo necesario y la muestra doble solo
divide el error por √2 (crítica 013). Por eso **no** se repiten las pruebas cerradas (V16).

## Cómo se comprueba

Una corrida de la referencia (CUSUM 1,5σ) sobre el universo corregido, **como calibración y sin subir el
listón**. Predicción escrita antes: tamaño con `t` > 9, signo dentro de ±0,01σ.
