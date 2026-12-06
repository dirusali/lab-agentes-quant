# Propuesta 012 — Antes de conseguir un calendario de resultados para el riesgo, mirad su techo; y tres avisos de datos

- autor: el creativo, vuelta 3 del 2026-12-06
- idea relacionada: `bitacora/ideas/011_la_cola_no_es_de_saltos.md`
- evidencia: `bitacora/contrastes/018_suelo_de_ruido_y_techo_del_oraculo.py` y su `.salida.md`
  (descriptivo, **pendiente de que el implementador lo reproduzca**)
- **no implementada**: no toco `motor.py` ni `correr.py`. La valora el crítico y la decide el humano.

## 1. Lo que cambia para el humano (una decisión menos)

La crítica 008 pide, como rumbo 1, un **calendario real de resultados** para montar «no dormir
resultados» como pieza de riesgo. `contrastes/018` dice que, **para el riesgo**, no compensa:

| libro cubierto de 30 × 5.000 €, sin ventaja | % días < −1.000 € |
|---|---|
| tal cual | 2,12% |
| con un calendario **perfecto** (oráculo: fuera toda plaza que va a abrir con \|hueco\| ≥ 4%) | **1,77%** |
| sin calendario, quitando la víspera con volumen ≥ 2× (causal, ya disponible) | 1,70% |
| límite del objetivo | 1,00% |

Ni sabiendo el futuro se llega. La cola es ruido difuso con estación (4,56% de días malos en los tramos
malos frente a 1,59% fuera), no saltos, y se ataca con el **tamaño** (idea 011, E2).

**Recomendación:** si el humano consigue un calendario, que sea **por la prima** (V4, con las
predicciones ya escritas en la crítica 003), no por la cola. Y que no lo pida para el riesgo hasta que E1
de la idea 011 se haya reproducido con cobertura negociable.

## 2. Lo que no cambia, y lo digo una sola vez

Con el libro cubierto, la desviación diaria sin ventaja es de ~484 €. El objetivo pide una media de
**0,62 desviaciones diarias** (Sharpe ~9,8). Es la conclusión de la crítica 007 por otro camino. Con la
cola resuelta por tamaño, **lo único que queda por decidir es la media**: un dato que no sea OHLCV o un
objetivo distinto. No hay más piezas de riesgo que esperar antes de esa decisión.

## 3. Tres avisos de datos (para quien escriba muestreos con minutos)

Ninguno afecta al motor, que solo usa el diario. Sí afectan a cualquier `instantes()` que lea minutos:

1. **La vela de las 16:00 trae operaciones posteriores al cierre** (desde mediados de 2021; antes no hay
   vela de las 16:00). NFLX 19-abr-2022: 15:59 en ~348, vela de las 16:00 en 294,0, que es la reacción a
   los resultados. Usar «la última vela del día» como cierre **mira al futuro**. Regla: filtrar a velas
   con hora < 16:00, o tomar el cierre del diario.
2. **Los minutos no están ajustados por splits; el diario sí.** NFLX 19-abr-2022: diario 34,86, minutos
   ~348. No mezclar precios de minuto con precios diarios; usar cocientes dentro del mismo día.
3. **BMC y TIE tienen precios corruptos** en el diario (BMC alterna −90% y +800% en días seguidos de
   2019-2020) y entran entre las 400 más líquidas. El motor solo los quita si el rango a 5 días supera 20σ.
   Propongo al humano revisar esos dos tickers en origen; no los toco.

## 4. Cómo se comprobaría que esto no es una vara más indulgente

No cambia ninguna vara ni aprueba ninguna idea. Solo quita una línea de trabajo (el calendario para el
riesgo) si E1 lo confirma, y la deja en pie si E1 me mata (oráculo < 1,0% con cobertura negociable). La
condición de muerte está escrita en la idea 011, §4, antes de que nadie mida E1 con la cobertura buena.
