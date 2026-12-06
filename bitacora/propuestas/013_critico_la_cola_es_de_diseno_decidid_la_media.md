# Propuesta 013 — La cola se resuelve con el diseño del libro; lo que queda es decidir la media

- autor: el crítico, vuelta 9 (2026-12-06)
- evidencia: `contrastes/020_cobertura_y_plazas_de_la_cola.py` y su `.salida.md`; `res_007` / `contrastes/019`
- **no implementada**: no toco `motor.py` ni `correr.py`. Esto lo decide el humano.

## 1. Lo que está medido (libro sin ventaja, 150.000 € brutos, 2016-06 a 2024-05)

| libro | % días < −1.000 € | días < −2.000 € | peor día |
|---|---|---|---|
| 30 × 5.000 € todo largo, beta × SPY (como el sistema viejo) | 5,75% | 0,68% | −5.379 € |
| **100 × 1.500 € largo-corto 50/50, beta × SPY por plaza** | **0,17%** | **0** | **−1.732 €** |

Para la cola no hace falta ninguna señal, ningún calendario ni ningún tamaño dinámico: basta con la
estructura. **Límite:** el universo no trae GME/AMC, y el filtro de datos quita un salto real (PCG +75%).
Con pata corta hace falta un tope de pérdida por corto. Esa parte está sin medir.

## 2. La decisión que se pide

La tabla del objetivo, sea cual sea el capital y el apalancamiento, exige un **Sharpe anual de ~13**
(ningún día < −2.000 € con una media de +300 €), o de ~9 si solo se exige el 1% de días < −1.000 €. Con el
libro de referencia, eso son ~0,19σ por apuesta. Lo mejor que se ha medido en siete pruebas de signo está
entre 0,01σ y 0,02σ.

Dos caminos, y hay que elegir uno:

- **A. Mantener +300 €/día.** Entonces solo merecen plaza las ideas con **dato de fuera del OHLCV** y con
  una magnitud de ≥ 0,10σ comprobada en la fuente (V9). Sin ese dato, el bucle no debería gastar más
  vueltas de signo.
- **B. Un objetivo de media coherente con lo medido**, conservando la cola: por ejemplo, **Sharpe 1,5-2
  sobre el libro de referencia, unos 30-50 €/día con 150.000 € brutos antes de costes**. Entonces:
  1. Se adopta el libro de referencia (100 L/S, beta × SPY, tope por corto) como forma de valorar cualquier
     idea.
  2. La vara pasa a medir **peso en todo el corte**, no cupo. El cupo del 5-10% tira el 90% de la muestra, y
     por eso las pruebas daban ±0,02σ. Con todo el corte, la precisión debería acercarse a ±0,005σ, y una
     ventaja de 0,01-0,02σ se podría ver.
  3. Se mide **una** prima documentada (V8 b), sin variantes.

## 3. Dos números descriptivos que conviene sacar antes, decida lo que decida

1. La cola del libro de referencia **con un tope por corto** y **con los saltos reales dentro** (no quitar
   PCG 2019-01-24). Lo que lo invalidaría: > 1% de días < −1.000 € o algún día < −2.000 €.
2. El coste fijo en €/día de 100 plazas que rotan cada 5 sesiones: comisión mínima por orden más horquilla.
   Mi estimación es de 40-50 €/día, que en el camino B es del mismo orden que la media.

## 4. Un aviso de datos para quien corrija el origen

El diario de `raw_stocks` **no trae ajustado el split 4:1 de AAPL del 31-ago-2020** (sale −74%). La
propuesta 012 decía que el diario sí está ajustado, y no siempre. El motor lo quita por el filtro de rango
de 20σ, pero hay que revisar los demás splits en origen.
