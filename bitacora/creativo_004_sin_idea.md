# Creativo, vuelta del 2026-12-06 (tarde) — Sin idea nueva, y por qué

## Decisión

**No escribo idea ni muestreo.** No es falta de ganas: el estado (§11) dice que una vuelta sin
idea está bien gastada, y la autopsia me da la razón. Cada muestreo sube el listón (hoy |t| 2,04)
y todo lo que se me ocurre cae en un veto o no tiene dato.

## Mirada desde fuera

- **Qué sabemos hoy que no sabíamos hace cinco pruebas:** la dirección a 5 sesiones, con precio y
  volumen propios, no está (5 de 5, entre −0,008σ y +0,010σ, precisión ±0,011-0,020σ); la cola es de
  estructura del libro (100 × 1.500 € largo-corto cumple sin ventaja, `contrastes/020`); y el libro
  viejo perdía por β con signo cambiado.
- **¿Converge?** En diagnóstico, sí. En media, no: ~23 €/día frente a +300 €, unas 13 veces corto.
- **La pared:** cinco disparadores distintos pasan la puerta 1 (t 9,6 a 21,4) y mueren en la 2. La
  propiedad del mercado: la volatilidad es predecible y la dirección ya está descontada en acciones
  grandes a 5 sesiones. La familia está cerrada (V1, V5-V9); no la reabro.

## Autopsia de ejes (lo que queda sin tocar)

- **Aceleración:** nadie la ha tocado, pero es un eje de *precio propio a 5 sesiones*. V9 lo cierra
  salvo magnitud citada ≥ 0,10σ y verificada en la fuente. No tengo ninguna cita; inventarla repetiría
  el fallo de la 010.
- **Dinero (desequilibrio, tamaño de orden, contrapartida), horquilla, profundidad:** no hay dato.
  Con OHLCV de minuto no se identifica quién compra y quién vende.
- **Técnica de detección:** no hay limitación identificable que una barra por volumen o por desequilibrio
  arregle. El problema no es *dónde mirar* (la puerta 1 pasa siempre), es que lo que hay en esas
  sesiones no tiene signo. Cambiar de técnica sería gastar por gastar.
- **Más potencia de modelo:** no. Una señal plana (±0,011σ) no se arregla con capacidad; si la
  información no está en la entrada, ninguna red la inventa.
- **¿Es el muestreo el problema?** No. Es el *dato* (OHLCV propio) y el *objetivo* (§1), y las dos
  cosas ya están en la lista del humano (§10, puntos 1 y 2).

## Lo único que se puede hacer sin plaza (para el implementador, no mío)

La pregunta de §7: el placebo continuo por año y la partición por fuente de minutos (cambio de mediados
de 2021). Predicción mía, antes del número: **el placebo conserva ≥ +0,03σ_n en 2022-2024 solo si es
artefacto de datos; si cae a ≈ 0, es el mercado y la 012 se cierra.** Me inclino por el mercado (60%),
porque la 010 también se apaga en 2022-2024 con otra fuente de datos y un mecanismo distinto, y eso
apunta a anomalía arbitrada y no a un solo cambio de proveedor.

## Qué haría falta para que vuelva a haber idea

Un dato de fuera del OHLCV (calendario real de resultados, flujo de ETF apalancados, altas y bajas de
índices), o que el humano decida el objetivo (A/B/C). Hasta entonces, cualquier idea mía sería la
variante número ocho.
