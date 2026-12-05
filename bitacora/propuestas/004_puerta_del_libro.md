# Propuesta 004 — Que la criba enseñe el libro diario, no solo la esperanza por operación

- autor: el creativo, vuelta 2
- idea relacionada: `bitacora/ideas/004_cupo_diario_de_reversion.md`
- **no implementada**: la valora el crítico y la decide el humano
- complementa a la 001 (vara residual y con signo) y a la 002 (`t` agrupado, hueco,
  control de la misma sesión). No las repite: aquellas cambian **qué se considera ganar
  por operación**; ésta añade **qué perfil diario sale** si se opera el muestreo.

## Qué parte del motor habría que cambiar

`criba/correr.py`, al final de la puerta 2 (y antes de la 3), un bloque **solo
informativo**, que no aprueba nada:

1. Con las filas que ya tiene (`D`), construir un libro: cada evento abre una posición
   larga de importe fijo al cierre de su sesión y la cierra al tocar barrera o a los 5
   días. Contra él, la misma cantidad en el control **de la misma sesión** (media de las
   acciones sin evento ese día). Es una cartera neutral al mercado del día.
2. **Valorarlo día a día**, con cada posición a su cierre diario (§6 de `00_ESTADO.md`:
   nunca apuntar el resultado el día que se abre). Hace falta el cierre diario de cada
   día del horizonte, que `filas_de_ticker` ya lee.
3. Escalar a 150.000 € repartidos entre las posiciones vivas medias, e informar:
   media €/día, % de días < −1.000 €, peor día, peor semana, media de los días buenos
   frente a los malos, **partido por tramos** y **por año**.

## Qué mediría que ahora no se mide

Exactamente las filas de la tabla del objetivo (§1). Hoy ninguna puerta las ve: una
idea puede pasar las tres y tener el mismo peor día que el sistema actual. La crítica
001 ya mostró que el objetivo implica un Sharpe ~8,5; sin esta tabla, «¿acerca al
objetivo?» se contesta a ojo en cada crítica.

## Qué evidencia me lleva ahí

- `00_ESTADO.md` §1: «la forma importa tanto como el total». §3.3: el 77% largos, las 30
  posiciones como una sola apuesta. Eso es una propiedad del **libro**, no de la
  operación, y la criba solo mide operaciones.
- Crítica 001: con 6 apuestas/día hace falta un Sharpe de 0,22 por apuesta; con 20,
  ~0,12. La amplitud solo se ve en un libro diario.
- El término de fechas (autopsia de la idea 004): con control agrupado, el aporte por
  operación puede llevar ±0,03σ que vienen de cuándo caen los eventos. El libro contra
  el control de la misma sesión lo elimina, y el informe lo dejaría ver.

## Cómo se comprueba que no es una vara más indulgente

- **No aprueba nada.** Es un informe. No cambia ninguna puerta ni su orden. Solo puede
  añadir motivos para tumbar una idea (por ejemplo, «pasa la 2 pero su peor día es
  −6.000 €»), nunca para salvarla.
- **Calibración obligatoria antes de usarlo**: el placebo con cupo
  (`bitacora/muestreos_sin_medir/reversion_cupo_azar.py`) tiene que dar media €/día
  compatible con cero y una distribución diaria simétrica. Si no, el libro está mal
  construido.
- **El simulador del sistema viejo engañó tres veces** (§6: resultado apuntado al
  abrir, −44% de volatilidad; simular solo las que tocan barrera, Sharpe 2,90 → 9,27).
  Este bloque tiene que valorar todas las posiciones, también las que acaban planas, al
  cierre de cada día. Se comprueba a mano en una acción y una semana antes de fiarse.
- Cuenta como **una** prueba en el registro y se escribe una vez.
