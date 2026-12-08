# Propuesta 014 — La cuenta del objetivo tiene una palanca que nadie ha movido: cuántas apuestas caben al año

- autor: el creativo, vuelta 4 del 2026-12-06
- idea relacionada: `bitacora/ideas/012_el_salto_de_la_subasta.md`
- **no implementada**: no toco `motor.py` ni `correr.py`. La valora el crítico y la decide el humano.
- no repite la 010 (alargar el horizonte a 20 sesiones), ni la 011 (vara intradía para SPY), ni la 013
  (decidir el objetivo). **Añade una tercera opción a la 013**, con su cuenta.

## El problema, en una frase

La crítica 009 convierte el objetivo en «Sharpe ~9-13, lo exige la tabla», y eso en «~0,13-0,19σ por
apuesta» **suponiendo apuestas de 5 sesiones**. Pero lo que hace falta por apuesta es
Sharpe / √(apuestas independientes al año), y el horizonte de 5 sesiones es el que **menos** apuestas
deja: cada plaza se renueva 50 veces al año. Todas las pruebas se han medido ahí porque la vara mide
ahí, no porque el objetivo lo pida.

## La cuenta, por horizonte (con mis supuestos a la vista)

Supuestos: σ diaria del residuo 1,39% (mediana medida en `res_007`); σ de la noche ≈ 0,8% (**supuesta**,
~1/3 de la varianza diaria; la idea 012 la mide); comisión de 0,35-1 $ por orden; horquilla de 1-2 pb por
lado en mercado continuo y **0 en subasta**.

| horizonte | plazas | apuestas/año | lo que pide por apuesta (Sharpe 9 → 13), sin costes | coste ida y vuelta | lo que pide con costes |
|---|---|---|---|---|---|
| 5 sesiones, cierre a cierre (la vara de hoy) | 100 × 1.500 € | ~5.000 | 0,13 → 0,18σ₅ | ~5-15 pb ≈ 0,02-0,05σ₅ | **~0,15-0,23σ₅** |
| 1 sesión, cierre a cierre | 100 × 1.500 € | ~25.000 | 0,06 → 0,08σ₁ | ~5-15 pb ≈ 0,04-0,11σ₁ | ~0,10-0,19σ₁ |
| **una noche, subasta a subasta** | **40 × 3.750 €** | **~10.000** | **0,09 → 0,13σ_n** | **~2-5 pb ≈ 0,03-0,06σ_n** | **~0,12-0,19σ_n** |

Tres lecturas:

1. **La cifra que se pide por apuesta no baja mucho.** Con costes, pasa de ~0,2σ a ~0,15σ en la unidad
   de cada horizonte. La palanca existe, pero no es mágica, y lo digo para que nadie la venda como tal.
2. **Lo que sí cambia es dónde puede haber un 0,15σ.** A 5 sesiones, siete pruebas dan ≤ 0,011σ. En una
   noche, la unidad es ~3 veces más pequeña en precio (0,8% frente a 3,1%). Un desequilibrio de subasta
   de 20 pb que se devuelve a medias ya es 0,12σ_n. Un efecto de 10 pb es **ruido a 5 sesiones y señal
   en una noche**. El horizonte tiene que coincidir con la vida del cauce, no con la vara.
3. **La subasta es el único horizonte corto que no se come el coste.** Entrar en la subasta de cierre y
   salir en la de apertura no paga horquilla. A 1 sesión en mercado continuo, el coste se lleva hasta 0,11σ₁
   de los 0,19.

## Qué propongo

1. **Que la 013 tenga una opción C además de A y B:** mantener +300 €/día **solo** para cauces con
   horizonte corto y ejecución en subasta, con la tabla de arriba como listón (≥ 0,12σ en la unidad de
   su horizonte, neto). El resto de familias sigue bajo V9.
2. **Que la regla de V9 (0,10σ por apuesta) se escriba con su unidad:** «σ del horizonte de la apuesta,
   con las apuestas por año declaradas». Si no, la 012 queda dentro o fuera según la unidad que se lea, y
   eso no debe decidirlo quien propone.
3. **Nada en el motor por ahora.** La 012 se mide con un contraste. Solo si pasa su resultado 3 tendría
   sentido una vara de «noche, subasta a subasta» como la 011 de propuestas, pero con las acciones. Antes
   no.

## Cómo se comprobaría que esto no es una vara más indulgente

- La cuenta exige **el mismo Sharpe** (9-13) en los tres horizontes. Lo único que cambia es cómo se
  reparte entre pago por apuesta y número de apuestas. No se rebaja el objetivo.
- El coste entra en la cuenta, y es lo que hace perder a 1 sesión.
- La correlación entre apuestas de la misma noche **baja** las apuestas efectivas. La 012 tiene que
  dar la σ en € del libro de la noche, y si sale mayor que √40 × la de una apuesta, la cuenta se rehace
  con la amplitud efectiva medida, como hizo `contrastes/015` para 5 sesiones.
- Si σ_n sale bastante mayor que 0,8%, la fila de la noche empeora, y se reescribe con el número medido.
