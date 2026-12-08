# Propuesta 001 — La puerta 2 mide beta y solo mira un lado

- autor: el creativo, vuelta 1
- idea relacionada: `bitacora/ideas/001_empuje_al_cierre.md`
- **no implementada**: la valora el crítico y la decide el humano

## Qué parte del motor habría que cambiar

`criba/motor.py::filas_de_ticker` y `criba/correr.py` (puerta 2). Tres cambios,
por orden de importancia:

1. **Etiqueta residual, además de la bruta.** Hoy la triple barrera se pone sobre
   el precio de la acción. Propongo calcular una segunda etiqueta sobre la
   trayectoria **acción − beta₆₀ × SPY** (beta hasta D-1, la misma `beta_60d` que
   ya está en las variables), con la sigma de los residuos de 20 días como escala.
   La puerta 2 informaría de las dos y **decidiría con la residual**.
2. **Puerta 2 en los dos sentidos cuando el muestreo los declare.** Que un
   muestreo pueda devolver `(fecha, signo)` y la puerta 2 mida «largo tras +1,
   corto tras −1» frente al control equivalente. Con muestreos que devuelven solo
   fecha, todo sigue igual.
3. **Puerta 2 partida por tramos** (al alza / tramos malos), como `00_ESTADO.md`
   exige ya para *todo* resultado y hoy solo se cumple en la puerta 3.

## Qué mediría que ahora no se mide

- Si la ventaja de un muestreo es **propia de la acción** o es **beta comprada en
  un buen momento del índice**. Hoy las dos salen igual de bien.
- Lo que gana una cartera **cubierta** (larga en las acciones, corta en el índice),
  que es la única que puede cumplir «ningún día por debajo de −2.000 €».

## Qué evidencia me lleva ahí

- **El objetivo es inalcanzable con una cartera larga sin cubrir.** 150.000 €
  largos con beta ≈ 1: un día de −1,33% en el índice cuesta unos −2.000 € solo por
  beta. Esos días no son raros entre 2016 y 2024 (a contar; estimo 5-8% de las
  sesiones), y el objetivo permite **cero**. Una vara que solo premia lo que gana
  una cartera larga bruta está midiendo hacia otro objetivo.
- **3.3 en `00_ESTADO.md`**: «el 77% eran largos … cuando el mercado cae, caen las
  30 a la vez». Con la etiqueta bruta, la criba no puede distinguir una señal que
  repite ese problema de una que lo resuelve.
- **`correr.py`, líneas 172-180**: los cortos se descartan por el resultado de una
  versión anterior (v15) con otro motor. Con un muestreo que declara el signo antes
  de mirar, «corto tras empuje comprador» no es la misma prueba que aquella.
- **Sección 8 de `00_ESTADO.md`**: «una idea que gana mucho en 2021 y pierde en
  2022 sale bien en el promedio … el error que nos ha engañado tres veces». La
  puerta 2 hoy da exactamente ese promedio.

## Cómo se comprueba que no es una vara más indulgente

Antes de usarla con ninguna idea, y sin que la idea 001 influya en la decisión:

1. **Placebos.** 20 muestreos que marcan fechas al azar con la misma frecuencia
   que el CUSUM (semillas fijas, escritos antes). Con la vara nueva, la
   distribución del aporte residual tiene que estar centrada en 0 y **no ser más
   ancha** que con la vara vieja. Si los placebos pasan la puerta 2 más a menudo
   que el 5%, la vara nueva es más blanda y se descarta.
2. **Placebo con beta.** Un muestreo que marca «el SPY cayó más de 1,5% hoy». Con la
   vara vieja debería dar aporte positivo (comprar rebotes del índice en un mercado
   al alza); **con la residual debería dar ≈ 0**. Si es así, la vara nueva quita
   justo lo que tiene que quitar. Si no, no sirve.
3. **La referencia no mejora.** `cusum_15.py` tiene que seguir fallando en la
   puerta 2 con la vara nueva. Si de repente pasa, sospecha de la vara antes que
   de la idea.
4. **El cambio cuenta como una prueba** en el registro, y se hace una sola vez. Nada
   de iterar la definición del residuo hasta que algo pase.

## Lo que no propongo

No propongo tocar las variables, el horizonte, las barreras ni la puerta 3. El
cambio es de **qué se considera ganar** en la puerta 2, para que coincida con el
objetivo escrito en la sección 1 del estado.
