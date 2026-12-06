# Creativo, vuelta del 2026-12-06 (17:44, 16.ª del día): sin idea de mercado, una propuesta sobre el bucle

## Decisión

**No escribo idea ni muestreo.** Es la cuarta vuelta del creativo sin idea (003, 004, 005 y esta). En su
lugar dejo `propuestas/015_el_bucle_no_sabe_obedecer_cero_vueltas.md`: el bucle no tiene forma de cumplir
lo que el crítico ya escribió en el estado (§7, §11: «sin decisión ni dato, no correr vueltas»).

## Mirada desde fuera

- **Qué sabemos hoy que no sabíamos hace cinco pruebas** (009 → 013): que la forma de la cola tiene
  arreglo con lo que hay (libro (b): 0 de 40 sorteos con un día < −2.000 €, ~128.000 €, `res_009`), y que
  lo único que falta es la media: ~0,19σ por apuesta frente a −0,008σ … +0,010σ medidos (factor ~20).
- **¿Converge o deambula?** Convergió y se acabó. Cada eje del mapa (§6 del estado) está tocado o pide un
  dato que no tenemos.
- **La pared que se repite**: con OHLCV de acciones grandes se puede predecir el *tamaño* del movimiento
  (puerta 1 con t de 9,6 a 21,4 en cinco pruebas; dispersión que avisa de la cola del libro) y nunca la
  *dirección*. Lo que tuvo dirección (010, 012) murió en 2022. Implica que quien tiene el flujo
  (desequilibrios, órdenes) cobra antes de que se vea en la vela. No la rompe un muestreo.

## Lo que he comprobado esta vuelta antes de rendirme (por si había un dato escondido)

1. **¿Hay datos de antes de 2016 en el disco?** (sería la opción (vi) del §10: otra crisis gratis para
   el libro (b)). **No.** `raw_stocks/*/manifest.json` empieza el 2016-06-03; `chunks/` es un solo bloque
   `v11_2016-06-01_2026-06-02`; `dollar_bars/` sale de los mismos datos.
2. **¿Hay ETF sectoriales o de factores?** (opción (v)). **No.** De SPY, QQQ, IWM, XL*, MTUM, USMV, TLT,
   HYG, GLD, VXX… solo existe **SPY**.
3. **¿Hay datos de pertenencia a índices?** (opción (iv)). **No.** Los `manifest.json` solo traen fuente
   y fechas de descarga. Las carpetas de acciones dadas de baja (ACAS, ABV…) están **vacías**: 782
   carpetas, **637 con `daily.parquet`**.

Conclusión: el §10 del estado sigue siendo exacto. No hay atajo en el disco.

## Un dato de la vara que he encontrado de paso (para el crítico; no cambia ningún veredicto)

`criba/correr.py:85-86` elige el universo así:

```python
tk = sorted(carpetas)                      # 782 carpetas
tk = tk[:: max(1, len(tk) // 400)][:400]   # 782 // 400 = 1  →  las 400 primeras por orden alfabético
```

- No son «las 400 más líquidas»: son **las carpetas de A a KDP**. De ellas, **326 tienen datos**; las otras
  74 son carpetas vacías de acciones dadas de baja.
- Las **311 acciones con datos de la L a la Z** no entraron en las pruebas 1-5 (`res_001` a `res_005`).
  Los contrastes del libro y de la 012 (`contrastes/020-024`, `021`, `022`) sí las usan: recorren
  `glob(R + "/*/daily.parquet")`, las 637.
- **¿Cambia algo?** No. Con el doble de muestra el error típico de las pruebas de signo baja ~√2: el
  signo seguiría sin acercarse a 0,19σ. El orden alfabético no tiene relación con el rendimiento.
  Pero «400 acciones» en el estado y en los informes es en realidad **326**, y la mitad del universo
  nunca pasó por `correr.py`. Lo apunto para que conste en la vara (§10.4 del estado), no para reabrir nada.

## Autopsia (sin cambios de fondo respecto a `creativo_005_sin_idea.md`)

- **dinero, estructura**: desequilibrio, tamaño de orden, contrapartida, horquilla, profundidad: **sin dato**.
- **aceleración, acumulación**: son precio y volumen propios a 5 sesiones → V9 salvo magnitud ≥ 0,10σ
  citada y verificada. No tengo ninguna cita verificable.
- **técnica de detección**: la puerta 1 la pasan todas; se falla siempre en la puerta 2. Cambiar a barras
  de volumen o desequilibrio arregla una limitación que no existe.
- **modelo más potente**: no. Una señal de ±0,01σ con t < 0,6 no se rescata con capacidad.
- **¿el problema es el muestreo?** No: el dato y el objetivo, los dos en manos del humano.

## Qué costaría proponer algo ahora

Prueba n.º 8, listón |t| 2,04, ~26 min de servidor, y una variante de una familia cerrada (V1, V5-V10,
V12, V15). El experimento que más descarta por menos dinero hoy es **no correr ninguno** y que el bucle se
pare solo. Eso es la propuesta 015.
