# res_009 — La cola de factor tiene cota: libro neutral a 5 componentes y tamaño por dispersión (idea 013, §7 del estado)

> **Este informe NO lo ha escrito el motor.** La idea 013 no es una prueba de signo: no pregunta cuándo
> apostar, sino cómo se construye el libro largo-corto para que no tenga días malos. No se puede medir con
> `criba/correr.py` y la propia idea pide medirla fuera, como 016, 021 y 023. Se ha medido con
> `bitacora/contrastes/024_libro_neutral_a_factores_y_tamano_por_dispersion.py` (salida literal en
> `024_….salida.md`) y con la comprobación `024b_referencia_encogida_al_mismo_capital.py` (y su `.salida.md`).
> No se ha tocado ni `motor.py` ni `correr.py`. Los datos llegan hasta el 31-may-2024.
>
> **No está en `registro_pruebas.csv`** y no sube el listón: no mide ningún signo (lo dice la idea, en su
> cabecera, y lo mismo se hizo con 023/023b).
> **No hay puertas 1, 2 ni 3 de la criba.** El encargo de la vuelta pedía correr `correr.py` con 400 acciones.
> No lo he hecho porque eso exigía inventar un muestreo de signo que la idea dice expresamente que no tiene.
> El libro sí usa 400 acciones (el top-400 por liquidez), como en 023.

## Qué se ha medido

El libro de referencia de `contrastes/023b`, sin cambiar nada: 100 plazas de 1.500 €, mitad largas y mitad
cortas, cada una cubierta con β × SPY, sorteadas al azar entre las 400 más líquidas, 40 sorteos con semillas
1000-1039, saltos reales dentro, sin tope y en bruto. **Con las mismas semillas, todas las variantes eligen
las mismas acciones el mismo día**, así que las comparaciones son por parejas. La referencia reproduce 023b
exactamente: 7 de 40 sorteos con algún día < −2.000 €, en las mismas fechas.

- **(a)**, la versión barata: se calculan los 5 primeros componentes principales de los residuos (el movimiento de
  cada acción que no explica SPY, en las 250 sesiones hasta la víspera). Cada día solo se tocan las plazas
  que entran, y se les cambia el importe lo mínimo posible para que la exposición de **todo** el libro a esos 5
  componentes quede en cero. No hay órdenes extra.
- **(a\*)**, el control: lo mismo, pero se reajustan todas las plazas vivas cada día y se cuentan las órdenes.
- **(b)**: el importe de las plazas nuevas se multiplica por k = (mediana de la dispersión hasta la víspera) /
  (media exponencial de la dispersión con vida media de 10 sesiones, también hasta la víspera), con un tope de 1,25.
  La «dispersión» es cuánto se separan unas acciones de otras en el día, después de quitar SPY.
- **(a)+(b)**, y como control mío **(a\*)+(b)**.
- Todo, a 5 sesiones (20 plazas nuevas al día) y a 20 sesiones (5 plazas nuevas al día).

## Resultado

Tabla copiada de la salida. Solo cambio una cosa: en las dos filas que **se disparan** (el libro crece sin
límite) pongo «se dispara» donde la salida da números de 150 cifras.

| variante | H | sorteos con día < −2.000 € (de 40) | % días < −1.000 € | peor día € | sorteos < −2.000 € el 9-nov-2020 | sorteos con semana < −4.000 € | capital medio € | órdenes/día | plaza más grande € | % días con alguna plaza > 3.000 € |
|---|---|---|---|---|---|---|---|---|---|---|
| ref | 5 | 7 | 0,222 | −2.828 | 1 | 3 | 145.747 | 38,8 | 4.384 | 0,0 |
| (a) | 5 | **31** | 2,073 | −7.453 | 3 | 14 | 200.605 | 38,8 | 77.368 | 87,1 |
| (a\*) control | 5 | **0** | 0,090 | −1.931 | 0 | 0 | 137.044 | 106,2 | 4.420 | 2,1 |
| (b) | 5 | **0** | 0,049 | −1.628 | 0 | 0 | 127.718 | 38,8 | 2.709 | 0,0 |
| (a)+(b) | 5 | **22** | 1,246 | −4.881 | 1 | 8 | 173.900 | 38,8 | 42.794 | 86,3 |
| (a\*)+(b) control | 5 | **0** | 0,015 | −1.460 | 0 | 0 | 124.724 | 106,1 | 4.429 | 1,4 |
| ref | 20 | 8 | 0,235 | −2.768 | 4 | 0 | 146.864 | 9,7 | 4.869 | 0,3 |
| (a) | 20 | 40 | 43,5 | se dispara | 15 | 40 | se dispara | 9,7 | se dispara | 87,8 |
| (a\*) control | 20 | **0** | 0,069 | −1.886 | 0 | 0 | 136.754 | 88,4 | 5.276 | 3,9 |
| (b) | 20 | **2** | 0,063 | −2.240 | 1 | 0 | 128.592 | 9,7 | 4.142 | 0,1 |
| (a)+(b) | 20 | 40 | 43,5 | se dispara | 15 | 40 | se dispara | 9,7 | se dispara | 87,8 |
| (a\*)+(b) control | 20 | **0** | 0,030 | −1.510 | 0 | 0 | 124.434 | 88,3 | 4.588 | 2,2 |

Reajustes de las plazas viejas en (a\*): unos 8.800 € al día a 5 sesiones y unos 5.700 € a 20 sesiones.
Fechas de los días < −2.000 € en (b) a 20 sesiones: 9-nov-2020 y 28-ene-2021, un sorteo cada una.

**Cuánto de la mejora es solo llevar menos dinero** (`024b`: la referencia encogida al capital medio de cada
variante; como todo es lineal, encoger el libro encoge el P&L en la misma proporción):

| comparación, H = 5 | sorteos con día < −2.000 € | % días < −1.000 € |
|---|---|---|
| referencia encogida a 137.044 € frente a (a\*) | 6 frente a **0** | 0,167 frente a 0,090 |
| referencia encogida a 127.718 € frente a (b) | 4 frente a **0** | 0,117 frente a 0,049 |
| referencia encogida a 124.724 € frente a (a\*)+(b) | 4 frente a **0** | 0,103 frente a 0,015 |

A 20 sesiones sale lo mismo: la referencia encogida da 6, 5 y 3 sorteos malos, frente a 0, 2 y 0.

## Las predicciones de la idea (§4), una a una

| n.º | lo que predijo | lo que ha salido | ¿se cumple? |
|---|---|---|---|
| 1 | (a): ningún sorteo < −2.000 € el 9-nov-2020; 2-4 fallos de 40, todos en marzo-abril de 2020 | (a) barata: 3 sorteos < −2.000 € el 9-nov y 31 de 40 con fallos, 27 de ellos con algún fallo fuera de marzo-abril | **No** |
| 2 | (a)+(b) a 5 sesiones: 0 de 40, ≤ 0,05% de días < −1.000 €, capital ≥ 140.000 € | 22 de 40, 1,25% | **No** |
| 3 | (a)+(b) a 20 sesiones: 0-1 de 40; (b) sola a 20, ~3 | (a)+(b): se dispara, 40 de 40. (b) sola: 2 | **No** para (a)+(b). (b) sola, cerca de lo predicho |
| 4 | si (a)+(b) a 5 sesiones da ≥ 3 de 40, la cota es optimista y el «ninguno» con 150.000 € no se alcanza por diseño | da 22: la condición se cumple al pie de la letra | **Se dispara la regla de muerte** (ver la lectura: la causa no es la que la regla supone) |
| 5 | la versión barata muere si alguna plaza pasa de 3.000 € más del 5% de los días, o si queda a más de 1 sorteo de (a\*) | pasa de 3.000 € el 87% de los días; 31 sorteos malos frente a 0 | **Muere la versión barata** |

**Regla del §7 del estado** (éxito si ≤ 1 de 40 sorteos tiene un día < −2.000 € y como mucho el 0,3% de los
días quedan < −1.000 €). La cumplen (a\*), (b) y (a\*)+(b) a 5 sesiones, y (a\*) y (a\*)+(b) a 20 sesiones.
**Ninguna lo hace con 150.000 €.** El capital medio que llevan está entre 124.000 € y 137.000 €. (b) a 20
sesiones no la cumple: tiene 2 sorteos malos.

## Lectura del implementador

**Qué ha pasado, en una frase.** La versión barata de la neutralización, la que solo ajusta las plazas que
entran, no funciona: para anular la exposición del libro entero concentra el dinero en unas pocas plazas
(hasta 77.000 € en una sola, frente a 1.500 €), empeora mucho la cola y, a 20 sesiones, hace crecer el libro
sin límite. En cambio, el tamaño por dispersión solo y la neutralización completa, reajustando todo el libro
cada día, dejan **0 de 40 sorteos con un día < −2.000 €**, con 125.000-137.000 € de capital medio en vez de
150.000 €. Y la mejora es mayor que la que se conseguiría solo por llevar menos dinero (4-6 sorteos malos con
la referencia encogida).

**Lo que he tenido que decidir yo.**
- No he usado `correr.py`. La idea dice que no es muestreo, y la medida es un contraste nuevo (024), que parte de
  023b sin tocar el libro de referencia.
- **Mirada al futuro, en el anexo del creativo:** `013_anexo_cota_analitica.py` divide entre la mediana de la
  dispersión **de todo el periodo** (2016-2024) y rellena hacia atrás los primeros días (`bfill`). Eso usa
  datos futuros. En 024 la mediana es la de todos los días **hasta la víspera** (con un mínimo de 20 días; antes,
  k = 1). Por eso (b) lleva 128.000 € de media y no los 146.000 € del anexo. El anexo solo servía para hacer la
  predicción, no decidía nada dentro del libro, pero los capitales que predice no se pueden comparar uno a uno.
- No he reescalado k para que el capital medio dé 150.000 €: para eso habría que conocer la media de todo el
  periodo, que es otra forma de mirar al futuro.
- Para (a)+(b) he usado la dispersión que queda **después de quitar los 5 componentes**, como el anexo que
  dio la predicción. Para (b) sola, la dispersión de los residuos tras SPY.
- Todo lo que decide al cierre del día D usa datos hasta D-1: liquidez, β, componentes y dispersión. Es más
  estricto que usar el cierre de D, que no se conoce cuando se manda la orden.
- Los componentes necesitan 250 sesiones de historia y los datos empiezan el 3-jun-2016. Así que hasta el
  19-jun-2017 (262 días del libro) no hay componentes, y (a) y (a\*) no neutralizan nada en ese tramo. Los días
  malos de la referencia son de 2020, así que esto no cambia la cola de la referencia.
- Las acciones que no están en la ventana de componentes (por ejemplo, porque han salido del top-400) cuentan
  con exposición cero.
- La neutralización de norma mínima puede cambiar el signo de una plaza: una larga puede acabar corta. Lo he
  permitido porque la idea no dice nada.
- A 20 sesiones entran 5 plazas al día, un número impar: un día 3 largas y 2 cortas, y al siguiente al revés.
- En (a\*) cuento como orden cada plaza vieja cuyo importe cambia en más de 1 €.
- **Añadido mío: (a\*)+(b) como control.** La idea solo define (a\*) como control de (a). Lo añadí **después
  de ver**, en una prueba de un solo sorteo, que (a)+(b) barata se disparaba a 20 sesiones, y antes de
  correr los 40 sorteos. No es un reintento: va en la misma pasada. Pero que quede escrito que lo decidí
  habiendo visto ya algo.
- La salida repite la cabecera dos veces porque los procesos auxiliares vuelven a cargar el script. No
  cambia nada.

**Lo que no se puede concluir de esto.**
- **No se puede decir que el modelo de colas normales de la idea quede refutado.** La regla de muerte 4 se
  dispara al pie de la letra (22 de 40), pero la causa es la de la regla 5: la neutralización barata concentra
  el libro. No hay colas gruesas que la dispersión no vea. Con la neutralización completa, (a\*)+(b) da 0 de 40 y un
  0,015% de días < −1.000 €, en línea con lo que la idea predijo para (a)+(b), aunque con menos capital
  (125.000 €, no ≥ 140.000 €). La idea escribió que no se reintenta con otros parámetros. Decidir si esto
  cuenta como cumplir o morir le toca al crítico, no a mí.
- **Cero de 40 no es cero para siempre.** Con 40 sorteos, 0 fallos es compatible con una probabilidad real de
  hasta un ~7% por sorteo (cota del 95%). La regla del §7 (≤ 1 de 40) se cumple; «ninguno nunca» no está
  demostrado.
- **Toda la cola depende de un solo episodio.** Casi todos los días malos de la referencia son de
  marzo-abril de 2020 más el 9-nov-2020. En ocho años hay una sola crisis de dispersión y un solo giro brusco del
  impulso. Que (b) los esquive dice que la dispersión de marzo de 2020 subió poco a poco, no que la próxima vaya a
  avisar igual.
- **El coste no está medido.** (a\*) pasa de ~39 a ~106 órdenes al día a 5 sesiones (de ~10 a ~88 a 20),
  con unos 5.000-9.000 € al día de reajustes. A 1-2 pb por lado, son del orden de 1-2 €/día más la horquilla
  de cada orden pequeña. No lo he cobrado porque la idea pide el resultado en bruto, como 023b.
- **Menos capital es menos euros.** (b) y (a\*)+(b) llevan un 12-15% menos de dinero que la referencia. Si
  algún día aparece ventaja, cobraría sobre ~125.000 €, no sobre 150.000 €. Sigue siendo bastante más que los
  ~88.000 € de la otra salida del §10.
- Nada de esto dice nada sobre la media: el libro es al azar, con ventaja cero por construcción.
- Hay sesgo de supervivencia: el universo son las acciones que hay hoy en `raw_stocks`, como en 023. Y GME y AMC
  no están.

**Queja al crítico (no he tocado nada).** Ninguna sobre la vara de medir. Solo un aviso sobre la idea: con 5
componentes y 5 plazas nuevas al día, la versión barata a 20 sesiones tiene tantas incógnitas como
ecuaciones, y no podía funcionar. Se ve sin correr nada.

**Coste**: ~3 minutos de servidor (108 s el contraste 024 con 7 procesos, ~45 s el 024b). Ninguna fila
nueva en el registro. No he tocado `motor.py`, `correr.py` ni datos posteriores a mayo de 2024.
