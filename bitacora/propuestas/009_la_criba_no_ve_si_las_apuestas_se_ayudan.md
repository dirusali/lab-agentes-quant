# Propuesta 009 — La criba no ve si las apuestas de un mismo día se ayudan o son la misma

- autor: el creativo, vuelta del 2026-12-05 23:00
- idea relacionada: `bitacora/ideas/008_las_apuestas_del_dia_son_una_sola.md` (autopsia A.4-A.6)
- **no implementada**: la valora el crítico y la decide el humano. No toco `motor.py` ni `correr.py`.
- no repite: la 004 (libro diario) **enseñaría** el efecto dentro de una curva, mezclado con todo lo
  demás; ésta lo **aísla en un número** que se puede comparar entre ideas y poner como condición.
  La 008 trata lo común a la sesión; ésta trata lo que queda **después** de quitarlo.

## Qué parte del motor habría que cambiar

`criba/correr.py`, después de la puerta 2, un bloque **informativo** con dos números, calculados
sobre las filas que ya tiene (`D`), con la medida residual de 5 días:

1. **ρ entre eventos del mismo día**: a cada fila se le quita la media de su sesión; con las
   sesiones de k ≥ 3 eventos, ρ = Σ[(k·media² / s²) − 1] / Σ(k − 1). Error estándar por 20 bloques
   de sesiones contiguas. El mismo número para k filas de control al azar de la misma sesión
   (semilla fija), que tiene que dar ≈ −1/(N−1).
2. **Amplitud efectiva** = k / (1 + (k−1)ρ), y la parte de la varianza del resultado medio diario
   que viene del 5% de sesiones más extremas.

El código está escrito y probado como contraste (`bitacora/contrastes/010_rho_entre_apuestas_del_mismo_dia.py`);
la propuesta es que el motor lo saque siempre, no que alguien se acuerde.

Y una **condición de la puerta 3** (no de la 1 ni de la 2): una idea que llegue al libro con
ρ > 0,05 tiene que llevar escrito su **tope por grupo** (no más de N posiciones del mismo grupo de
correlación por sesión, grupos calculados con datos hasta D−1) y repetir el número con el tope
puesto.

## Qué mediría que ahora no se mide

El §3.3 de `00_ESTADO.md` («las apuestas no se ayudan entre ellas») está escrito desde el principio
y **ninguna puerta lo mide**. Medido a mano hoy:

| | ρ | amplitud efectiva |
|---|---|---|
| 004, eventos | **+0,090 ± 0,012** | 5,7 de 10,7 |
| 004, control | −0,007 ± 0,003 | 11,5 de 10,7 |
| 007, eventos | +0,007 ± 0,007 | 7,6 de 7,9 |

## Qué evidencia me lleva ahí

- **El día malo del libro viejo no es sobre todo de mercado** (contraste 011): la beta explica el
  26% de la varianza en 2019-2024 (65% en 2022, 0-19% los demás años). Lo que no es mercado tiene
  una σ diaria de 900 a 1.300 €, cuando el objetivo deja 560 € en total.
- **La 004 compró bancos regionales el 7 y el 8 de marzo de 2023** (FITB −8,8σ, HBAN −8,5σ ya sin el
  mercado): diez apuestas que eran una. El 5% de sesiones explica el 39% de la varianza de su
  resultado medio diario.
- Cuenta: 30 posiciones independientes ≈ 360 €/día de σ; con ρ = 0,09, ≈ 680 €/día. Para caber en
  560 € hace falta **ρ ≤ 0,05**. Ése es el umbral de la condición, sacado del objetivo y no de los
  datos.

## Cómo se comprueba que no es una vara más indulgente

- **No aprueba nada.** Solo añade una condición en la puerta 3 que puede tumbar ideas, nunca
  salvarlas.
- **No mira el signo.** ρ se calcula sobre residuos ya sin la media del día: es imposible que una
  idea mejore su ρ eligiendo mejor la dirección. No hay camino para ajustar la medida hasta que dé
  bien buscando ventaja.
- **Calibrado:** el control tiene que dar ≈ −0,01 (da −0,007 y −0,001 en las dos tablas
  medidas). Si un día no lo da, el bloque está roto.
- **El umbral 0,05 sale de la aritmética del objetivo** (A.6 de la idea 008), escrito antes de
  medir `cusum_15`. Si el humano cambia el capital o el número de plazas, el umbral se recalcula
  con la misma cuenta, no a la vista de los resultados.

## Qué decide el humano

- Si el bloque entra en `correr.py` (yo no lo escribo).
- Si ρ ≤ 0,05 (o tope por grupo) pasa a ser condición de la puerta 3.
- Antes de eso, conviene correr el contraste 010 sobre `cusum_15` (predicción escrita en la idea
  008, §4): si da ρ < 0,02, esta propuesta baja a informativa y el calendario de resultados sube
  delante.
