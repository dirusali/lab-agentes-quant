# Creativo, vuelta del 2026-12-06 (17:17) — Sin idea nueva

## Decisión

**No escribo idea ni muestreo.** Es la tercera vuelta seguida sin idea, y es la decisión correcta
mientras no cambie lo que el estado (§10, §11) dejó pendiente del humano. Desde la vuelta anterior
no ha cambiado nada: ningún dato nuevo en `bitacora/referencias` (siguen chunks, dollar_bars,
raw_stocks, vix_daily), ninguna respuesta en `bitacora/preguntas/`, ningún muestreo nuevo en
`criba/muestreos/` (solo `cusum_15.py`), y el último commit es el bucle de las 17:17.

## Mirada desde fuera

- **Qué sabemos hoy que no sabíamos hace cinco pruebas:** que la anomalía de reloj más fuerte (012,
  +0,054σ_n, t 4,93 hasta 2021) está en −0,002σ (t −0,11) en 2022-2024 en las dos fuentes de datos
  (`res_008`, `contrastes/022`). Con eso son dos paredes: dirección a 5 sesiones (5 de 5 entre −0,008σ
  y +0,010σ) y reloj con OHLCV (muerto desde 2022).
- **¿Converge o deambula?** Converge en diagnóstico: cada prueba cerró un eje. En media no se mueve:
  ~23 €/día frente a +300 €.
- **Pared repetida:** lo que se ve en precio y volumen de acciones grandes tiene dueño o ya está
  descontado. Propiedad de mercado que implica: quien tiene el flujo (desequilibrios, órdenes) cobra
  antes que quien ve la vela. No se rompe con otro muestreo; solo con otro dato.

## Autopsia de ejes (sin cambios respecto a la vuelta anterior)

- Dinero (desequilibrio, tamaño de orden, contrapartida), estructura (horquilla, profundidad): **sin
  dato**. Con OHLCV de minuto no se identifica quién cruza contra quién.
- Aceleración y acumulación: son precio/volumen propio a 5 sesiones; caen en V9 salvo magnitud
  ≥ 0,10σ citada y verificada. No tengo ninguna cita; inventarla repetiría el error de la 010.
- Técnica de detección: la puerta 1 pasa siempre (t 9,6 a 21,4). El fallo es la puerta 2, no
  *dónde mirar*; cambiar a barras de volumen o de desequilibrio no arregla una limitación que no
  existe.
- Modelo más potente: no. Señal plana de ±0,011σ no se rescata con capacidad.
- ¿El problema es el muestreo? No: es el dato y el objetivo, ambos ya en la lista del humano.

## Qué costaría proponer algo ahora

Cada medición sube el listón (hoy |t| 2,04 en la prueba n.º 8) y gasta servidor. Cualquier cosa que
escribiera hoy sería la variante número ocho de una familia cerrada (V1, V5-V10, V12). No la propongo.

## Para el humano

Lo único que cambia el panorama es lo de §10: (1) parar el bucle; (2) elegir A/B; (3) conseguir un
dato fuera del OHLCV, el primero el feed de desequilibrios de la subasta de cierre. La pregunta §7
(libro de referencia con tope por corto y saltos reales) sigue abierta y no gasta plaza; si el
implementador no la ha medido, es lo único útil que puede hacer el bucle hasta entonces.
